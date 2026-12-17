"""Cấu hình ứng dụng KMA-NetInfra."""
import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "data", "kma_netinfra.db")


class Config:
    """Cấu hình mặc định (có thể ghi đè bằng biến môi trường hoặc tham số create_app)."""

    BASE_DIR = BASE_DIR
    DB_PATH = os.environ.get("KMA_DB_PATH", DEFAULT_DB_PATH)
    SECRET_KEY = os.environ.get("KMA_SECRET_KEY", "kma-netinfra-dev-secret-change-me")
    POLL_INTERVAL_SEC = int(os.environ.get("KMA_POLL_INTERVAL", "30"))
    POLLER_ENABLED = True
    JSON_AS_ASCII = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024
    LOGIN_MAX_ATTEMPTS = 5
    LOGIN_LOCK_SECONDS = 300


class TestConfig(Config):
    """Cấu hình dùng cho kiểm thử: tắt poller."""

    TESTING = True
    POLLER_ENABLED = False
