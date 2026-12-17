"""Dịch vụ sao lưu, xác minh toàn vẹn SHA-256, so sánh (diff) và khôi phục cấu hình."""
import difflib
import hashlib

from ..errors import NotFoundError, ValidationError
from ..models.repositories import ConfigBackupRepository, DeviceRepository, InterfaceRepository
from ..security.auth import audit_log
from ..utils import clean_str, now_str


def sha256_text(text):
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()


class BackupService:
    def __init__(self, db):
        self.db = db
        self.backups = ConfigBackupRepository(db)
        self.devices = DeviceRepository(db)
        self.interfaces = InterfaceRepository(db)

    def _enrich(self, item):
        if not item:
            return None
        computed = sha256_text(item["config_content"])
        item["integrity_ok"] = (computed == item["checksum_sha256"])
        return item

    def _generate_config_template(self, device):
        ifaces = self.interfaces.list_for_device(device["id"])
        lines = [
            f"! KMA-NetInfra Running Configuration Snapshot",
            f"! Hostname: {device['hostname']} | Model: {device['vendor']} {device['model']}",
            f"! Captured at: {now_str()}",
            "version 17.6",
            f"hostname {device['hostname']}",
            "service timestamps log datetime msec",
            "aaa new-model",
            "ntp server 10.10.10.5 prefer",
            "snmp-server community KMA_RO_MONITOR RO",
            f"logging host 10.10.10.20",
            "!",
        ]
        for iface in ifaces:
            lines.append(f"interface {iface['name']}")
            if iface.get("description"):
                lines.append(f" description {iface['description']}")
            if iface.get("ip_address"):
                lines.append(f" ip address {iface['ip_address']} 255.255.255.0")
            if iface.get("vlan_number"):
                lines.append(f" switchport access vlan {iface['vlan_number']}")
            if iface.get("admin_status") == "down":
                lines.append(" shutdown")
            else:
                lines.append(" no shutdown")
            lines.append("!")
        lines.extend([
            "ip ssh version 2",
            "line vty 0 4",
            " transport input ssh",
            "!",
            "end",
        ])
        return "\n".join(lines) + "\n"

    def list_for_device(self, device_id):
        if not self.devices.get(device_id):
            raise NotFoundError("Không tìm thấy thiết bị")
        items = self.backups.list_for_device(device_id)
        return [self._enrich(i) for i in items]

    def get_backup(self, backup_id):
        item = self.backups.get_full(backup_id)
        if not item:
            raise NotFoundError("Không tìm thấy bản sao lưu cấu hình")
        return self._enrich(item)

    def create_backup(self, device_id, data, actor):
        device = self.devices.get(device_id)
        if not device:
            raise NotFoundError("Không tìm thấy thiết bị")
        content = data.get("config_content")
        if content is None or (isinstance(content, str) and not content.strip()):
            content = self._generate_config_template(device)
        notes = clean_str(data, "notes", "Ghi chú sao lưu", max_len=1000) or "Sao lưu cấu hình định kỳ"
        cnt = self.backups.count_for_device(device_id)
        version_tag = clean_str(data, "version_tag", "Phiên bản", max_len=50) or f"v{cnt + 1}.0"
        checksum = sha256_text(content)
        bid = self.backups.insert(
            device_id=device_id,
            version_tag=version_tag,
            config_content=content,
            checksum_sha256=checksum,
            created_by=actor["id"],
            notes=notes,
            created_at=now_str(),
        )
        audit_log(
            "BACKUP_CREATE",
            "config_backup",
            bid,
            f"Sao lưu cấu hình {device['hostname']} phiên bản {version_tag} (SHA-256: {checksum[:12]}...)",
            self.db,
            actor,
        )
        self.db.commit()
        return self.get_backup(bid)

    def diff_backups(self, id_a, id_b):
        if not id_a or not id_b:
            raise ValidationError("Cần chọn đủ hai bản sao lưu (a và b) để so sánh")
        a = self.get_backup(id_a)
        b = self.get_backup(id_b)
        lines_a = (a["config_content"] or "").splitlines()
        lines_b = (b["config_content"] or "").splitlines()
        unified = list(difflib.unified_diff(
            lines_a,
            lines_b,
            fromfile=f"{a['device_hostname']} ({a['version_tag']})",
            tofile=f"{b['device_hostname']} ({b['version_tag']})",
            lineterm="",
        ))
        matcher = difflib.SequenceMatcher(None, lines_a, lines_b)
        rows = []
        la_no = 1
        lb_no = 1
        added = 0
        removed = 0
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "equal":
                for k in range(i2 - i1):
                    rows.append({"type": "same", "left_no": la_no, "left": lines_a[i1 + k],
                                 "right_no": lb_no, "right": lines_b[j1 + k]})
                    la_no += 1
                    lb_no += 1
            elif tag == "delete":
                for k in range(i1, i2):
                    rows.append({"type": "del", "left_no": la_no, "left": lines_a[k],
                                 "right_no": None, "right": ""})
                    la_no += 1
                    removed += 1
            elif tag == "insert":
                for k in range(j1, j2):
                    rows.append({"type": "add", "left_no": None, "left": "",
                                 "right_no": lb_no, "right": lines_b[k]})
                    lb_no += 1
                    added += 1
            elif tag == "replace":
                span = max(i2 - i1, j2 - j1)
                for k in range(span):
                    l_txt = lines_a[i1 + k] if i1 + k < i2 else ""
                    r_txt = lines_b[j1 + k] if j1 + k < j2 else ""
                    l_n = la_no if i1 + k < i2 else None
                    r_n = lb_no if j1 + k < j2 else None
                    if l_n is not None:
                        la_no += 1
                        removed += 1
                    if r_n is not None:
                        lb_no += 1
                        added += 1
                    rows.append({"type": "change", "left_no": l_n, "left": l_txt,
                                 "right_no": r_n, "right": r_txt})
        return {
            "a": {k: a[k] for k in ("id", "device_hostname", "version_tag", "created_at", "checksum_sha256", "integrity_ok")},
            "b": {k: b[k] for k in ("id", "device_hostname", "version_tag", "created_at", "checksum_sha256", "integrity_ok")},
            "unified": unified,
            "rows": rows,
            "stats": {"added": added, "removed": removed},
        }

    def restore_backup(self, backup_id, actor):
        src = self.get_backup(backup_id)
        if not src["integrity_ok"]:
            raise ValidationError("Cảnh báo: Bản sao lưu không toàn vẹn (sai lệch SHA-256), không thể khôi phục!")
        cnt = self.backups.count_for_device(src["device_id"])
        new_tag = f"v{cnt + 1}.0-restore"
        checksum = sha256_text(src["config_content"])
        bid = self.backups.insert(
            device_id=src["device_id"],
            version_tag=new_tag,
            config_content=src["config_content"],
            checksum_sha256=checksum,
            created_by=actor["id"],
            notes=f"Khôi phục từ phiên bản {src['version_tag']} (backup #{src['id']})",
            created_at=now_str(),
        )
        audit_log(
            "BACKUP_RESTORE",
            "config_backup",
            bid,
            f"Khôi phục cấu hình {src['device_hostname']} từ {src['version_tag']} → {new_tag}",
            self.db,
            actor,
        )
        self.db.commit()
        return self.get_backup(bid)
