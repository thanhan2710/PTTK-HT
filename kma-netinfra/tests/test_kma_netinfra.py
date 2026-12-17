"""Bộ kiểm thử tự động (Unit & Integration Tests) cho hệ thống KMA-NetInfra."""
import os
import shutil
import sqlite3
import tempfile
import unittest

from app import create_app
from app.config import TestConfig
from database.seed_kma import seed


class KmaNetInfraTestCase(unittest.TestCase):
    """Kiểm thử toàn diện 7 phân hệ nghiệp vụ và bảo mật RBAC của KMA-NetInfra."""

    @classmethod
    def setUpClass(cls):
        cls._tpl_dir = tempfile.TemporaryDirectory()
        cls._tpl_db = os.path.join(cls._tpl_dir.name, "template_kma.db")
        seed(cls._tpl_db)

    @classmethod
    def tearDownClass(cls):
        cls._tpl_dir.cleanup()

    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmpdir.name, "test_kma.db")
        shutil.copyfile(self._tpl_db, self.db_path)

        class _Cfg(TestConfig):
            DB_PATH = self.db_path

        self.app = create_app(_Cfg)
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmpdir.cleanup()

    def login(self, username, password):
        return self.client.post("/api/auth/login", json={"username": username, "password": password})

    def logout(self):
        return self.client.post("/api/auth/logout")

    # 1. Health & Authentication
    def test_01_health_endpoint_public(self):
        """Kiểm tra endpoint /api/health hoạt động không cần đăng nhập."""
        r = self.client.get("/api/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["status"], "ok")

    def test_02_login_success_and_me(self):
        """Đăng nhập đúng tài khoản admin và truy vấn /api/auth/me."""
        r = self.login("admin", "Admin@123")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["user"]["role"], "ADMIN")
        r2 = self.client.get("/api/auth/me")
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.get_json()["user"]["username"], "admin")

    def test_03_password_stored_as_pbkdf2_hash(self):
        """Xác minh mật khẩu trong CSDL được băm PBKDF2-SHA256, không lưu dạng rõ."""
        conn = sqlite3.connect(self.db_path)
        pw_hash = conn.execute("SELECT password_hash FROM users WHERE username='admin'").fetchone()[0]
        conn.close()
        self.assertTrue(pw_hash.startswith("pbkdf2:sha256:"))
        self.assertNotIn("Admin@123", pw_hash)

    def test_04_login_failure_and_lockout(self):
        """Đăng nhập sai 5 lần liên tiếp bị khóa tạm thời (HTTP 429)."""
        for _ in range(5):
            r = self.login("staff", "WrongPass!")
            self.assertEqual(r.status_code, 401)
        r_lock = self.login("staff", "Staff@123")
        self.assertEqual(r_lock.status_code, 429)

    def test_05_unauthenticated_access_rejected(self):
        """Truy cập API bảo vệ khi chưa đăng nhập phải trả về HTTP 401."""
        r = self.client.get("/api/devices")
        self.assertEqual(r.status_code, 401)

    # 2. RBAC
    def test_06_rbac_user_cannot_list_devices(self):
        """Vai trò USER (Cán bộ/GV) không được xem danh sách thiết bị (HTTP 403)."""
        self.login("staff", "Staff@123")
        r = self.client.get("/api/devices")
        self.assertEqual(r.status_code, 403)

    def test_07_rbac_leader_readonly(self):
        """Vai trò LEADER chỉ được đọc, không được tạo thiết bị mới (HTTP 403)."""
        self.login("leader", "Leader@123")
        self.assertEqual(self.client.get("/api/devices").status_code, 200)
        r = self.client.post("/api/devices", json={"hostname": "TEST-SW", "asset_tag": "T-1", "device_type": "ACCESS_SWITCH", "management_ip": "10.10.10.200"})
        self.assertEqual(r.status_code, 403)

    def test_08_rbac_operator_cannot_delete_or_manage_users(self):
        """Vai trò OPERATOR không được ngừng thiết bị hay quản lý tài khoản (HTTP 403)."""
        self.login("noc", "Noc@123")
        self.assertEqual(self.client.delete("/api/devices/1").status_code, 403)
        self.assertEqual(self.client.get("/api/users").status_code, 403)

    def test_09_rbac_admin_user_crud_and_toggle(self):
        """ADMIN tạo tài khoản mới và khóa/mở khóa thành công."""
        self.login("admin", "Admin@123")
        r = self.client.post("/api/users", json={
            "username": "newtech", "password": "Password@1", "full_name": "Kỹ thuật viên mới",
            "role": "OPERATOR", "email": "newtech@actvn.edu.vn", "department": "NOC",
        })
        self.assertEqual(r.status_code, 201)
        uid = r.get_json()["id"]
        r2 = self.client.post(f"/api/users/{uid}/toggle")
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.get_json()["is_active"], 0)

    # 3. Asset & Topology
    def test_10_device_crud_and_retire(self):
        """Kỹ sư mạng thêm, cập nhật và chuyển trạng thái ngừng sử dụng (soft retire) thiết bị."""
        self.login("neteng", "NetEng@123")
        r = self.client.post("/api/devices", json={
            "hostname": "KMA-ACC-TEST-01", "asset_tag": "KMA-AST-901", "device_type": "ACCESS_SWITCH",
            "vendor": "Cisco", "model": "2960X", "management_ip": "10.10.10.201", "critical_level": "MEDIUM",
        })
        self.assertEqual(r.status_code, 201)
        did = r.get_json()["id"]
        r_upd = self.client.put(f"/api/devices/{did}", json={"notes": "Cập nhật vị trí"})
        self.assertEqual(r_upd.status_code, 200)
        r_del = self.client.delete(f"/api/devices/{did}")
        self.assertEqual(r_del.status_code, 200)
        self.assertEqual(r_del.get_json()["status"], "retired")

    def test_11_device_duplicate_hostname_or_ip_conflict(self):
        """Không cho phép thêm thiết bị trùng hostname hoặc management_ip (HTTP 409)."""
        self.login("neteng", "NetEng@123")
        r = self.client.post("/api/devices", json={
            "hostname": "KMA-CORE-SW-01", "asset_tag": "KMA-AST-902", "device_type": "CORE_SWITCH",
            "management_ip": "10.10.10.202",
        })
        self.assertEqual(r.status_code, 409)

    def test_12_topology_returns_nodes_and_links(self):
        """API /api/topology trả về đầy đủ danh sách nút thiết bị và liên kết mạng."""
        self.login("noc", "Noc@123")
        r = self.client.get("/api/topology")
        self.assertEqual(r.status_code, 200)
        data = r.get_json()
        self.assertGreaterEqual(len(data["nodes"]), 20)
        self.assertGreaterEqual(len(data["links"]), 20)

    # 4. IPAM & VLAN
    def test_13_ipam_allocate_next_free_and_release(self):
        """Cấp phát IP trống kế tiếp trong subnet và thu hồi về trạng thái free."""
        self.login("neteng", "NetEng@123")
        subs = self.client.get("/api/subnets").get_json()["items"]
        sid = subs[0]["id"]
        r = self.client.post("/api/ipam/allocate", json={
            "subnet_id": sid, "hostname": "KMA-TEST-HOST", "mac_address": "AA:BB:CC:DD:EE:01", "assigned_to": "Lab",
        })
        self.assertEqual(r.status_code, 201)
        ip_id = r.get_json()["id"]
        r_rel = self.client.post(f"/api/ipam/release/{ip_id}")
        self.assertEqual(r_rel.status_code, 200)
        self.assertEqual(r_rel.get_json()["status"], "free")

    def test_14_ipam_reject_outside_subnet_and_gateway(self):
        """Từ chối cấp phát IP nằm ngoài subnet hoặc trùng địa chỉ gateway (HTTP 400)."""
        self.login("neteng", "NetEng@123")
        subs = self.client.get("/api/subnets").get_json()["items"]
        sid = subs[0]["id"]  # 10.10.10.0/24, gateway 10.10.10.1
        r_out = self.client.post("/api/ipam/allocate", json={"subnet_id": sid, "ip_address": "192.168.1.50", "hostname": "BAD"})
        self.assertEqual(r_out.status_code, 400)
        r_gw = self.client.post("/api/ipam/allocate", json={"subnet_id": sid, "ip_address": "10.10.10.1", "hostname": "GW"})
        self.assertEqual(r_gw.status_code, 400)

    def test_15_ipam_reject_duplicate_ip_and_subnet_overlap(self):
        """Từ chối cấp phát IP đã sử dụng và từ chối tạo subnet chồng lấn CIDR (HTTP 409)."""
        self.login("neteng", "NetEng@123")
        subs = self.client.get("/api/subnets").get_json()["items"]
        sid = subs[0]["id"]
        r_dup = self.client.post("/api/ipam/allocate", json={"subnet_id": sid, "ip_address": "10.10.10.10", "hostname": "DUP"})
        self.assertEqual(r_dup.status_code, 409)
        vlans = self.client.get("/api/vlans").get_json()["items"]
        r_ov = self.client.post("/api/subnets", json={"cidr": "10.10.10.0/25", "gateway": "10.10.10.1", "vlan_id": vlans[0]["id"]})
        self.assertEqual(r_ov.status_code, 409)

    def test_16_ipam_utilization_calculation(self):
        """Kiểm tra tính toán tỷ lệ sử dụng IP của từng subnet nằm trong [0, 100]."""
        self.login("leader", "Leader@123")
        r = self.client.get("/api/ipam/utilization")
        self.assertEqual(r.status_code, 200)
        for s in r.get_json()["items"]:
            self.assertGreaterEqual(s["utilization_pct"], 0)
            self.assertLessEqual(s["utilization_pct"], 100)

    # 5. Monitoring & Alerts
    def test_17_monitoring_poll_now_collects_metrics(self):
        """Thu thập telemetry tức thì ghi thêm mẫu mới vào monitoring_metrics."""
        self.login("noc", "Noc@123")
        r = self.client.post("/api/monitoring/poll")
        self.assertEqual(r.status_code, 200)
        self.assertGreater(r.get_json()["collected"], 10)

    def test_18_alert_ack_resolve_and_create_ticket(self):
        """Xác nhận cảnh báo, tạo phiếu sự cố từ cảnh báo và đóng cảnh báo."""
        self.login("noc", "Noc@123")
        open_alerts = self.client.get("/api/alerts?status=open").get_json()["items"]
        target = next(a for a in open_alerts if not a.get("ticket_code"))
        r_ack = self.client.post(f"/api/alerts/{target['id']}/ack")
        self.assertEqual(r_ack.status_code, 200)
        self.assertEqual(r_ack.get_json()["status"], "acknowledged")
        r_tkt = self.client.post(f"/api/alerts/{target['id']}/create-ticket")
        self.assertEqual(r_tkt.status_code, 201)
        self.assertTrue(r_tkt.get_json()["ticket_code"].startswith("INC-"))
        r_res = self.client.post(f"/api/alerts/{target['id']}/resolve")
        self.assertEqual(r_res.status_code, 200)
        self.assertEqual(r_res.get_json()["status"], "resolved")

    # 6. Incident State Machine
    def test_19_incident_workflow_legal_and_illegal_transitions(self):
        """Kiểm tra máy trạng thái phiếu sự cố: open -> assigned -> in_progress -> resolved -> closed và chặn chuyển sai."""
        self.login("neteng", "NetEng@123")
        r = self.client.post("/api/incidents", json={"title": "Lỗi cổng quang TA1", "priority": "HIGH", "device_id": 1})
        self.assertEqual(r.status_code, 201)
        tid = r.get_json()["id"]
        # Chuyển thẳng open -> closed phải bị từ chối (409)
        self.assertEqual(self.client.post(f"/api/incidents/{tid}/status", json={"status": "closed"}).status_code, 409)
        # Assign -> in_progress -> resolved (bắt buộc có resolution_notes) -> closed
        assignable = self.client.get("/api/users/assignable").get_json()["items"]
        self.assertEqual(self.client.post(f"/api/incidents/{tid}/assign", json={"assignee_id": assignable[0]["id"]}).status_code, 200)
        self.assertEqual(self.client.post(f"/api/incidents/{tid}/status", json={"status": "in_progress"}).status_code, 200)
        self.assertEqual(self.client.post(f"/api/incidents/{tid}/status", json={"status": "resolved"}).status_code, 400)
        self.assertEqual(self.client.post(f"/api/incidents/{tid}/status", json={"status": "resolved", "resolution_notes": "Đã thay dây nhảy quang"}).status_code, 200)
        self.assertEqual(self.client.post(f"/api/incidents/{tid}/status", json={"status": "closed"}).status_code, 200)

    def test_20_user_can_create_and_see_only_own_incidents(self):
        """Cán bộ/Giảng viên gửi báo cáo sự cố và chỉ nhìn thấy phiếu do mình tạo."""
        self.login("staff", "Staff@123")
        r = self.client.post("/api/incidents", json={"title": "Phòng 401 mất Wi-Fi", "priority": "MEDIUM"})
        self.assertEqual(r.status_code, 201)
        items = self.client.get("/api/incidents").get_json()["items"]
        self.assertTrue(all(t["reporter_name"] == "Hoàng Giảng Viên" for t in items))

    # 7. Maintenance
    def test_21_maintenance_overlap_and_device_status_transition(self):
        """Lập lịch bảo trì chống trùng giờ (409) và tự động đổi trạng thái thiết bị khi bắt đầu/hoàn tất."""
        self.login("neteng", "NetEng@123")
        r = self.client.post("/api/maintenance", json={
            "title": "Bảo trì định kỳ Router VNPT", "device_id": 1,
            "scheduled_start": "2026-12-20 01:00", "scheduled_end": "2026-12-20 03:00",
        })
        self.assertEqual(r.status_code, 201)
        mid = r.get_json()["id"]
        # Lịch chồng lấn cùng thiết bị -> 409
        r_ov = self.client.post("/api/maintenance", json={
            "title": "Lịch trùng", "device_id": 1,
            "scheduled_start": "2026-12-20 02:00", "scheduled_end": "2026-12-20 04:00",
        })
        self.assertEqual(r_ov.status_code, 409)
        # Bắt đầu bảo trì -> thiết bị chuyển maintenance; hoàn tất -> active
        self.assertEqual(self.client.post(f"/api/maintenance/{mid}/status", json={"status": "in_progress"}).status_code, 200)
        self.assertEqual(self.client.get("/api/devices/1").get_json()["status"], "maintenance")
        self.assertEqual(self.client.post(f"/api/maintenance/{mid}/status", json={"status": "completed"}).status_code, 200)
        self.assertEqual(self.client.get("/api/devices/1").get_json()["status"], "active")

    # 8. Config Backup, Diff, Restore & SHA-256 Tamper Detection
    def test_22_backup_create_diff_restore_and_integrity(self):
        """Sao lưu cấu hình, so sánh diff 2 phiên bản, khôi phục và phát hiện sửa đổi trái phép bằng SHA-256."""
        self.login("neteng", "NetEng@123")
        b1 = self.client.post("/api/devices/1/backups", json={"notes": "Bản A", "config_content": "hostname R1\nline 1\n"}).get_json()
        b2 = self.client.post("/api/devices/1/backups", json={"notes": "Bản B", "config_content": "hostname R1\nline 1\nline 2\n"}).get_json()
        self.assertTrue(b1["integrity_ok"])
        diff = self.client.get(f"/api/backups/diff?a={b1['id']}&b={b2['id']}").get_json()
        self.assertEqual(diff["stats"]["added"], 1)
        rest = self.client.post(f"/api/backups/{b1['id']}/restore")
        self.assertEqual(rest.status_code, 201)
        self.assertIn("restore", rest.get_json()["version_tag"])
        # Giả lập sửa lén dữ liệu trong CSDL -> integrity_ok phải là False và chặn khôi phục
        conn = sqlite3.connect(self.db_path)
        conn.execute("UPDATE config_backups SET config_content = 'TAMPERED' WHERE id = ?", (b1["id"],))
        conn.commit()
        conn.close()
        chk = self.client.get(f"/api/backups/{b1['id']}").get_json()
        self.assertFalse(chk["integrity_ok"])
        self.assertEqual(self.client.post(f"/api/backups/{b1['id']}/restore").status_code, 400)

    # 9. Reports, SLA, CSV Export & Audit Logs
    def test_23_dashboard_sla_and_csv_export(self):
        """Dashboard KPIs, báo cáo SLA [0..100%] và xuất CSV có BOM UTF-8 hoạt động chính xác."""
        self.login("admin", "Admin@123")
        dash = self.client.get("/api/dashboard").get_json()
        self.assertEqual(dash["devices"]["total"], 20)
        sla = self.client.get("/api/reports/sla?days=30").get_json()
        self.assertGreater(len(sla["devices"]), 0)
        for d in sla["devices"]:
            self.assertGreaterEqual(d["availability_pct"], 0)
            self.assertLessEqual(d["availability_pct"], 100)
        for kind in ("devices", "ips", "alerts", "incidents", "audit"):
            r = self.client.get(f"/api/reports/export/{kind}.csv")
            self.assertEqual(r.status_code, 200)
            self.assertIn("text/csv", r.content_type)
            self.assertTrue(r.data.startswith(b"\xef\xbb\xbf"))

    def test_24_audit_log_records_mutations(self):
        """Mọi thao tác thay đổi dữ liệu đều được ghi nhận đầy đủ vào bảng audit_logs."""
        self.login("admin", "Admin@123")
        self.client.post("/api/vlans", json={"vlan_number": 120, "name": "VLAN120-TEST", "department": "Lab"})
        logs = self.client.get("/api/audit-logs?action=VLAN_CREATE").get_json()["items"]
        self.assertTrue(any("120" in (l["details"] or "") for l in logs))


if __name__ == "__main__":
    unittest.main()
