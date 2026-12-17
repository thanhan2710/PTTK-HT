"""Lớp truy cập kết nối SQLite."""
import os
import sqlite3
from contextlib import contextmanager

from flask import current_app, g

SCHEMA_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "database", "schema.sql"))


def connect(db_path):
    """Tạo kết nối SQLite độc lập (dùng cho poller, seed, script)."""
    directory = os.path.dirname(os.path.abspath(db_path))
    os.makedirs(directory, exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def get_db():
    """Kết nối SQLite gắn với request hiện tại (flask.g)."""
    if "db" not in g:
        g.db = connect(current_app.config["DB_PATH"])
    return g.db


def close_db(exc=None):
    db = g.pop("db", None)
    if db is not None:
        if exc is not None:
            db.rollback()
        db.close()


def init_db(db_path=None):
    """Thực thi database/schema.sql để tạo các bảng."""
    path = db_path or current_app.config["DB_PATH"]
    conn = connect(path)
    with open(SCHEMA_PATH, "r", encoding="utf-8") as fh:
        conn.executescript(fh.read())
    conn.commit()
    conn.close()


@contextmanager
def transaction(db):
    """Ngữ cảnh giao dịch: commit khi thành công, rollback khi lỗi."""
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
