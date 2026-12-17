"""Dịch vụ quản lý tài sản mạng: thiết bị, cổng giao tiếp, vị trí, tủ rack, liên kết/topology."""
import re

from ..errors import ConflictError, NotFoundError, ValidationError
from ..models.repositories import (AlertRepository, ConfigBackupRepository, DeviceRepository, InterfaceRepository,
                                   IpAddressRepository, LinkRepository, LocationRepository, MetricRepository,
                                   RackRepository, VlanRepository)
from ..security.auth import audit_log
from ..utils import (clean_choice, clean_int, clean_str, now_str, validate_ipv4, validate_mac)

DEVICE_TYPES = ("CORE_SWITCH", "DISTRIBUTION_SWITCH", "ACCESS_SWITCH", "ROUTER", "FIREWALL",
                "WIRELESS_CONTROLLER", "ACCESS_POINT", "SERVER", "LOAD_BALANCER")
DEVICE_STATUSES = ("active", "down", "maintenance", "retired")
CRITICAL_LEVELS = ("LOW", "MEDIUM", "HIGH", "CRITICAL")
LINK_TYPES = ("FIBER", "COPPER", "WIRELESS", "LOGICAL")
LINK_STATUSES = ("up", "down", "degraded")
HOSTNAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{1,62}$")

# Phân tầng topology (0 = Internet ảo)
TIERS = {"ROUTER": 1, "FIREWALL": 2, "CORE_SWITCH": 3, "LOAD_BALANCER": 3, "DISTRIBUTION_SWITCH": 4,
         "WIRELESS_CONTROLLER": 4, "ACCESS_SWITCH": 5, "SERVER": 5, "ACCESS_POINT": 6}


class AssetService:
    def __init__(self, db):
        self.db = db
        self.devices = DeviceRepository(db)
        self.interfaces = InterfaceRepository(db)
        self.links = LinkRepository(db)
        self.locations = LocationRepository(db)
        self.racks = RackRepository(db)
        self.vlans = VlanRepository(db)
        self.ips = IpAddressRepository(db)
        self.metrics = MetricRepository(db)
        self.alerts = AlertRepository(db)
        self.backups = ConfigBackupRepository(db)

    # ---- Thiết bị ---------------------------------------------------
    def list_devices(self, q=None, device_type=None, status=None):
        if device_type and device_type not in DEVICE_TYPES:
            raise ValidationError("Loại thiết bị không hợp lệ")
        if status and status not in DEVICE_STATUSES:
            raise ValidationError("Trạng thái không hợp lệ")
        items = self.devices.search(q, device_type, status)
        latest = {m["device_id"]: m for m in self.metrics.latest_per_device()}
        for d in items:
            m = latest.get(d["id"])
            d["cpu_pct"] = m["cpu_pct"] if m else None
            d["memory_pct"] = m["memory_pct"] if m else None
            d["latency_ms"] = m["latency_ms"] if m else None
        return items

    def get_device(self, device_id):
        d = self.devices.get_full(device_id)
        if not d:
            raise NotFoundError("Không tìm thấy thiết bị")
        d["interfaces"] = self.interfaces.list_for_device(device_id)
        d["ip_addresses"] = self.ips.list("device_id = ?", (device_id,), "ip_address")
        d["latest_metric"] = self.metrics.latest_for_device(device_id)
        d["links"] = self.links.list_for_device(device_id)
        d["active_alerts"] = self.alerts.list_active_for_device(device_id)
        d["backup_count"] = self.backups.count_for_device(device_id)
        return d

    def _validate_device(self, data, existing=None):
        partial = existing is not None
        out = {}
        if not partial or "hostname" in data:
            out["hostname"] = clean_str(data, "hostname", "Hostname", required=True, max_len=64)
            if not HOSTNAME_RE.match(out["hostname"]):
                raise ValidationError("Hostname chỉ gồm chữ, số, '.', '-', '_' (2–64 ký tự)")
        if not partial or "asset_tag" in data:
            out["asset_tag"] = clean_str(data, "asset_tag", "Mã tài sản", required=True, max_len=40)
        if not partial or "device_type" in data:
            out["device_type"] = clean_choice(data, "device_type", "Loại thiết bị", DEVICE_TYPES)
        if not partial or "management_ip" in data:
            out["management_ip"] = validate_ipv4(data.get("management_ip"), "IP quản lý")
        for key, label, ln in (("vendor", "Hãng", 60), ("model", "Model", 80), ("serial_number", "Số serial", 80),
                               ("os_version", "Phiên bản OS", 80), ("notes", "Ghi chú", 1000)):
            if key in data or not partial:
                out[key] = clean_str(data, key, label, max_len=ln)
        if "mac_address" in data or not partial:
            out["mac_address"] = validate_mac(data.get("mac_address"))
        if "rack_id" in data or not partial:
            rack_id = clean_int(data, "rack_id", "Tủ rack", minimum=1)
            if rack_id is not None and not self.racks.get(rack_id):
                raise ValidationError("Tủ rack không tồn tại")
            out["rack_id"] = rack_id
        if "u_position" in data or not partial:
            out["u_position"] = clean_int(data, "u_position", "Vị trí U", minimum=1, maximum=60)
        if "status" in data or not partial:
            out["status"] = clean_choice(data, "status", "Trạng thái", DEVICE_STATUSES, required=False, default="active")
        if "critical_level" in data or not partial:
            out["critical_level"] = clean_choice(data, "critical_level", "Mức quan trọng", CRITICAL_LEVELS,
                                                 required=False, default="MEDIUM")
        if "simulated" in data or not partial:
            out["simulated"] = 1 if data.get("simulated", 1) in (1, True, "1", "true", "True") else 0
        return out

    def _check_unique(self, values, exclude_id=None):
        for field, label in (("hostname", "Hostname"), ("asset_tag", "Mã tài sản"),
                             ("management_ip", "IP quản lý")):
            if field in values:
                other = self.devices.get_by_field(field, values[field])
                if other and other["id"] != exclude_id:
                    raise ConflictError(f"{label} '{values[field]}' đã tồn tại")

    def create_device(self, data, actor):
        values = self._validate_device(data)
        self._check_unique(values)
        ts = now_str()
        device_id = self.devices.insert(created_at=ts, updated_at=ts, **values)
        audit_log("DEVICE_CREATE", "device", device_id, f"Thêm thiết bị {values['hostname']} ({values['management_ip']})",
                  self.db, actor)
        self.db.commit()
        return self.get_device(device_id)

    def update_device(self, device_id, data, actor):
        existing = self.devices.get(device_id)
        if not existing:
            raise NotFoundError("Không tìm thấy thiết bị")
        values = self._validate_device(data, existing)
        self._check_unique(values, device_id)
        self.devices.update(device_id, updated_at=now_str(), **values)
        audit_log("DEVICE_UPDATE", "device", device_id,
                  f"Cập nhật thiết bị {existing['hostname']}: {', '.join(values) or '-'}", self.db, actor)
        self.db.commit()
        return self.get_device(device_id)

    def retire_device(self, device_id, actor):
        """Xóa mềm: chuyển trạng thái 'retired' và đóng các cảnh báo đang mở."""
        existing = self.devices.get(device_id)
        if not existing:
            raise NotFoundError("Không tìm thấy thiết bị")
        if existing["status"] == "retired":
            raise ConflictError("Thiết bị đã được loại bỏ trước đó")
        ts = now_str()
        self.devices.update(device_id, status="retired", updated_at=ts)
        for a in self.alerts.list_active_for_device(device_id):
            self.alerts.update(a["id"], status="resolved", resolved_at=ts)
        audit_log("DEVICE_RETIRE", "device", device_id, f"Loại bỏ (soft delete) thiết bị {existing['hostname']}",
                  self.db, actor)
        self.db.commit()
        return self.devices.get(device_id)

    # ---- Interfaces -------------------------------------------------
    def list_interfaces(self, device_id):
        if not self.devices.get(device_id):
            raise NotFoundError("Không tìm thấy thiết bị")
        return self.interfaces.list_for_device(device_id)

    def _validate_interface(self, data, partial=False):
        out = {}
        if not partial or "name" in data:
            out["name"] = clean_str(data, "name", "Tên cổng", required=True, max_len=40)
        if not partial or "speed_mbps" in data:
            out["speed_mbps"] = clean_int(data, "speed_mbps", "Tốc độ", minimum=1, maximum=1000000)
        if not partial or "mac_address" in data:
            out["mac_address"] = validate_mac(data.get("mac_address"))
        if not partial or "ip_address" in data:
            ip = data.get("ip_address")
            out["ip_address"] = validate_ipv4(ip) if ip not in (None, "") else None
        if not partial or "vlan_id" in data:
            vlan_id = clean_int(data, "vlan_id", "VLAN", minimum=1)
            if vlan_id is not None and not self.vlans.get(vlan_id):
                raise ValidationError("VLAN không tồn tại")
            out["vlan_id"] = vlan_id
        for key, label in (("admin_status", "Trạng thái quản trị"), ("oper_status", "Trạng thái vận hành")):
            if not partial or key in data:
                out[key] = clean_choice(data, key, label, ("up", "down"), required=False, default="up")
        if not partial or "description" in data:
            out["description"] = clean_str(data, "description", "Mô tả", max_len=200)
        return out

    def create_interface(self, device_id, data, actor):
        device = self.devices.get(device_id)
        if not device:
            raise NotFoundError("Không tìm thấy thiết bị")
        values = self._validate_interface(data)
        if self.interfaces.get_by_name(device_id, values["name"]):
            raise ConflictError(f"Cổng '{values['name']}' đã tồn tại trên {device['hostname']}")
        iid = self.interfaces.insert(device_id=device_id, **values)
        audit_log("INTERFACE_CREATE", "interface", iid, f"Thêm cổng {values['name']} cho {device['hostname']}",
                  self.db, actor)
        self.db.commit()
        return self.interfaces.get(iid)

    def update_interface(self, interface_id, data, actor):
        iface = self.interfaces.get(interface_id)
        if not iface:
            raise NotFoundError("Không tìm thấy cổng giao tiếp")
        values = self._validate_interface(data, partial=True)
        if "name" in values and values["name"] != iface["name"]:
            if self.interfaces.get_by_name(iface["device_id"], values["name"]):
                raise ConflictError(f"Cổng '{values['name']}' đã tồn tại")
        self.interfaces.update(interface_id, **values)
        audit_log("INTERFACE_UPDATE", "interface", interface_id, f"Cập nhật cổng {iface['name']}: {', '.join(values)}",
                  self.db, actor)
        self.db.commit()
        return self.interfaces.get(interface_id)

    # ---- Vị trí / rack ---------------------------------------------
    def list_locations(self):
        return self.locations.list_with_counts()

    def list_racks(self):
        return self.racks.list_with_location()

    # ---- Topology ---------------------------------------------------
    def topology(self):
        latest = {m["device_id"]: m for m in self.metrics.latest_per_device()}
        nodes = []
        ids = set()
        for d in self.devices.list("status <> 'retired'"):
            m = latest.get(d["id"]) or {}
            ids.add(d["id"])
            nodes.append({
                "id": d["id"], "hostname": d["hostname"], "device_type": d["device_type"], "status": d["status"],
                "critical_level": d["critical_level"], "management_ip": d["management_ip"], "vendor": d["vendor"],
                "model": d["model"], "tier": TIERS.get(d["device_type"], 5),
                "cpu_pct": m.get("cpu_pct"), "latency_ms": m.get("latency_ms"),
            })
        links = [k for k in self.links.list_with_names()
                 if k["source_device_id"] in ids and k["target_device_id"] in ids]
        return {"nodes": nodes, "links": links}

    def create_link(self, data, actor):
        src = clean_int(data, "source_device_id", "Thiết bị nguồn", required=True, minimum=1)
        dst = clean_int(data, "target_device_id", "Thiết bị đích", required=True, minimum=1)
        if src == dst:
            raise ValidationError("Thiết bị nguồn và đích phải khác nhau")
        ds, dt = self.devices.get(src), self.devices.get(dst)
        if not ds or not dt:
            raise ValidationError("Thiết bị nguồn hoặc đích không tồn tại")
        values = {
            "source_device_id": src, "target_device_id": dst,
            "source_interface": clean_str(data, "source_interface", "Cổng nguồn", max_len=40),
            "target_interface": clean_str(data, "target_interface", "Cổng đích", max_len=40),
            "link_type": clean_choice(data, "link_type", "Loại liên kết", LINK_TYPES),
            "bandwidth_mbps": clean_int(data, "bandwidth_mbps", "Băng thông", minimum=1, default=1000),
            "status": clean_choice(data, "status", "Trạng thái", LINK_STATUSES, required=False, default="up"),
        }
        for k in self.links.find_between(src, dst):
            same = (k["source_device_id"] == src and k["source_interface"] == values["source_interface"]
                    and k["target_interface"] == values["target_interface"])
            rev = (k["source_device_id"] == dst and k["source_interface"] == values["target_interface"]
                   and k["target_interface"] == values["source_interface"])
            if same or rev:
                raise ConflictError("Liên kết giữa hai cổng này đã tồn tại")
        lid = self.links.insert(**values)
        audit_log("LINK_CREATE", "link", lid, f"Tạo liên kết {ds['hostname']} ↔ {dt['hostname']}", self.db, actor)
        self.db.commit()
        return self.links.get(lid)

    def delete_link(self, link_id, actor):
        link = self.links.get(link_id)
        if not link:
            raise NotFoundError("Không tìm thấy liên kết")
        self.links.delete(link_id)
        audit_log("LINK_DELETE", "link", link_id, f"Xóa liên kết #{link_id}", self.db, actor)
        self.db.commit()
