"""Bảo mật: xác thực phiên, phân quyền theo vai trò (RBAC), ghi nhật ký kiểm toán."""
from functools import wraps

from flask import g, has_request_context, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from ..database import get_db
from ..models.repositories import AuditLogRepository, UserRepository
from ..utils import now_str

ALL_ROLES = ("ADMIN", "ENGINEER", "OPERATOR", "LEADER", "USER")
# Nhóm vai trò thường dùng
STAFF = ("ADMIN", "ENGINEER", "OPERATOR", "LEADER")     # được xem toàn bộ hệ thống
ENGINEERS = ("ADMIN", "ENGINEER")
OPERATORS = ("ADMIN", "ENGINEER", "OPERATOR")


def hash_password(password):
    """Băm mật khẩu bằng PBKDF2-SHA256 (có salt)."""
    return generate_password_hash(password, method="pbkdf2:sha256", salt_length=16)


def verify_password(password_hash, password):
    return check_password_hash(password_hash, password)


def _json_error(message, status):
    resp = jsonify({"error": message})
    resp.status_code = status
    return resp


def load_current_user():
    """Nạp người dùng hiện tại từ session vào g.user (None nếu chưa đăng nhập / bị khóa)."""
    if "user" in g.__dict__ and g.user is not None:
        return g.user
    uid = session.get("user_id")
    g.user = None
    if uid:
        user = UserRepository(get_db()).get(uid)
        if user and user["is_active"]:
            user.pop("password_hash", None)
            g.user = user
        else:
            session.clear()
    return g.user


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if load_current_user() is None:
            return _json_error("Bạn chưa đăng nhập hoặc phiên làm việc đã hết hạn", 401)
        return fn(*args, **kwargs)
    return wrapper


def require_roles(*roles):
    """Chỉ cho phép các vai trò nêu trong 'roles' (ADMIN luôn được phép)."""
    allowed = set(roles) | {"ADMIN"}

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            user = load_current_user()
            if user is None:
                return _json_error("Bạn chưa đăng nhập hoặc phiên làm việc đã hết hạn", 401)
            if user["role"] not in allowed:
                audit_log("ACCESS_DENIED", "endpoint", request.path,
                          f"{request.method} {request.path} bị từ chối với vai trò {user['role']}")
                get_db().commit()
                return _json_error("Bạn không có quyền thực hiện chức năng này", 403)
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def audit_log(action, entity_type=None, entity_id=None, details=None, db=None, actor=None):
    """Ghi một dòng vào audit_logs (kèm IP nguồn). Không tự commit."""
    db = db or get_db()
    ip = "system"
    if has_request_context():
        ip = request.headers.get("X-Forwarded-For", request.remote_addr) or "unknown"
        if actor is None:
            actor = g.get("user")
    AuditLogRepository(db).insert(
        user_id=actor["id"] if actor else None,
        username=actor["username"] if actor else "system",
        action=action,
        entity_type=entity_type,
        entity_id=None if entity_id is None else str(entity_id),
        details=details,
        ip_address=ip,
        created_at=now_str(),
    )
