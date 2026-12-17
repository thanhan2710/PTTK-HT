"""Điểm khởi chạy hệ thống KMA-NetInfra (http://127.0.0.1:5055)."""
import os
import sys

# Đảm bảo import được package app và database
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.config import Config
from database.seed_kma import seed


def main():
    db_path = Config.DB_PATH
    if not os.path.exists(db_path):
        print(f"[KMA-NetInfra] Đang khởi tạo cơ sở dữ liệu mẫu tại: {db_path}")
        seed(db_path)
    app = create_app()
    port = int(os.environ.get("KMA_PORT", "5055"))
    print(f"[KMA-NetInfra] Hệ thống đang chạy tại http://127.0.0.1:{port}")
    app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False)


if __name__ == "__main__":
    main()
