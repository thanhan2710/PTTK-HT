"""Luồng nền (Background Worker) định kỳ thu thập telemetry và đánh giá cảnh báo."""
import threading
import logging

from ..database import connect
from ..services.monitoring_service import MonitoringService

logger = logging.getLogger(__name__)


class MonitoringPoller(threading.Thread):
    def __init__(self, db_path, interval_sec=30):
        super().__init__(daemon=True, name="KMA-MonitoringPoller")
        self.db_path = db_path
        self.interval_sec = max(5, int(interval_sec))
        self._stop_event = threading.Event()

    def stop(self):
        self._stop_event.set()

    def run(self):
        # Đợi một nhịp ngắn ban đầu rồi thu thập định kỳ
        while not self._stop_event.wait(self.interval_sec):
            conn = None
            try:
                conn = connect(self.db_path)
                MonitoringService(conn).collect_all()
            except Exception as exc:
                logger.warning("Lỗi chu kỳ thu thập telemetry: %s", exc)
            finally:
                if conn is not None:
                    conn.close()
