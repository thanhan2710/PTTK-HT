"""Dịch vụ quản lý sự cố (incident ticket) với máy trạng thái."""
from ..errors import ConflictError, ForbiddenError, NotFoundError, ValidationError
from ..models.repositories import (AlertRepository, AuditLogRepository, DeviceRepository, IncidentRepository,
                                   UserRepository)
from ..security.auth import audit_log
from ..utils import clean_choice, clean_int, clean_str, now, now_str

PRIORITIES = ("LOW", "MEDIUM", "HIGH", "URGENT")
STATUSES = ("open", "assigned", "in_progress", "resolved", "closed")
TRANSITIONS = {
    "open": ("assigned",),
    "assigned": ("in_progress", "open"),
    "in_progress": ("resolved", "assigned"),
    "resolved": ("closed", "in_progress"),
    "closed": (),
}
SEVERITY_TO_PRIORITY = {"INFO": "LOW", "WARNING": "MEDIUM", "CRITICAL": "URGENT"}


class IncidentService:
    def __init__(self, db):
        self.db = db
        self.incidents = IncidentRepository(db)
        self.devices = DeviceRepository(db)
        self.users = UserRepository(db)
        self.alerts = AlertRepository(db)
        self.audit = AuditLogRepository(db)

    def list_incidents(self, actor, status=None):
        if status and status not in STATUSES:
            raise ValidationError("Trạng thái sự cố không hợp lệ")
        reporter = actor["id"] if actor["role"] == "USER" else None
        return self.incidents.search(status, reporter)

    def get_incident(self, ticket_id, actor):
        t = self.incidents.get_full(ticket_id)
        if not t:
            raise NotFoundError("Không tìm thấy phiếu sự cố")
        if actor["role"] == "USER" and t["reporter_id"] != actor["id"]:
            raise ForbiddenError("Bạn chỉ được xem phiếu sự cố do mình báo cáo")
        t["allowed_transitions"] = list(TRANSITIONS[t["status"]])
        t["timeline"] = self._timeline(t)
        return t

    def _timeline(self, t):
        events = [{"time": t["created_at"], "actor": t["reporter_name"], "action": "TICKET_CREATE",
                   "text": f"Phiếu {t['ticket_code']} được tạo bởi {t['reporter_name']}"}]
        for log in self.audit.for_entity("incident", t["id"]):
            events.append({"time": log["created_at"], "actor": log["username"], "action": log["action"],
                           "text": log["details"]})
        return sorted(events, key=lambda e: e["time"])

    def _new_ticket(self, actor, title, description, priority, device_id, alert_id=None):
        ts = now()
        code = self.incidents.next_code(ts.year)
        tid = self.incidents.insert(ticket_code=code, title=title, description=description, priority=priority,
                                    status="open", device_id=device_id, alert_id=alert_id, reporter_id=actor["id"],
                                    created_at=now_str(ts), updated_at=now_str(ts))
        audit_log("INCIDENT_CREATE", "incident", tid, f"Tạo phiếu sự cố {code}: {title}", self.db, actor)
        self.db.commit()
        return tid

    def create_incident(self, data, actor):
        title = clean_str(data, "title", "Tiêu đề", required=True, max_len=200)
        description = clean_str(data, "description", "Mô tả", max_len=4000)
        priority = clean_choice(data, "priority", "Mức ưu tiên", PRIORITIES, required=False, default="MEDIUM")
        device_id = clean_int(data, "device_id", "Thiết bị", minimum=1)
        if device_id is not None and not self.devices.get(device_id):
            raise ValidationError("Thiết bị không tồn tại")
        tid = self._new_ticket(actor, title, description, priority, device_id)
        return self.incidents.get_full(tid)

    def create_from_alert(self, alert_id, actor):
        alert = self.alerts.get_full(alert_id)
        if not alert:
            raise NotFoundError("Không tìm thấy cảnh báo")
        existing = self.incidents.find_by_alert(alert_id)
        if existing:
            raise ConflictError(f"Cảnh báo đã có phiếu sự cố {existing['ticket_code']}")
        tid = self._new_ticket(actor, f"[Cảnh báo] {alert['title']}",
                               f"Phiếu tạo tự động từ cảnh báo #{alert_id} ({alert['severity']}).\n{alert['message'] or ''}",
                               SEVERITY_TO_PRIORITY.get(alert["severity"], "MEDIUM"), alert["device_id"], alert_id)
        return self.incidents.get_full(tid)

    def assign(self, ticket_id, data, actor):
        t = self.incidents.get(ticket_id)
        if not t:
            raise NotFoundError("Không tìm thấy phiếu sự cố")
        assignee_id = clean_int(data, "assignee_id", "Người xử lý", required=True, minimum=1)
        assignee = self.users.get(assignee_id)
        if not assignee or not assignee["is_active"]:
            raise ValidationError("Người xử lý không tồn tại hoặc đã bị vô hiệu hóa")
        if assignee["role"] not in ("ADMIN", "ENGINEER", "OPERATOR"):
            raise ValidationError("Chỉ có thể giao việc cho kỹ sư hoặc nhân viên vận hành")
        if t["status"] in ("resolved", "closed"):
            raise ConflictError("Không thể giao lại phiếu đã xử lý xong")
        new_status = "assigned" if t["status"] == "open" else t["status"]
        self.incidents.update(ticket_id, assignee_id=assignee_id, status=new_status, updated_at=now_str())
        audit_log("INCIDENT_ASSIGN", "incident", ticket_id,
                  f"Giao phiếu {t['ticket_code']} cho {assignee['full_name']}", self.db, actor)
        self.db.commit()
        return self.get_incident(ticket_id, actor)

    def change_status(self, ticket_id, data, actor):
        t = self.incidents.get(ticket_id)
        if not t:
            raise NotFoundError("Không tìm thấy phiếu sự cố")
        target = clean_choice(data, "status", "Trạng thái", STATUSES)
        if actor["role"] == "OPERATOR":
            if t["assignee_id"] != actor["id"]:
                raise ForbiddenError("Bạn chỉ được cập nhật phiếu được giao cho mình")
            if target == "closed":
                raise ForbiddenError("Chỉ kỹ sư mạng hoặc quản trị viên mới được đóng phiếu")
        if target not in TRANSITIONS[t["status"]]:
            raise ConflictError(f"Không thể chuyển trạng thái từ '{t['status']}' sang '{target}'")
        notes = clean_str(data, "resolution_notes", "Ghi chú xử lý", max_len=4000)
        if target in ("assigned", "in_progress") and not t["assignee_id"]:
            raise ValidationError("Cần giao phiếu cho người xử lý trước khi chuyển sang trạng thái này")
        values = {"status": target, "updated_at": now_str()}
        if target == "resolved":
            if not notes:
                raise ValidationError("Phải nhập ghi chú xử lý (resolution_notes) khi đánh dấu đã giải quyết")
            values.update(resolution_notes=notes, resolved_at=now_str())
        elif target == "in_progress" and t["status"] == "resolved":
            values.update(resolved_at=None)
        elif notes:
            values.update(resolution_notes=notes)
        self.incidents.update(ticket_id, **values)
        audit_log("INCIDENT_STATUS", "incident", ticket_id,
                  f"Phiếu {t['ticket_code']}: {t['status']} → {target}" + (f" ({notes})" if notes else ""),
                  self.db, actor)
        self.db.commit()
        return self.get_incident(ticket_id, actor)
