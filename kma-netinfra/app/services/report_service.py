"""Dịch vụ tổng hợp Dashboard, báo cáo SLA và xuất CSV."""
import csv
import io
from datetime import datetime

from ..errors import ValidationError
from ..models.repositories import (
    AlertRepository,
    AuditLogRepository,
    DeviceRepository,
    IncidentRepository,
    IpAddressRepository,
    MetricRepository,
    SubnetRepository,
)
from ..utils import TS_FMT, ago_str


class ReportService:
    def __init__(self, db):
        self.db = db
        self.devices = DeviceRepository(db)
        self.metrics = MetricRepository(db)
        self.alerts = AlertRepository(db)
        self.incidents = IncidentRepository(db)
        self.subnets = SubnetRepository(db)
        self.ips = IpAddressRepository(db)
        self.audit = AuditLogRepository(db)

    def dashboard(self):
        by_status = self.devices.count_by("status")
        by_type = self.devices.count_by("device_type")
        total_devices = sum(by_status.values())
        active_devices = by_status.get("active", 0)
        down_devices = by_status.get("down", 0)
        maint_devices = by_status.get("maintenance", 0)

        alerts_by_sev = self.alerts.count_by_severity(status="open")
        open_alerts_total = sum(alerts_by_sev.values())
        open_incidents = self.incidents.count_open()
        incidents_by_status = self.incidents.count_by_status()

        dev_map = {d["id"]: d for d in self.devices.search()}
        latest = self.metrics.latest_per_device()
        for m in latest:
            d = dev_map.get(m["device_id"])
            m["hostname"] = d["hostname"] if d else f"DEV-{m['device_id']}"
            m["device_type"] = d["device_type"] if d else ""
        latencies = [m["latency_ms"] for m in latest if m["latency_ms"] is not None]
        avg_latency = round(sum(latencies) / len(latencies), 2) if latencies else 0.0
        top_cpu = sorted(
            [m for m in latest if m["cpu_pct"] is not None],
            key=lambda x: x["cpu_pct"],
            reverse=True,
        )[:5]

        # IP utilization tổng thể
        ip_counts = self.ips.counts_by_subnet()
        total_allocated = sum(v.get("allocated", 0) for v in ip_counts.values())
        total_reserved = sum(v.get("reserved", 0) for v in ip_counts.values())
        total_tracked = sum(sum(v.values()) for v in ip_counts.values())
        ip_util_pct = round(((total_allocated + total_reserved) / total_tracked) * 100, 1) if total_tracked else 0.0

        # Uptime 30 ngày
        avail = self.metrics.availability(ago_str(days=30))
        if avail:
            tot_samples = sum(r["total"] for r in avail)
            down_samples = sum(r["down_samples"] for r in avail)
            uptime_pct = round(((tot_samples - down_samples) / tot_samples) * 100, 2) if tot_samples else 100.0
        else:
            uptime_pct = 100.0

        return {
            "devices": {
                "total": total_devices,
                "active": active_devices,
                "down": down_devices,
                "maintenance": maint_devices,
                "retired": by_status.get("retired", 0),
                "by_status": by_status,
                "by_type": by_type,
            },
            "alerts": {
                "open_total": open_alerts_total,
                "by_severity": alerts_by_sev,
                "recent": self.alerts.recent(8),
            },
            "incidents": {
                "open_total": open_incidents,
                "by_status": incidents_by_status,
            },
            "ipam": {
                "allocated": total_allocated,
                "reserved": total_reserved,
                "total_tracked": total_tracked,
                "utilization_pct": ip_util_pct,
            },
            "monitoring": {
                "avg_latency_ms": avg_latency,
                "uptime_pct": uptime_pct,
                "top_cpu": top_cpu,
            },
        }

    def sla_report(self, days=30):
        days = max(1, min(int(days or 30), 365))
        avail_map = {r["device_id"]: r for r in self.metrics.availability(ago_str(days=days))}
        latest_map = {m["device_id"]: m for m in self.metrics.latest_per_device()}
        result = []
        for d in self.devices.search():
            if d["status"] == "retired":
                continue
            r = avail_map.get(d["id"])
            tot = r["total"] if r else 0
            down = r["down_samples"] if r else 0
            ok = tot - down
            pct = round((ok / tot) * 100, 2) if tot else 100.0
            target = 99.5 if d["critical_level"] in ("CRITICAL", "HIGH") else 98.0
            lm = latest_map.get(d["id"]) or {}
            result.append({
                "device_id": d["id"],
                "hostname": d["hostname"],
                "device_type": d["device_type"],
                "critical_level": d["critical_level"],
                "total_samples": tot,
                "ok_samples": ok,
                "availability_pct": pct,
                "sla_target_pct": target,
                "sla_met": pct >= target,
                "latest_cpu": round(lm.get("cpu_pct") or 0, 1),
                "latest_latency": round(lm.get("latency_ms") or 0, 2),
            })
        return {"days": days, "devices": result}

    def summary_report(self):
        dash = self.dashboard()
        sla = self.sla_report(30)
        resolved = self.incidents.list_resolved_durations()
        mttr_hours = 0.0
        if resolved:
            durs = []
            for r in resolved:
                try:
                    t1 = datetime.strptime(r["created_at"], TS_FMT)
                    t2 = datetime.strptime(r["resolved_at"], TS_FMT)
                    durs.append(max(0.0, (t2 - t1).total_seconds() / 3600.0))
                except Exception:
                    pass
            if durs:
                mttr_hours = round(sum(durs) / len(durs), 2)
        sla_met_count = sum(1 for d in sla["devices"] if d["sla_met"])
        return {
            "dashboard": dash,
            "mttr_hours": mttr_hours,
            "sla_met_count": sla_met_count,
            "sla_total_devices": len(sla["devices"]),
            "sla_devices": sla["devices"],
        }

    def export_csv(self, kind):
        buf = io.StringIO()
        buf.write("\ufeff")  # UTF-8 BOM để mở tiếng Việt đẹp trên Excel
        writer = csv.writer(buf)
        if kind == "devices":
            writer.writerow(["ID", "Hostname", "Mã tài sản", "Loại", "Hãng", "Model", "IP quản lý",
                             "Vị trí", "Rack", "Trạng thái", "Mức quan trọng"])
            for d in self.devices.search():
                writer.writerow([d["id"], d["hostname"], d["asset_tag"], d["device_type"], d["vendor"],
                                 d["model"], d["management_ip"], d.get("location_name") or "",
                                 d.get("rack_code") or "", d["status"], d["critical_level"]])
        elif kind == "ips":
            writer.writerow(["Địa chỉ IP", "Subnet", "Trạng thái", "Hostname", "MAC",
                             "Đơn vị sử dụng", "Thiết bị", "Cập nhật lúc"])
            for ip in self.ips.list_export():
                writer.writerow([ip["ip_address"], ip.get("cidr") or "", ip["status"],
                                 ip.get("hostname") or "", ip.get("mac_address") or "",
                                 ip.get("assigned_to") or "", ip.get("device") or "", ip.get("updated_at") or ""])
        elif kind == "alerts":
            writer.writerow(["ID", "Thiết bị", "Mức độ", "Tiêu đề", "Giá trị đo", "Trạng thái",
                             "Thời điểm phát sinh", "Thời điểm đóng"])
            for a in self.alerts.search():
                writer.writerow([a["id"], a.get("device_hostname") or "", a["severity"], a["title"],
                                 a.get("metric_value"), a["status"], a["created_at"], a.get("resolved_at") or ""])
        elif kind == "incidents":
            writer.writerow(["Mã phiếu", "Tiêu đề", "Thiết bị", "Ưu tiên", "Trạng thái",
                             "Người báo cáo", "Người xử lý", "Ngày tạo", "Ngày hoàn tất", "Ghi chú xử lý"])
            for t in self.incidents.search():
                writer.writerow([t["ticket_code"], t["title"], t.get("device_hostname") or "", t["priority"],
                                 t["status"], t.get("reporter_name") or "", t.get("assignee_name") or "",
                                 t["created_at"], t.get("resolved_at") or "", t.get("resolution_notes") or ""])
        elif kind == "audit":
            writer.writerow(["ID", "Thời điểm", "Tài khoản", "Hành động", "Đối tượng", "Mã đối tượng", "IP", "Chi tiết"])
            for l in self.audit.search(limit=1000):
                writer.writerow([l["id"], l["created_at"], l["username"], l["action"],
                                 l.get("entity_type") or "", l.get("entity_id") or "",
                                 l.get("ip_address") or "", l.get("details") or ""])
        else:
            raise ValidationError("Loại dữ liệu xuất không hợp lệ (chọn: devices, ips, alerts, incidents, audit)")
        return buf.getvalue()
