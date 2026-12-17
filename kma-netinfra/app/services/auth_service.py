"""Dịch vụ xác thực và quản trị người dùng."""
import re
import secrets
from datetime import timedelta

from ..errors import AuthError, ConflictError, NotFoundError, TooManyAttempts, ValidationError
from ..models.repositories import UserRepository, AuditLogRepository
from ..security.auth import ALL_ROLES, audit_log, hash_password, verify_password
from ..utils import clean_choice, clean_str, now, now_str

USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,32}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_password_policy(password):
    if not isinstance(password, str) or len(password) < 8:
        raise ValidationError("Mật khẩu phải có ít nhất 8 ký tự")
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        raise ValidationError("Mật khẩu phải chứa cả chữ cái và chữ số")


class AuthService:
    def __init__(self, db, max_attempts=5, lock_seconds=300):
        self.db = db
        self.users = UserRepository(db)
        self.audit = AuditLogRepository(db)
        self.max_attempts = max_attempts
        self.lock_seconds = lock_seconds

    # ---- Đăng nhập --------------------------------------------------
    def _check_lock(self, username):
        since = now_str(now() - timedelta(seconds=self.lock_seconds))
        count, last = self.audit.count_failed_since(username, since)
        return count >= self.max_attempts

    def login(self, username, password):
        username = (username or "").strip() if isinstance(username, str) else ""
        if not username or not isinstance(password, str) or not password:
            raise ValidationError("Vui lòng nhập tên đăng nhập và mật khẩu")
        user = self.users.get_by_username(username)
        actor = {"id": user["id"] if user else None, "username": username}
        if self._check_lock(username):
            audit_log("LOGIN_BLOCKED", "user", actor["id"],
                      f"Tài khoản '{username}' đang bị khóa tạm thời do đăng nhập sai nhiều lần", self.db, actor)
            self.db.commit()
            raise TooManyAttempts(f"Tài khoản tạm thời bị khóa {self.lock_seconds // 60} phút do đăng nhập sai quá "
                                  f"{self.max_attempts} lần. Vui lòng thử lại sau.")
        if not user or not verify_password(user["password_hash"], password):
            audit_log("LOGIN_FAILED", "user", actor["id"], f"Đăng nhập thất bại với tên '{username}'", self.db, actor)
            self.db.commit()
            raise AuthError("Tên đăng nhập hoặc mật khẩu không đúng")
        if not user["is_active"]:
            audit_log("LOGIN_FAILED", "user", user["id"], "Tài khoản đã bị vô hiệu hóa", self.db, actor)
            self.db.commit()
            raise AuthError("Tài khoản đã bị vô hiệu hóa. Liên hệ quản trị viên.")
        self.users.update(user["id"], last_login=now_str())
        audit_log("LOGIN_SUCCESS", "user", user["id"], "Đăng nhập thành công", self.db, actor)
        self.db.commit()
        return self.users.get_public(user["id"])

    def log_logout(self, actor):
        if actor:
            audit_log("LOGOUT", "user", actor["id"], "Đăng xuất", self.db, actor)
            self.db.commit()

    def change_password(self, actor, old_password, new_password):
        user = self.users.get(actor["id"])
        if not verify_password(user["password_hash"], old_password or ""):
            raise ValidationError("Mật khẩu hiện tại không đúng")
        validate_password_policy(new_password)
        if old_password == new_password:
            raise ValidationError("Mật khẩu mới phải khác mật khẩu hiện tại")
        self.users.update(user["id"], password_hash=hash_password(new_password))
        audit_log("PASSWORD_CHANGE", "user", user["id"], "Người dùng tự đổi mật khẩu", self.db, actor)
        self.db.commit()

    # ---- Quản trị người dùng ---------------------------------------
    def list_users(self):
        return self.users.list_public()

    def list_assignable(self):
        return self.users.list_assignable()

    def _validate_profile(self, data, partial=False):
        out = {}
        out["full_name"] = clean_str(data, "full_name", "Họ tên", required=not partial, max_len=100)
        email = clean_str(data, "email", "Email", max_len=120)
        if email and not EMAIL_RE.match(email):
            raise ValidationError("Email không hợp lệ")
        out["email"] = email
        out["department"] = clean_str(data, "department", "Đơn vị", max_len=100)
        out["role"] = clean_choice(data, "role", "Vai trò", ALL_ROLES, required=not partial)
        return {k: v for k, v in out.items() if not (partial and k not in data)}

    def create_user(self, data, actor):
        username = clean_str(data, "username", "Tên đăng nhập", required=True, max_len=32)
        if not USERNAME_RE.match(username):
            raise ValidationError("Tên đăng nhập 3–32 ký tự, chỉ gồm chữ, số, '_', '.', '-'")
        if self.users.get_by_username(username):
            raise ConflictError(f"Tên đăng nhập '{username}' đã tồn tại")
        password = data.get("password")
        validate_password_policy(password)
        profile = self._validate_profile(data)
        uid = self.users.insert(username=username, password_hash=hash_password(password), is_active=1,
                                created_at=now_str(), **profile)
        audit_log("USER_CREATE", "user", uid, f"Tạo tài khoản {username} ({profile['role']})", self.db, actor)
        self.db.commit()
        return self.users.get_public(uid)

    def update_user(self, user_id, data, actor):
        user = self.users.get(user_id)
        if not user:
            raise NotFoundError("Không tìm thấy người dùng")
        profile = self._validate_profile(data, partial=True)
        if profile.get("role") and profile["role"] != "ADMIN" and user["role"] == "ADMIN" and user_id == actor["id"]:
            raise ConflictError("Không thể tự hạ quyền quản trị viên của chính mình")
        self.users.update(user_id, **profile)
        audit_log("USER_UPDATE", "user", user_id, f"Cập nhật hồ sơ {user['username']}: {', '.join(profile) or '-'}",
                  self.db, actor)
        self.db.commit()
        return self.users.get_public(user_id)

    def toggle_user(self, user_id, actor):
        user = self.users.get(user_id)
        if not user:
            raise NotFoundError("Không tìm thấy người dùng")
        if user_id == actor["id"]:
            raise ConflictError("Không thể vô hiệu hóa chính tài khoản đang đăng nhập")
        new_state = 0 if user["is_active"] else 1
        self.users.update(user_id, is_active=new_state)
        audit_log("USER_ENABLE" if new_state else "USER_DISABLE", "user", user_id,
                  f"{'Kích hoạt' if new_state else 'Vô hiệu hóa'} tài khoản {user['username']}", self.db, actor)
        self.db.commit()
        return self.users.get_public(user_id)

    def reset_password(self, user_id, new_password, actor):
        user = self.users.get(user_id)
        if not user:
            raise NotFoundError("Không tìm thấy người dùng")
        generated = False
        if not new_password:
            new_password = "Kma@" + secrets.token_hex(4) + "9"
            generated = True
        validate_password_policy(new_password)
        self.users.update(user_id, password_hash=hash_password(new_password))
        audit_log("PASSWORD_RESET", "user", user_id, f"Đặt lại mật khẩu cho {user['username']}", self.db, actor)
        self.db.commit()
        return {"user_id": user_id, "username": user["username"],
                "new_password": new_password if generated else None, "generated": generated}

    def audit_logs(self, limit=200, username=None, action=None, entity_type=None):
        try:
            limit = max(1, min(int(limit or 200), 2000))
        except (TypeError, ValueError):
            raise ValidationError("limit phải là số nguyên")
        return self.audit.search(limit, username, action, entity_type)
