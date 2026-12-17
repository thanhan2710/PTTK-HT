"""Tầng truy cập dữ liệu (DAL): mỗi Repository bao bọc một bảng; chỉ dùng SQL tham số hóa."""
from ..utils import rows_to_list


class BaseRepository:
    table = None
    columns = ()  # các cột được phép ghi (whitelist, không lấy từ input người dùng)

    def __init__(self, db):
        self.db = db

    # ---- CRUD chung -------------------------------------------------
    def get(self, entity_id):
        row = self.db.execute(f"SELECT * FROM {self.table} WHERE id = ?", (entity_id,)).fetchone()
        return dict(row) if row else None

    def list(self, where="", params=(), order="id", limit=None):
        sql = f"SELECT * FROM {self.table}"
        if where:
            sql += f" WHERE {where}"
        sql += f" ORDER BY {order}"
        if limit:
            sql += f" LIMIT {int(limit)}"
        return rows_to_list(self.db.execute(sql, params).fetchall())

    def count(self, where="", params=()):
        sql = f"SELECT COUNT(*) FROM {self.table}"
        if where:
            sql += f" WHERE {where}"
        return self.db.execute(sql, params).fetchone()[0]

    def insert(self, **values):
        cols = [c for c in values if c in self.columns]
        sql = f"INSERT INTO {self.table} ({', '.join(cols)}) VALUES ({', '.join('?' for _ in cols)})"
        cur = self.db.execute(sql, tuple(values[c] for c in cols))
        return cur.lastrowid

    def update(self, entity_id, **values):
        cols = [c for c in values if c in self.columns]
        if not cols:
            return
        sql = f"UPDATE {self.table} SET {', '.join(c + ' = ?' for c in cols)} WHERE id = ?"
        self.db.execute(sql, tuple(values[c] for c in cols) + (entity_id,))

    def delete(self, entity_id):
        self.db.execute(f"DELETE FROM {self.table} WHERE id = ?", (entity_id,))

    def _all(self, sql, params=()):
        return rows_to_list(self.db.execute(sql, params).fetchall())

    def _one(self, sql, params=()):
        row = self.db.execute(sql, params).fetchone()
        return dict(row) if row else None


class UserRepository(BaseRepository):
    table = "users"
    columns = ("username", "password_hash", "full_name", "email", "role", "department",
               "is_active", "created_at", "last_login")

    def get_by_username(self, username):
        return self._one("SELECT * FROM users WHERE username = ?", (username,))

    def list_public(self):
        return self._all("SELECT id, username, full_name, email, role, department, is_active, created_at, last_login "
                         "FROM users ORDER BY id")

    def get_public(self, user_id):
        return self._one("SELECT id, username, full_name, email, role, department, is_active, created_at, last_login "
                         "FROM users WHERE id = ?", (user_id,))

    def list_assignable(self):
        return self._all("SELECT id, username, full_name, role FROM users "
                         "WHERE is_active = 1 AND role IN ('ADMIN','ENGINEER','OPERATOR') ORDER BY full_name")


class LocationRepository(BaseRepository):
    table = "locations"
    columns = ("code", "name", "building", "floor", "description")

    def list_with_counts(self):
        return self._all("""SELECT l.*, (SELECT COUNT(*) FROM racks r WHERE r.location_id = l.id) AS rack_count
                            FROM locations l ORDER BY l.id""")


class RackRepository(BaseRepository):
    table = "racks"
    columns = ("code", "name", "location_id", "u_height", "power_capacity_w", "status")

    def list_with_location(self):
        return self._all("""SELECT r.*, l.name AS location_name,
                                   (SELECT COUNT(*) FROM devices d WHERE d.rack_id = r.id AND d.status <> 'retired') AS device_count
                            FROM racks r JOIN locations l ON l.id = r.location_id ORDER BY r.id""")


class DeviceRepository(BaseRepository):
    table = "devices"
    columns = ("hostname", "asset_tag", "device_type", "vendor", "model", "serial_number", "management_ip",
               "mac_address", "os_version", "rack_id", "u_position", "status", "critical_level", "simulated",
               "notes", "created_at", "updated_at")

    _SELECT = """SELECT d.*, r.code AS rack_code, l.name AS location_name
                 FROM devices d LEFT JOIN racks r ON r.id = d.rack_id
                 LEFT JOIN locations l ON l.id = r.location_id"""

    def get_full(self, device_id):
        return self._one(self._SELECT + " WHERE d.id = ?", (device_id,))

    def search(self, q=None, device_type=None, status=None, include_retired=True):
        where, params = [], []
        if q:
            where.append("(d.hostname LIKE ? OR d.management_ip LIKE ? OR d.model LIKE ? OR d.asset_tag LIKE ?)")
            params += [f"%{q}%"] * 4
        if device_type:
            where.append("d.device_type = ?")
            params.append(device_type)
        if status:
            where.append("d.status = ?")
            params.append(status)
        elif not include_retired:
            where.append("d.status <> 'retired'")
        sql = self._SELECT + (" WHERE " + " AND ".join(where) if where else "") + " ORDER BY d.id"
        return self._all(sql, params)

    def get_by_field(self, field, value):
        if field not in ("hostname", "asset_tag", "management_ip"):
            raise ValueError("field không hợp lệ")
        return self._one(f"SELECT * FROM devices WHERE {field} = ?", (value,))

    def count_by(self, field):
        if field not in ("status", "device_type", "critical_level"):
            raise ValueError("field không hợp lệ")
        rows = self.db.execute(f"SELECT {field} AS k, COUNT(*) AS n FROM devices GROUP BY {field}").fetchall()
        return {r["k"]: r["n"] for r in rows}

    def list_monitorable(self):
        return self._all("SELECT * FROM devices WHERE status <> 'retired' ORDER BY id")


class InterfaceRepository(BaseRepository):
    table = "interfaces"
    columns = ("device_id", "name", "speed_mbps", "mac_address", "ip_address", "vlan_id", "admin_status",
               "oper_status", "description")

    def list_for_device(self, device_id):
        return self._all("""SELECT i.*, v.vlan_number FROM interfaces i LEFT JOIN vlans v ON v.id = i.vlan_id
                            WHERE i.device_id = ? ORDER BY i.id""", (device_id,))

    def get_by_name(self, device_id, name):
        return self._one("SELECT * FROM interfaces WHERE device_id = ? AND name = ?", (device_id, name))


class LinkRepository(BaseRepository):
    table = "network_links"
    columns = ("source_device_id", "source_interface", "target_device_id", "target_interface", "link_type",
               "bandwidth_mbps", "status")

    def list_with_names(self):
        return self._all("""SELECT k.*, s.hostname AS source_hostname, t.hostname AS target_hostname
                            FROM network_links k JOIN devices s ON s.id = k.source_device_id
                            JOIN devices t ON t.id = k.target_device_id ORDER BY k.id""")

    def find_between(self, a, b):
        return self._all("""SELECT * FROM network_links WHERE (source_device_id = ? AND target_device_id = ?)
                            OR (source_device_id = ? AND target_device_id = ?)""", (a, b, b, a))

    def list_for_device(self, device_id):
        return self._all("""SELECT k.*, s.hostname AS source_hostname, t.hostname AS target_hostname
                            FROM network_links k JOIN devices s ON s.id = k.source_device_id
                            JOIN devices t ON t.id = k.target_device_id
                            WHERE k.source_device_id = ? OR k.target_device_id = ? ORDER BY k.id""",
                         (device_id, device_id))


class VlanRepository(BaseRepository):
    table = "vlans"
    columns = ("vlan_number", "name", "department", "description")

    def get_by_number(self, number):
        return self._one("SELECT * FROM vlans WHERE vlan_number = ?", (number,))

    def list_with_usage(self):
        return self._all("""SELECT v.*, (SELECT COUNT(*) FROM subnets s WHERE s.vlan_id = v.id) AS subnet_count,
                                   (SELECT COUNT(*) FROM interfaces i WHERE i.vlan_id = v.id) AS interface_count
                            FROM vlans v ORDER BY v.vlan_number""")

    def usage(self, vlan_id):
        subnets = self.db.execute("SELECT COUNT(*) FROM subnets WHERE vlan_id = ?", (vlan_id,)).fetchone()[0]
        ifaces = self.db.execute("SELECT COUNT(*) FROM interfaces WHERE vlan_id = ?", (vlan_id,)).fetchone()[0]
        return subnets, ifaces


class SubnetRepository(BaseRepository):
    table = "subnets"
    columns = ("cidr", "gateway", "vlan_id", "location_id", "description")

    def list_with_vlan(self):
        return self._all("""SELECT s.*, v.vlan_number, v.name AS vlan_name, l.name AS location_name
                            FROM subnets s JOIN vlans v ON v.id = s.vlan_id
                            LEFT JOIN locations l ON l.id = s.location_id ORDER BY s.id""")

    def get_by_cidr(self, cidr):
        return self._one("SELECT * FROM subnets WHERE cidr = ?", (cidr,))


class IpAddressRepository(BaseRepository):
    table = "ip_addresses"
    columns = ("ip_address", "subnet_id", "device_id", "mac_address", "hostname", "status", "assigned_to",
               "updated_at")

    def get_by_ip(self, ip):
        return self._one("SELECT * FROM ip_addresses WHERE ip_address = ?", (ip,))

    def list_for_subnet(self, subnet_id):
        return self._all("""SELECT a.*, d.hostname AS device_hostname FROM ip_addresses a
                            LEFT JOIN devices d ON d.id = a.device_id WHERE a.subnet_id = ?""", (subnet_id,))

    def counts_by_subnet(self):
        rows = self.db.execute("""SELECT subnet_id, status, COUNT(*) AS n FROM ip_addresses
                                  GROUP BY subnet_id, status""").fetchall()
        out = {}
        for r in rows:
            out.setdefault(r["subnet_id"], {})[r["status"]] = r["n"]
        return out

    def get_by_mac(self, mac, exclude_id=None):
        return self._one("SELECT * FROM ip_addresses WHERE mac_address = ? AND status <> 'free' AND id <> ?",
                         (mac, exclude_id or 0))

    def list_export(self):
        return self._all("""SELECT a.ip_address, s.cidr, a.status, a.hostname, a.mac_address, a.assigned_to,
                                   d.hostname AS device, a.updated_at
                            FROM ip_addresses a JOIN subnets s ON s.id = a.subnet_id
                            LEFT JOIN devices d ON d.id = a.device_id ORDER BY a.subnet_id, a.ip_address""")


class MetricRepository(BaseRepository):
    table = "monitoring_metrics"
    columns = ("device_id", "cpu_pct", "memory_pct", "latency_ms", "packet_loss_pct", "bandwidth_in_mbps",
               "bandwidth_out_mbps", "status", "collected_at")

    def latest_per_device(self):
        return self._all("""SELECT m.* FROM monitoring_metrics m
                            JOIN (SELECT device_id, MAX(id) AS mid FROM monitoring_metrics GROUP BY device_id) x
                              ON x.mid = m.id""")

    def latest_for_device(self, device_id):
        return self._one("SELECT * FROM monitoring_metrics WHERE device_id = ? ORDER BY id DESC LIMIT 1",
                         (device_id,))

    def history(self, device_id, since):
        return self._all("""SELECT * FROM monitoring_metrics WHERE device_id = ? AND collected_at >= ?
                            ORDER BY collected_at""", (device_id, since))

    def availability(self, since):
        """Trả về mỗi thiết bị: tổng mẫu, số mẫu down."""
        return self._all("""SELECT device_id, COUNT(*) AS total,
                                   SUM(CASE WHEN status = 'down' THEN 1 ELSE 0 END) AS down_samples
                            FROM monitoring_metrics WHERE collected_at >= ? GROUP BY device_id""", (since,))

    def prune_before(self, cutoff):
        self.db.execute("DELETE FROM monitoring_metrics WHERE collected_at < ?", (cutoff,))


class AlertRuleRepository(BaseRepository):
    table = "alert_rules"
    columns = ("name", "metric_type", "operator", "threshold_value", "severity", "is_enabled", "description")

    def list_enabled(self):
        return self.list("is_enabled = 1")


class AlertRepository(BaseRepository):
    table = "alerts"
    columns = ("device_id", "rule_id", "severity", "title", "message", "metric_value", "status",
               "acknowledged_by", "created_at", "resolved_at")

    _SELECT = """SELECT a.*, d.hostname AS device_hostname, u.full_name AS acknowledged_by_name,
                        (SELECT t.ticket_code FROM incident_tickets t WHERE t.alert_id = a.id LIMIT 1) AS ticket_code
                 FROM alerts a JOIN devices d ON d.id = a.device_id
                 LEFT JOIN users u ON u.id = a.acknowledged_by"""

    def get_full(self, alert_id):
        return self._one(self._SELECT + " WHERE a.id = ?", (alert_id,))

    def search(self, status=None, severity=None, limit=500):
        where, params = [], []
        if status:
            where.append("a.status = ?")
            params.append(status)
        if severity:
            where.append("a.severity = ?")
            params.append(severity)
        sql = self._SELECT + (" WHERE " + " AND ".join(where) if where else "") + " ORDER BY a.created_at DESC, a.id DESC LIMIT ?"
        return self._all(sql, params + [int(limit)])

    def find_active(self, device_id, rule_id):
        return self._one("""SELECT * FROM alerts WHERE device_id = ? AND rule_id = ?
                            AND status IN ('open','acknowledged') ORDER BY id DESC LIMIT 1""", (device_id, rule_id))

    def list_active_for_device(self, device_id):
        return self._all("SELECT * FROM alerts WHERE device_id = ? AND status IN ('open','acknowledged')", (device_id,))

    def count_by_severity(self, status="open"):
        rows = self.db.execute("SELECT severity, COUNT(*) AS n FROM alerts WHERE status = ? GROUP BY severity",
                               (status,)).fetchall()
        return {r["severity"]: r["n"] for r in rows}

    def count_by_status(self):
        rows = self.db.execute("SELECT status, COUNT(*) AS n FROM alerts GROUP BY status").fetchall()
        return {r["status"]: r["n"] for r in rows}

    def recent(self, limit=8):
        return self._all(self._SELECT + " ORDER BY a.created_at DESC, a.id DESC LIMIT ?", (limit,))


class IncidentRepository(BaseRepository):
    table = "incident_tickets"
    columns = ("ticket_code", "title", "description", "priority", "status", "device_id", "alert_id",
               "reporter_id", "assignee_id", "resolution_notes", "created_at", "updated_at", "resolved_at")

    _SELECT = """SELECT t.*, d.hostname AS device_hostname, ru.full_name AS reporter_name,
                        au.full_name AS assignee_name
                 FROM incident_tickets t LEFT JOIN devices d ON d.id = t.device_id
                 JOIN users ru ON ru.id = t.reporter_id LEFT JOIN users au ON au.id = t.assignee_id"""

    def get_full(self, ticket_id):
        return self._one(self._SELECT + " WHERE t.id = ?", (ticket_id,))

    def search(self, status=None, reporter_id=None):
        where, params = [], []
        if status:
            where.append("t.status = ?")
            params.append(status)
        if reporter_id:
            where.append("t.reporter_id = ?")
            params.append(reporter_id)
        sql = self._SELECT + (" WHERE " + " AND ".join(where) if where else "") + " ORDER BY t.created_at DESC, t.id DESC"
        return self._all(sql, params)

    def next_code(self, year):
        prefix = f"INC-{year}-"
        row = self.db.execute("SELECT MAX(ticket_code) FROM incident_tickets WHERE ticket_code LIKE ?",
                              (prefix + "%",)).fetchone()
        last = int(row[0].split("-")[-1]) if row and row[0] else 0
        return f"{prefix}{last + 1:04d}"

    def count_open(self):
        return self.count("status NOT IN ('resolved','closed')")

    def count_by_status(self):
        rows = self.db.execute("SELECT status, COUNT(*) AS n FROM incident_tickets GROUP BY status").fetchall()
        return {r["status"]: r["n"] for r in rows}

    def find_by_alert(self, alert_id):
        return self._one("SELECT * FROM incident_tickets WHERE alert_id = ? AND status <> 'closed' LIMIT 1",
                         (alert_id,))

    def list_resolved_durations(self):
        return self._all("SELECT created_at, resolved_at FROM incident_tickets WHERE resolved_at IS NOT NULL")


class MaintenanceRepository(BaseRepository):
    table = "maintenance_schedules"
    columns = ("title", "device_id", "technician_id", "scheduled_start", "scheduled_end", "status", "notes",
               "created_at")

    _SELECT = """SELECT m.*, d.hostname AS device_hostname, u.full_name AS technician_name
                 FROM maintenance_schedules m JOIN devices d ON d.id = m.device_id
                 JOIN users u ON u.id = m.technician_id"""

    def get_full(self, item_id):
        return self._one(self._SELECT + " WHERE m.id = ?", (item_id,))

    def list_full(self, status=None):
        if status:
            return self._all(self._SELECT + " WHERE m.status = ? ORDER BY m.scheduled_start DESC", (status,))
        return self._all(self._SELECT + " ORDER BY m.scheduled_start DESC")

    def find_overlap(self, device_id, start, end, exclude_id=None):
        return self._one("""SELECT * FROM maintenance_schedules WHERE device_id = ? AND id <> ?
                            AND status IN ('planned','in_progress') AND scheduled_start < ? AND scheduled_end > ?
                            LIMIT 1""", (device_id, exclude_id or 0, end, start))


class ConfigBackupRepository(BaseRepository):
    table = "config_backups"
    columns = ("device_id", "version_tag", "config_content", "checksum_sha256", "created_by", "notes", "created_at")

    def list_for_device(self, device_id):
        return self._all("""SELECT b.*, u.full_name AS created_by_name FROM config_backups b
                            JOIN users u ON u.id = b.created_by WHERE b.device_id = ?
                            ORDER BY b.id DESC""", (device_id,))

    def get_full(self, backup_id):
        return self._one("""SELECT b.*, u.full_name AS created_by_name, d.hostname AS device_hostname
                            FROM config_backups b JOIN users u ON u.id = b.created_by
                            JOIN devices d ON d.id = b.device_id WHERE b.id = ?""", (backup_id,))

    def count_for_device(self, device_id):
        return self.count("device_id = ?", (device_id,))


class AuditLogRepository(BaseRepository):
    table = "audit_logs"
    columns = ("user_id", "username", "action", "entity_type", "entity_id", "details", "ip_address", "created_at")

    def search(self, limit=200, username=None, action=None, entity_type=None):
        where, params = [], []
        if username:
            where.append("username LIKE ?")
            params.append(f"%{username}%")
        if action:
            where.append("action LIKE ?")
            params.append(f"%{action}%")
        if entity_type:
            where.append("entity_type = ?")
            params.append(entity_type)
        sql = "SELECT * FROM audit_logs" + (" WHERE " + " AND ".join(where) if where else "")
        sql += " ORDER BY id DESC LIMIT ?"
        return self._all(sql, params + [int(limit)])

    def for_entity(self, entity_type, entity_id):
        return self._all("SELECT * FROM audit_logs WHERE entity_type = ? AND entity_id = ? ORDER BY id",
                         (entity_type, str(entity_id)))

    def count_failed_since(self, username, since):
        """Số lần đăng nhập thất bại kể từ mốc 'since' và sau lần đăng nhập thành công gần nhất."""
        row = self.db.execute("SELECT MAX(id) FROM audit_logs WHERE username = ? AND action = 'LOGIN_SUCCESS'",
                              (username,)).fetchone()
        last_ok = row[0] or 0
        row = self.db.execute("""SELECT COUNT(*), MAX(created_at) FROM audit_logs
                                 WHERE username = ? AND action = 'LOGIN_FAILED' AND created_at >= ? AND id > ?""",
                              (username, since, last_ok)).fetchone()
        return row[0], row[1]
