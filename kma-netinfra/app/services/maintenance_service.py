"""Dịch vụ quản lý lịch bảo trì thiết bị mạng."""
from ..errors import ConflictError, NotFoundError, ValidationError
from ..models.repositories import DeviceRepository, MaintenanceRepository, UserRepository
from ..security.auth import audit_log
from ..utils import clean_choice, clean_int, clean_str, now_str, parse_datetime

MAINT_STATUSES = ("planned", "in_progress", "completed", "cancelled")
MAINT_TRANSITIONS = {
    "planned": ("in_progress", "cancelled"),
    "in_progress": ("completed", "cancelled"),
    "completed": (),
    "cancelled": (),
}


class MaintenanceService:
    def __init__(self, db):
        self.db = db
        self.maint = MaintenanceRepository(db)
        self.devices = DeviceRepository(db)
        self.users = UserRepository(db)

    def list_schedules(self):
        return self.maint.list_full()

    def create_schedule(self, data, actor):
        title = clean_str(data, "title", "Tiêu đề bảo trì", required=True, max_len=200)
        device_id = clean_int(data, "device_id", "Thiết bị", required=True, minimum=1)
        device = self.devices.get(device_id)
        if not device:
            raise NotFoundError("Thiết bị không tồn tại")
        tech_id = clean_int(data, "technician_id", "Kỹ thuật viên", minimum=1) or actor["id"]
        tech = self.users.get(tech_id)
        if not tech or not tech["is_active"]:
            raise ValidationError("Kỹ thuật viên không tồn tại hoặc đã bị khóa")
        start = parse_datetime(data.get("scheduled_start"), "Thời gian bắt đầu")
        end = parse_datetime(data.get("scheduled_end"), "Thời gian kết thúc")
        if end <= start:
            raise ValidationError("Thời gian kết thúc phải sau thời gian bắt đầu")
        overlap = self.maint.find_overlap(device_id, start, end)
        if overlap:
            raise ConflictError(
                f"Trùng lịch bảo trì với '{overlap['title']}' ({overlap['scheduled_start']} - {overlap['scheduled_end']})"
            )
        notes = clean_str(data, "notes", "Ghi chú", max_len=2000)
        mid = self.maint.insert(
            title=title,
            device_id=device_id,
            technician_id=tech_id,
            scheduled_start=start,
            scheduled_end=end,
            status="planned",
            notes=notes,
            created_at=now_str(),
        )
        audit_log(
            "MAINTENANCE_CREATE",
            "maintenance",
            mid,
            f"Lập lịch bảo trì '{title}' cho {device['hostname']} ({start} → {end})",
            self.db,
            actor,
        )
        self.db.commit()
        return self.maint.get_full(mid)

    def change_status(self, maint_id, data, actor):
        m = self.maint.get(maint_id)
        if not m:
            raise NotFoundError("Không tìm thấy lịch bảo trì")
        target = clean_choice(data, "status", "Trạng thái bảo trì", MAINT_STATUSES)
        if target not in MAINT_TRANSITIONS[m["status"]]:
            raise ConflictError(f"Không thể chuyển trạng thái bảo trì từ '{m['status']}' sang '{target}'")
        notes = clean_str(data, "notes", "Ghi chú", max_len=2000)
        upd = {"status": target}
        if notes is not None:
            upd["notes"] = notes
        self.maint.update(maint_id, **upd)
        # Khi bắt đầu bảo trì -> chuyển thiết bị sang 'maintenance' để tạm dừng cảnh báo
        # Khi hoàn thành / hủy từ in_progress -> khôi phục thiết bị về 'active'
        device = self.devices.get(m["device_id"])
        if device and device["status"] != "retired":
            if target == "in_progress":
                self.devices.update(device["id"], status="maintenance", updated_at=now_str())
            elif m["status"] == "in_progress" and target in ("completed", "cancelled"):
                self.devices.update(device["id"], status="active", updated_at=now_str())
        audit_log(
            "MAINTENANCE_STATUS",
            "maintenance",
            maint_id,
            f"Lịch bảo trì #{maint_id} ({m['title']}): {m['status']} → {target}",
            self.db,
            actor,
        )
        self.db.commit()
        return self.maint.get_full(maint_id)
