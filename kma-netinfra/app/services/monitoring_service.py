"""Dịch vụ giám sát: thu thập số liệu, đánh giá luật cảnh báo, quản lý cảnh báo."""
import os
import random
import re
import subprocess
import time
from datetime import timedelta

from ..errors import ConflictError, NotFoundError, ValidationError
from ..models.repositories import AlertRepository, AlertRuleRepository, DeviceRepository, MetricRepository
from ..security.auth import audit_log
from ..utils import clean_choice, clean_float, clean_int, clean_str, now, now_str

METRIC_TYPES = ("cpu_pct", "memory_pct", "latency_ms", "packet_loss_pct", "device_down")
OPERATORS = (">", ">=", "<", "<=", "==")
SEVERITIES = ("INFO", "WARNING", "CRITICAL")
ALERT_STATUSES = ("open", "acknowledged", "resolved")
METRIC_LABELS = {"cpu_pct": ("CPU", "%"), "memory_pct": ("Bộ nhớ", "%"), "latency_ms": ("Độ trễ", " ms"),
                 "packet_loss_pct": ("Mất gói", "%"), "device_down": ("Trạng thái mất kết nối", "")}

# (cpu, mem, latency, bw_in, bw_out) trung bình theo loại thiết bị
PROFILES = {
    "CORE_SWITCH": (28, 45, 1.2, 3200, 2900), "DISTRIBUTION_SWITCH": (24, 40, 1.8, 1200, 1000),
    "ACCESS_SWITCH": (14, 32, 2.5, 300, 240), "ROUTER": (30, 50, 6.0, 800, 650),
    "FIREWALL": (38, 55, 3.0, 1500, 1300), "WIRELESS_CONTROLLER": (26, 48, 3.5, 400, 350),
    "ACCESS_POINT": (18, 36, 5.0, 90, 70), "SERVER": (35, 62, 2.0, 250, 300),
    "LOAD_BALANCER": (32, 52, 2.2, 900, 850),
}


def compare(value, operator, threshold):
    return {">": value > threshold, ">=": value >= threshold, "<": value < threshold,
            "<=": value <= threshold, "==": abs(value - threshold) < 1e-9}[operator]


def ping_host(ip, timeout_ms=1000):
    """Ping thật tới thiết bị (dùng cho thiết bị không mô phỏng). Trả về (ok, latency_ms)."""
    cmd = (["ping", "-n", "1", "-w", str(timeout_ms), ip] if os.name == "nt"
           else ["ping", "-c", "1", "-W", "1", ip])
    started = time.perf_counter()
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=4)
    except (subprocess.SubprocessError, OSError):
        return False, None
    elapsed = (time.perf_counter() - started) * 1000
    if res.returncode != 0 or "unreachable" in res.stdout.lower():
        return False, None
    m = re.search(r"time[=<]\s*([\d.]+)", res.stdout)
    return True, float(m.group(1)) if m else round(elapsed, 1)


class MonitoringService:
    def __init__(self, db, rng=None):
        self.db = db
        self.devices = DeviceRepository(db)
        self.metrics = MetricRepository(db)
        self.rules = AlertRuleRepository(db)
        self.alerts = AlertRepository(db)
        self.rng = rng or random.Random()
        self.spike_probability = 0.04
        self.outage_probability = 0.012
        self.recovery_probability = 0.35

    # ---- Mô phỏng / thu thập ---------------------------------------
    def _clamp(self, v, lo=0.0, hi=100.0):
        return max(lo, min(hi, v))

    def simulate_sample(self, device, previous):
        """Bước đi ngẫu nhiên có chặn quanh giá trị cơ sở, thỉnh thoảng đột biến/mất kết nối."""
        rng = self.rng
        base_cpu, base_mem, base_lat, base_in, base_out = PROFILES.get(device["device_type"], PROFILES["SERVER"])
        was_down = device["status"] == "down"
        if was_down:
            went_up = rng.random() < self.recovery_probability
            down = not went_up
        else:
            down = rng.random() < self.outage_probability
        if down:
            return {"cpu_pct": 0.0, "memory_pct": 0.0, "latency_ms": None, "packet_loss_pct": 100.0,
                    "bandwidth_in_mbps": 0.0, "bandwidth_out_mbps": 0.0, "status": "down"}
        prev = previous if previous and previous["status"] != "down" else None
        cpu = prev["cpu_pct"] if prev and prev["cpu_pct"] is not None else base_cpu
        mem = prev["memory_pct"] if prev and prev["memory_pct"] is not None else base_mem
        lat = prev["latency_ms"] if prev and prev["latency_ms"] is not None else base_lat
        bin_ = prev["bandwidth_in_mbps"] if prev and prev["bandwidth_in_mbps"] is not None else base_in
        bout = prev["bandwidth_out_mbps"] if prev and prev["bandwidth_out_mbps"] is not None else base_out
        cpu = self._clamp(cpu + rng.gauss(0, 3.0) + 0.15 * (base_cpu - cpu), 2, 99)
        mem = self._clamp(mem + rng.gauss(0, 1.2) + 0.1 * (base_mem - mem), 10, 98)
        lat = self._clamp(lat + rng.gauss(0, base_lat * 0.12) + 0.2 * (base_lat - lat), 0.2, 400)
        bin_ = max(0.0, bin_ + rng.gauss(0, base_in * 0.05) + 0.1 * (base_in - bin_))
        bout = max(0.0, bout + rng.gauss(0, base_out * 0.05) + 0.1 * (base_out - bout))
        loss = max(0.0, rng.gauss(0.15, 0.2))
        if rng.random() < self.spike_probability:
            kind = rng.choice(("cpu", "mem", "lat", "loss"))
            if kind == "cpu":
                cpu = self._clamp(cpu + rng.uniform(35, 55), 2, 99)
            elif kind == "mem":
                mem = self._clamp(mem + rng.uniform(25, 40), 10, 99)
            elif kind == "lat":
                lat = lat + rng.uniform(90, 220)
            else:
                loss = rng.uniform(2.5, 9)
        status = "degraded" if (cpu > 90 or lat > 100 or loss > 2) else "up"
        return {"cpu_pct": round(cpu, 1), "memory_pct": round(mem, 1), "latency_ms": round(lat, 2),
                "packet_loss_pct": round(loss, 2), "bandwidth_in_mbps": round(bin_, 1),
                "bandwidth_out_mbps": round(bout, 1), "status": status}

    def real_sample(self, device):
        ok, latency = ping_host(device["management_ip"])
        if not ok:
            return {"cpu_pct": None, "memory_pct": None, "latency_ms": None, "packet_loss_pct": 100.0,
                    "bandwidth_in_mbps": None, "bandwidth_out_mbps": None, "status": "down"}
        return {"cpu_pct": None, "memory_pct": None, "latency_ms": latency, "packet_loss_pct": 0.0,
                "bandwidth_in_mbps": None, "bandwidth_out_mbps": None,
                "status": "degraded" if latency and latency > 100 else "up"}

    def collect_device(self, device, collected_at=None):
        previous = self.metrics.latest_for_device(device["id"])
        sample = self.simulate_sample(device, previous) if device["simulated"] else self.real_sample(device)
        sample["device_id"] = device["id"]
        sample["collected_at"] = collected_at or now_str()
        self.metrics.insert(**sample)
        # đồng bộ trạng thái thiết bị theo kết quả đo
        if sample["status"] == "down" and device["status"] == "active":
            self.devices.update(device["id"], status="down", updated_at=sample["collected_at"])
            device = dict(device, status="down")
        elif sample["status"] != "down" and device["status"] == "down":
            self.devices.update(device["id"], status="active", updated_at=sample["collected_at"])
            device = dict(device, status="active")
        return device, sample

    def collect_all(self):
        """Thu thập số liệu cho mọi thiết bị (bỏ qua 'maintenance' và 'retired'), rồi đánh giá cảnh báo."""
        rules = self.rules.list_enabled()
        summary = {"collected": 0, "skipped": 0, "alerts_opened": 0, "alerts_resolved": 0}
        for device in self.devices.list_monitorable():
            if device["status"] == "maintenance":
                summary["skipped"] += 1
                continue
            device, sample = self.collect_device(device)
            opened, resolved = self.evaluate_device(device, sample, rules)
            summary["collected"] += 1
            summary["alerts_opened"] += opened
            summary["alerts_resolved"] += resolved
        self.db.commit()
        return summary

    def evaluate_device(self, device, sample, rules=None):
        """Đánh giá các luật đang bật; mở cảnh báo mới (không trùng) hoặc tự đóng khi hết vi phạm."""
        rules = self.rules.list_enabled() if rules is None else rules
        is_down = sample["status"] == "down"
        opened = resolved = 0
        for rule in rules:
            if rule["metric_type"] == "device_down":
                value = 1.0 if is_down else 0.0
            elif is_down:
                continue
            else:
                value = sample.get(rule["metric_type"])
                if value is None:
                    continue
            violated = compare(value, rule["operator"], rule["threshold_value"])
            active = self.alerts.find_active(device["id"], rule["id"])
            if violated and not active:
                label, unit = METRIC_LABELS[rule["metric_type"]]
                self.alerts.insert(
                    device_id=device["id"], rule_id=rule["id"], severity=rule["severity"],
                    title=f"{rule['name']} - {device['hostname']}",
                    message=(f"{device['hostname']} ({device['management_ip']}) mất kết nối" if rule["metric_type"] == "device_down"
                             else f"{label} của {device['hostname']} = {value:.1f}{unit}, vượt ngưỡng {rule['operator']} {rule['threshold_value']:g}{unit}"),
                    metric_value=value, status="open", created_at=sample["collected_at"])
                opened += 1
            elif not violated and active:
                self.alerts.update(active["id"], status="resolved", resolved_at=sample["collected_at"])
                resolved += 1
        return opened, resolved

    # ---- Truy vấn ---------------------------------------------------
    def overview(self):
        latest = {m["device_id"]: m for m in self.metrics.latest_per_device()}
        open_counts = {r["device_id"]: r["n"] for r in self.db.execute(
            "SELECT device_id, COUNT(*) AS n FROM alerts WHERE status IN ('open','acknowledged') GROUP BY device_id")}
        items = []
        for d in self.devices.list("status <> 'retired'"):
            m = latest.get(d["id"]) or {}
            items.append({
                "device_id": d["id"], "hostname": d["hostname"], "device_type": d["device_type"],
                "management_ip": d["management_ip"], "device_status": d["status"],
                "critical_level": d["critical_level"], "cpu_pct": m.get("cpu_pct"), "memory_pct": m.get("memory_pct"),
                "latency_ms": m.get("latency_ms"), "packet_loss_pct": m.get("packet_loss_pct"),
                "bandwidth_in_mbps": m.get("bandwidth_in_mbps"), "bandwidth_out_mbps": m.get("bandwidth_out_mbps"),
                "metric_status": m.get("status"), "collected_at": m.get("collected_at"),
                "active_alerts": open_counts.get(d["id"], 0),
            })
        counts = {}
        for it in items:
            counts[it["device_status"]] = counts.get(it["device_status"], 0) + 1
        return {"devices": items, "status_counts": counts, "alert_counts": self.alerts.count_by_severity("open"),
                "server_time": now_str()}

    def device_metrics(self, device_id, hours=24, max_points=240):
        device = self.devices.get(device_id)
        if not device:
            raise NotFoundError("Không tìm thấy thiết bị")
        try:
            hours = float(hours)
        except (TypeError, ValueError):
            raise ValidationError("hours phải là số")
        if not 0 < hours <= 24 * 30:
            raise ValidationError("hours phải trong khoảng 1 đến 720")
        since = now_str(now() - timedelta(hours=hours))
        points = self.metrics.history(device_id, since)
        if len(points) > max_points:
            step = -(-len(points) // max_points)
            reduced = []
            for i in range(0, len(points), step):
                chunk = points[i:i + step]
                avg = {"collected_at": chunk[-1]["collected_at"], "device_id": device_id,
                       "status": "down" if any(c["status"] == "down" for c in chunk) else chunk[-1]["status"]}
                for key in ("cpu_pct", "memory_pct", "latency_ms", "packet_loss_pct", "bandwidth_in_mbps",
                            "bandwidth_out_mbps"):
                    vals = [c[key] for c in chunk if c[key] is not None]
                    avg[key] = round(sum(vals) / len(vals), 2) if vals else None
                reduced.append(avg)
            points = reduced
        return {"device_id": device_id, "hostname": device["hostname"], "hours": hours, "points": points}

    def poll_now(self, actor=None):
        summary = self.collect_all()
        audit_log("MONITOR_POLL", "monitoring", None,
                  f"Thu thập thủ công: {summary['collected']} thiết bị, +{summary['alerts_opened']} cảnh báo, "
                  f"{summary['alerts_resolved']} tự đóng", self.db, actor)
        self.db.commit()
        return summary

    # ---- Luật cảnh báo ---------------------------------------------
    def list_rules(self):
        return self.rules.list(order="id")

    def _rule_values(self, data, partial=False):
        out = {}
        if not partial or "name" in data:
            out["name"] = clean_str(data, "name", "Tên luật", required=True, max_len=120)
        if not partial or "metric_type" in data:
            out["metric_type"] = clean_choice(data, "metric_type", "Chỉ số", METRIC_TYPES)
        if not partial or "operator" in data:
            out["operator"] = clean_choice(data, "operator", "Toán tử", OPERATORS)
        if not partial or "threshold_value" in data:
            out["threshold_value"] = clean_float(data, "threshold_value", "Ngưỡng", required=True)
        if not partial or "severity" in data:
            out["severity"] = clean_choice(data, "severity", "Mức độ", SEVERITIES)
        if "is_enabled" in data or not partial:
            out["is_enabled"] = 1 if data.get("is_enabled", 1) in (1, True, "1", "true", "True") else 0
        if not partial or "description" in data:
            out["description"] = clean_str(data, "description", "Mô tả", max_len=300)
        return out

    def create_rule(self, data, actor):
        values = self._rule_values(data)
        rid = self.rules.insert(**values)
        audit_log("ALERT_RULE_CREATE", "alert_rule", rid, f"Tạo luật '{values['name']}'", self.db, actor)
        self.db.commit()
        return self.rules.get(rid)

    def update_rule(self, rule_id, data, actor):
        rule = self.rules.get(rule_id)
        if not rule:
            raise NotFoundError("Không tìm thấy luật cảnh báo")
        values = self._rule_values(data, partial=True)
        self.rules.update(rule_id, **values)
        audit_log("ALERT_RULE_UPDATE", "alert_rule", rule_id, f"Cập nhật luật '{rule['name']}'", self.db, actor)
        self.db.commit()
        return self.rules.get(rule_id)

    def delete_rule(self, rule_id, actor):
        rule = self.rules.get(rule_id)
        if not rule:
            raise NotFoundError("Không tìm thấy luật cảnh báo")
        self.rules.delete(rule_id)
        audit_log("ALERT_RULE_DELETE", "alert_rule", rule_id, f"Xóa luật '{rule['name']}'", self.db, actor)
        self.db.commit()

    # ---- Cảnh báo ---------------------------------------------------
    def list_alerts(self, status=None, severity=None):
        if status and status not in ALERT_STATUSES:
            raise ValidationError("Trạng thái cảnh báo không hợp lệ")
        if severity and severity not in SEVERITIES:
            raise ValidationError("Mức độ cảnh báo không hợp lệ")
        return self.alerts.search(status, severity)

    def acknowledge(self, alert_id, actor):
        alert = self.alerts.get(alert_id)
        if not alert:
            raise NotFoundError("Không tìm thấy cảnh báo")
        if alert["status"] != "open":
            raise ConflictError("Chỉ có thể xác nhận cảnh báo đang ở trạng thái 'open'")
        self.alerts.update(alert_id, status="acknowledged", acknowledged_by=actor["id"])
        audit_log("ALERT_ACK", "alert", alert_id, f"Xác nhận cảnh báo: {alert['title']}", self.db, actor)
        self.db.commit()
        return self.alerts.get_full(alert_id)

    def resolve(self, alert_id, actor):
        alert = self.alerts.get(alert_id)
        if not alert:
            raise NotFoundError("Không tìm thấy cảnh báo")
        if alert["status"] == "resolved":
            raise ConflictError("Cảnh báo đã được xử lý")
        self.alerts.update(alert_id, status="resolved", resolved_at=now_str(),
                           acknowledged_by=alert["acknowledged_by"] or actor["id"])
        audit_log("ALERT_RESOLVE", "alert", alert_id, f"Đóng cảnh báo: {alert['title']}", self.db, actor)
        self.db.commit()
        return self.alerts.get_full(alert_id)
