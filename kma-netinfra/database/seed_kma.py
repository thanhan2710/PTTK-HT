"""Khởi tạo và nạp dữ liệu mẫu thực tế cho hạ tầng mạng Học viện Kỹ thuật Mật mã (KMA)."""
import hashlib
import os
import random
import sys
from datetime import datetime, timedelta

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.config import Config
from app.database import connect, init_db
from app.security.auth import hash_password

TS_FMT = "%Y-%m-%d %H:%M:%S"


def _sha256(txt):
    return hashlib.sha256(txt.encode("utf-8")).hexdigest()


def seed(db_path=None):
    db_path = db_path or Config.DB_PATH
    init_db(db_path)
    conn = connect(db_path)
    try:
        # Idempotent: nếu đã có dữ liệu người dùng thì bỏ qua
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] > 0:
            return db_path

        rng = random.Random(2026)
        now = datetime.now().replace(microsecond=0)

        def ts(hours_ago=0, minutes_ago=0):
            return (now - timedelta(hours=hours_ago, minutes=minutes_ago)).strftime(TS_FMT)

        # 1. Users (5 vai trò RBAC)
        users_data = [
            ("admin", "Admin@123", "Nguyễn Quản Trị", "admin@actvn.edu.vn", "ADMIN", "Trung tâm CNTT"),
            ("neteng", "NetEng@123", "Trần Kỹ Sư Mạng", "neteng@actvn.edu.vn", "ENGINEER", "Tổ Hạ tầng mạng"),
            ("noc", "Noc@123", "Lê Vận Hành NOC", "noc@actvn.edu.vn", "OPERATOR", "Phòng Giám sát NOC"),
            ("leader", "Leader@123", "Phạm Trung Tâm CNTT", "leader@actvn.edu.vn", "LEADER", "Ban Giám đốc TT CNTT"),
            ("staff", "Staff@123", "Hoàng Giảng Viên", "staff@actvn.edu.vn", "USER", "Khoa An toàn thông tin"),
        ]
        user_ids = {}
        for u, pw, fn, em, role, dept in users_data:
            cur = conn.execute(
                """INSERT INTO users (username, password_hash, full_name, email, role, department, is_active, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, 1, ?)""",
                (u, hash_password(pw), fn, em, role, dept, ts(hours_ago=720)),
            )
            user_ids[u] = cur.lastrowid

        # 2. Locations (5 khu vực của Học viện Kỹ thuật Mật mã)
        locs = [
            ("DC-KMA", "Trung tâm Dữ liệu CNTT", "Tòa nhà TA1", "Tầng 3", "Phòng máy chủ trung tâm, lõi mạng và tường lửa biên"),
            ("TA1-ADM", "Tòa nhà TA1 - Hành chính", "Tòa nhà TA1", "Tầng 1-2", "Khối phòng ban chức năng và Ban Giám đốc"),
            ("TA2-LEC", "Tòa nhà TA2 - Giảng đường", "Tòa nhà TA2", "Tầng 1-5", "Hệ thống giảng đường, phòng học và Wi-Fi sinh viên"),
            ("TB-LAB", "Tòa nhà TB - Phòng Lab ATTT/CNTT", "Tòa nhà TB", "Tầng 2-4", "Các phòng thực hành An toàn thông tin và Mạng máy tính"),
            ("KTX-KMA", "Khu Ký túc xá & Thư viện", "Khu KTX", "Tầng 1-4", "Mạng nội bộ Ký túc xá sinh viên và Thư viện Học viện"),
        ]
        loc_ids = {}
        for code, name, bld, fl, desc in locs:
            cur = conn.execute(
                "INSERT INTO locations (code, name, building, floor, description) VALUES (?, ?, ?, ?, ?)",
                (code, name, bld, fl, desc),
            )
            loc_ids[code] = cur.lastrowid

        # 3. Racks (6 tủ rack)
        racks = [
            ("RACK-DC-01", "Tủ Core & Biên DC-01", "DC-KMA", 42, 8000, "active"),
            ("RACK-DC-02", "Tủ Máy chủ DC-02", "DC-KMA", 42, 10000, "active"),
            ("RACK-TA1-01", "Tủ phân phối Tòa TA1", "TA1-ADM", 24, 3000, "active"),
            ("RACK-TA2-01", "Tủ phân phối Tòa TA2", "TA2-LEC", 24, 3500, "active"),
            ("RACK-TB-01", "Tủ mạng Phòng Lab TB", "TB-LAB", 24, 4000, "active"),
            ("RACK-KTX-01", "Tủ mạng Ký túc xá", "KTX-KMA", 18, 2500, "active"),
        ]
        rack_ids = {}
        for code, name, lcode, u_h, pwr, st in racks:
            cur = conn.execute(
                "INSERT INTO racks (code, name, location_id, u_height, power_capacity_w, status) VALUES (?, ?, ?, ?, ?, ?)",
                (code, name, loc_ids[lcode], u_h, pwr, st),
            )
            rack_ids[code] = cur.lastrowid

        # 4. VLANs (8 VLAN chuẩn phân đoạn mạng KMA)
        vlans = [
            (10, "VLAN10-MGMT", "Trung tâm CNTT", "Mạng quản trị thiết bị hạ tầng (OOB/Management)"),
            (20, "VLAN20-STAFF", "Khối Hành chính & Khoa", "Mạng nội bộ cán bộ, giảng viên"),
            (30, "VLAN30-STUDENT", "Đào tạo", "Mạng sinh viên tại giảng đường và thư viện"),
            (40, "VLAN40-LAB-ATTT", "Khoa ATTT", "Phân đoạn phòng thực hành An toàn thông tin"),
            (50, "VLAN50-SERVER-DMZ", "Trung tâm CNTT", "Hệ thống máy chủ Portal, LMS, DNS, RADIUS"),
            (60, "VLAN60-WIFI-GUEST", "Khách", "Mạng Wi-Fi khách mời, hội thảo (cô lập)"),
            (70, "VLAN70-IOT-CAM", "An ninh khuôn viên", "Hệ thống Camera giám sát và thiết bị IoT"),
            (99, "VLAN99-NATIVE", "Trung tâm CNTT", "VLAN Native/Blackhole chống VLAN hopping"),
        ]
        vlan_ids = {}
        for vnum, name, dept, desc in vlans:
            cur = conn.execute(
                "INSERT INTO vlans (vlan_number, name, department, description) VALUES (?, ?, ?, ?)",
                (vnum, name, dept, desc),
            )
            vlan_ids[vnum] = cur.lastrowid

        # 5. Subnets (8 dải mạng tương ứng)
        subnets = [
            ("10.10.10.0/24", "10.10.10.1", 10, "DC-KMA", "Dải IP quản trị thiết bị mạng KMA"),
            ("10.10.20.0/24", "10.10.20.1", 20, "TA1-ADM", "Dải IP máy trạm cán bộ, giảng viên"),
            ("10.10.30.0/24", "10.10.30.1", 30, "TA2-LEC", "Dải IP sinh viên tại giảng đường TA2"),
            ("10.10.40.0/24", "10.10.40.1", 40, "TB-LAB", "Dải IP phòng thực hành Lab ATTT"),
            ("10.10.50.0/24", "10.10.50.1", 50, "DC-KMA", "Dải IP cụm máy chủ ứng dụng & dịch vụ cốt lõi"),
            ("10.10.60.0/24", "10.10.60.1", 60, "TA2-LEC", "Dải IP Wi-Fi khách hội thảo"),
            ("10.10.70.0/24", "10.10.70.1", 70, "KTX-KMA", "Dải IP Camera an ninh & kiểm soát ra vào"),
            ("10.10.99.0/24", "10.10.99.1", 99, "DC-KMA", "Dải IP dự phòng / Native"),
        ]
        subnet_ids = {}
        for cidr, gw, vnum, lcode, desc in subnets:
            cur = conn.execute(
                "INSERT INTO subnets (cidr, gateway, vlan_id, location_id, description) VALUES (?, ?, ?, ?, ?)",
                (cidr, gw, vlan_ids[vnum], loc_ids[lcode], desc),
            )
            subnet_ids[cidr] = cur.lastrowid

        # 6. Network Devices (20 thiết bị phân tầng chuẩn kiến trúc Campus)
        devices_spec = [
            # (hostname, asset_tag, type, vendor, model, serial, ip, mac, os, rack, u, status, crit, notes)
            ("KMA-RTR-VNPT-01", "KMA-AST-001", "ROUTER", "Cisco", "ISR 4331", "FDO2411A001", "10.10.10.2", "00:1A:2B:10:01:01", "IOS-XE 17.6.4", "RACK-DC-01", 40, "active", "CRITICAL", "Router biên kết nối đường truyền cáp quang VNPT 1Gbps"),
            ("KMA-RTR-VTL-02", "KMA-AST-002", "ROUTER", "Cisco", "ISR 4331", "FDO2411A002", "10.10.10.3", "00:1A:2B:10:01:02", "IOS-XE 17.6.4", "RACK-DC-01", 39, "active", "CRITICAL", "Router biên dự phòng kết nối Viettel 1Gbps"),
            ("KMA-FW-EDGE-01", "KMA-AST-003", "FIREWALL", "Fortinet", "FortiGate 200F", "FG200FTK22001", "10.10.10.4", "00:1A:2B:10:02:01", "FortiOS 7.4.3", "RACK-DC-01", 37, "active", "CRITICAL", "Tường lửa biên chính (HA Active)"),
            ("KMA-FW-EDGE-02", "KMA-AST-004", "FIREWALL", "Fortinet", "FortiGate 200F", "FG200FTK22002", "10.10.10.5", "00:1A:2B:10:02:02", "FortiOS 7.4.3", "RACK-DC-01", 36, "active", "CRITICAL", "Tường lửa biên dự phòng (HA Passive)"),
            ("KMA-CORE-SW-01", "KMA-AST-005", "CORE_SWITCH", "Cisco", "Catalyst 9500-48Y4C", "FCW2420L001", "10.10.10.10", "00:1A:2B:10:03:01", "IOS-XE 17.9.3", "RACK-DC-01", 32, "active", "CRITICAL", "Core Switch trung tâm chính (StackWise Virtual)"),
            ("KMA-CORE-SW-02", "KMA-AST-006", "CORE_SWITCH", "Cisco", "Catalyst 9500-48Y4C", "FCW2420L002", "10.10.10.11", "00:1A:2B:10:03:02", "IOS-XE 17.9.3", "RACK-DC-01", 30, "active", "CRITICAL", "Core Switch trung tâm dự phòng"),
            ("KMA-DIST-TA1", "KMA-AST-007", "DISTRIBUTION_SWITCH", "Cisco", "Catalyst 9300-24S", "FCW2421D001", "10.10.10.21", "00:1A:2B:10:04:01", "IOS-XE 17.6.5", "RACK-TA1-01", 20, "active", "HIGH", "Switch phân phối Tòa TA1 - Hành chính"),
            ("KMA-DIST-TA2", "KMA-AST-008", "DISTRIBUTION_SWITCH", "Cisco", "Catalyst 9300-24S", "FCW2421D002", "10.10.10.22", "00:1A:2B:10:04:02", "IOS-XE 17.6.5", "RACK-TA2-01", 20, "active", "HIGH", "Switch phân phối Tòa TA2 - Giảng đường"),
            ("KMA-DIST-LAB", "KMA-AST-009", "DISTRIBUTION_SWITCH", "Cisco", "Catalyst 9300-24S", "FCW2421D003", "10.10.10.23", "00:1A:2B:10:04:03", "IOS-XE 17.6.5", "RACK-TB-01", 20, "active", "HIGH", "Switch phân phối Khu phòng Lab ATTT"),
            ("KMA-DIST-KTX", "KMA-AST-010", "DISTRIBUTION_SWITCH", "Aruba", "CX 6300M 24G", "SG2310A001", "10.10.10.24", "00:1A:2B:10:04:04", "AOS-CX 10.12", "RACK-KTX-01", 15, "active", "MEDIUM", "Switch phân phối Ký túc xá & Thư viện"),
            ("KMA-ACC-TA1-F1", "KMA-AST-011", "ACCESS_SWITCH", "Cisco", "Catalyst 2960X-48FPS", "FOC2312X001", "10.10.10.31", "00:1A:2B:10:05:01", "IOS 15.2(7)E", "RACK-TA1-01", 16, "active", "MEDIUM", "Switch truy cập tầng 1 Tòa TA1"),
            ("KMA-ACC-TA2-F2", "KMA-AST-012", "ACCESS_SWITCH", "Cisco", "Catalyst 2960X-48FPS", "FOC2312X002", "10.10.10.32", "00:1A:2B:10:05:02", "IOS 15.2(7)E", "RACK-TA2-01", 16, "active", "MEDIUM", "Switch truy cập giảng đường tầng 2 TA2"),
            ("KMA-ACC-LAB-01", "KMA-AST-013", "ACCESS_SWITCH", "Cisco", "Catalyst 2960X-48TS", "FOC2312X003", "10.10.10.33", "00:1A:2B:10:05:03", "IOS 15.2(7)E", "RACK-TB-01", 16, "active", "HIGH", "Switch phòng Lab ATTT-01 (48 máy thực hành)"),
            ("KMA-ACC-LAB-02", "KMA-AST-014", "ACCESS_SWITCH", "Cisco", "Catalyst 2960X-48TS", "FOC2312X004", "10.10.10.34", "00:1A:2B:10:05:04", "IOS 15.2(7)E", "RACK-TB-01", 14, "maintenance", "MEDIUM", "Switch phòng Lab ATTT-02 (đang nâng cấp firmware)"),
            ("KMA-ACC-KTX-01", "KMA-AST-015", "ACCESS_SWITCH", "Aruba", "2530-48G-PoE+", "CN2210P005", "10.10.10.35", "00:1A:2B:10:05:05", "YA.16.11", "RACK-KTX-01", 12, "down", "MEDIUM", "Switch truy cập tầng 3 Ký túc xá (mất kết nối nguồn PoE)"),
            ("KMA-WLC-01", "KMA-AST-016", "WIRELESS_CONTROLLER", "Cisco", "Catalyst 9800-L", "TTM2405W001", "10.10.10.40", "00:1A:2B:10:06:01", "IOS-XE 17.9.4", "RACK-DC-01", 25, "active", "HIGH", "Bộ điều khiển tập trung hệ thống Wi-Fi KMA"),
            ("KMA-AP-TA2-F3", "KMA-AST-017", "ACCESS_POINT", "Cisco", "Catalyst 9120AXI", "KWC2401AP01", "10.10.10.41", "00:1A:2B:10:06:11", "AP-OS 17.9", "RACK-TA2-01", 10, "active", "LOW", "Điểm phát Wi-Fi khu vực giảng đường TA2 tầng 3"),
            ("KMA-AP-LIB-01", "KMA-AST-018", "ACCESS_POINT", "Cisco", "Catalyst 9120AXI", "KWC2401AP02", "10.10.10.42", "00:1A:2B:10:06:12", "AP-OS 17.9", "RACK-KTX-01", 8, "active", "LOW", "Điểm phát Wi-Fi phòng đọc Thư viện"),
            ("KMA-SRV-DNS-AD", "KMA-AST-019", "SERVER", "Dell", "PowerEdge R750", "DLL750KMA01", "10.10.50.10", "00:1A:2B:50:01:01", "Windows Server 2022", "RACK-DC-02", 20, "active", "CRITICAL", "Máy chủ Active Directory, DNS nội bộ & DHCP"),
            ("KMA-SRV-LMS-RAD", "KMA-AST-020", "SERVER", "HPE", "ProLiant DL380 Gen10", "HPE380KMA02", "10.10.50.20", "00:1A:2B:50:01:02", "Ubuntu 24.04 LTS", "RACK-DC-02", 18, "active", "HIGH", "Máy chủ Cổng đào tạo LMS & FreeRADIUS xác thực 802.1X"),
        ]
        dev_ids = {}
        for (hn, tag, dtype, vendor, model, sn, ip, mac, osv, rcode, upos, st, crit, notes) in devices_spec:
            cur = conn.execute(
                """INSERT INTO devices (hostname, asset_tag, device_type, vendor, model, serial_number,
                   management_ip, mac_address, os_version, rack_id, u_position, status, critical_level,
                   simulated, notes, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?)""",
                (hn, tag, dtype, vendor, model, sn, ip, mac, osv, rack_ids[rcode], upos, st, crit, notes, ts(hours_ago=600), ts(hours_ago=2)),
            )
            dev_ids[hn] = cur.lastrowid

        # 7. Interfaces cho từng thiết bị
        for idx, (hn, tag, dtype, vendor, model, sn, ip, mac, osv, rcode, upos, st, crit, notes) in enumerate(devices_spec, 1):
            did = dev_ids[hn]
            oper = "down" if st == "down" else "up"
            mgmt_vlan = vlan_ids[50] if dtype == "SERVER" else vlan_ids[10]
            conn.execute(
                """INSERT INTO interfaces (device_id, name, speed_mbps, mac_address, ip_address, vlan_id, admin_status, oper_status, description)
                   VALUES (?, ?, ?, ?, ?, ?, 'up', ?, ?)""",
                (did, "Mgmt0" if dtype != "SERVER" else "eno1", 1000, mac, ip, mgmt_vlan, oper, "Cổng quản trị chính"),
            )
            if dtype in ("CORE_SWITCH", "DISTRIBUTION_SWITCH", "FIREWALL", "ROUTER"):
                for p in (1, 2):
                    conn.execute(
                        """INSERT INTO interfaces (device_id, name, speed_mbps, mac_address, ip_address, vlan_id, admin_status, oper_status, description)
                           VALUES (?, ?, ?, ?, NULL, ?, 'up', ?, ?)""",
                        (did, f"TenGig1/0/{p}", 10000, f"00:1A:2B:{idx:02X}:10:0{p}", vlan_ids[10], oper, f"Uplink quang 10G #{p}"),
                    )
            elif dtype == "ACCESS_SWITCH":
                for p in (1, 2):
                    conn.execute(
                        """INSERT INTO interfaces (device_id, name, speed_mbps, mac_address, ip_address, vlan_id, admin_status, oper_status, description)
                           VALUES (?, ?, ?, ?, NULL, ?, 'up', ?, ?)""",
                        (did, f"Gig0/1/{p}", 1000, f"00:1A:2B:{idx:02X}:20:0{p}", vlan_ids[30], oper, f"Cổng uplink/access #{p}"),
                    )

        # 8. Network Links (24 liên kết hình thành cây topology 4 tầng)
        links_spec = [
            ("KMA-RTR-VNPT-01", "TenGig1/0/1", "KMA-FW-EDGE-01", "TenGig1/0/1", "FIBER", 10000, "up"),
            ("KMA-RTR-VTL-02", "TenGig1/0/1", "KMA-FW-EDGE-02", "TenGig1/0/1", "FIBER", 10000, "up"),
            ("KMA-FW-EDGE-01", "TenGig1/0/2", "KMA-FW-EDGE-02", "TenGig1/0/2", "FIBER", 10000, "up"),
            ("KMA-FW-EDGE-01", "TenGig1/0/1", "KMA-CORE-SW-01", "TenGig1/0/1", "FIBER", 10000, "up"),
            ("KMA-FW-EDGE-02", "TenGig1/0/1", "KMA-CORE-SW-02", "TenGig1/0/1", "FIBER", 10000, "up"),
            ("KMA-CORE-SW-01", "TenGig1/0/2", "KMA-CORE-SW-02", "TenGig1/0/2", "FIBER", 40000, "up"),
            ("KMA-CORE-SW-01", "TenGig1/0/1", "KMA-DIST-TA1", "TenGig1/0/1", "FIBER", 10000, "up"),
            ("KMA-CORE-SW-01", "TenGig1/0/2", "KMA-DIST-TA2", "TenGig1/0/1", "FIBER", 10000, "up"),
            ("KMA-CORE-SW-02", "TenGig1/0/1", "KMA-DIST-LAB", "TenGig1/0/1", "FIBER", 10000, "up"),
            ("KMA-CORE-SW-02", "TenGig1/0/2", "KMA-DIST-KTX", "TenGig1/0/1", "FIBER", 10000, "up"),
            ("KMA-CORE-SW-01", "TenGig1/0/2", "KMA-WLC-01", "Mgmt0", "FIBER", 10000, "up"),
            ("KMA-CORE-SW-01", "TenGig1/0/1", "KMA-SRV-DNS-AD", "eno1", "FIBER", 10000, "up"),
            ("KMA-CORE-SW-02", "TenGig1/0/2", "KMA-SRV-LMS-RAD", "eno1", "FIBER", 10000, "up"),
            ("KMA-DIST-TA1", "TenGig1/0/2", "KMA-ACC-TA1-F1", "Gig0/1/1", "FIBER", 1000, "up"),
            ("KMA-DIST-TA2", "TenGig1/0/2", "KMA-ACC-TA2-F2", "Gig0/1/1", "FIBER", 1000, "up"),
            ("KMA-DIST-LAB", "TenGig1/0/2", "KMA-ACC-LAB-01", "Gig0/1/1", "FIBER", 10000, "up"),
            ("KMA-DIST-LAB", "TenGig1/0/1", "KMA-ACC-LAB-02", "Gig0/1/1", "FIBER", 10000, "degraded"),
            ("KMA-DIST-KTX", "TenGig1/0/2", "KMA-ACC-KTX-01", "Gig0/1/1", "FIBER", 1000, "down"),
            ("KMA-ACC-TA2-F2", "Gig0/1/2", "KMA-AP-TA2-F3", "Mgmt0", "COPPER", 1000, "up"),
            ("KMA-DIST-KTX", "TenGig1/0/1", "KMA-AP-LIB-01", "Mgmt0", "COPPER", 1000, "up"),
            ("KMA-WLC-01", "Mgmt0", "KMA-AP-TA2-F3", "Mgmt0", "LOGICAL", 1000, "up"),
            ("KMA-WLC-01", "Mgmt0", "KMA-AP-LIB-01", "Mgmt0", "LOGICAL", 1000, "up"),
        ]
        for s_hn, s_if, t_hn, t_if, ltype, bw, st in links_spec:
            conn.execute(
                """INSERT INTO network_links (source_device_id, source_interface, target_device_id,
                   target_interface, link_type, bandwidth_mbps, status)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (dev_ids[s_hn], s_if, dev_ids[t_hn], t_if, ltype, bw, st),
            )

        # 9. IP Addresses (gắn IP thiết bị + IP cấp phát/dự phòng/trống cho các subnet)
        # Subnet 10.10.10.0/24: tất cả thiết bị quản trị
        for hn, _, dtype, _, _, _, ip, mac, *_ in devices_spec:
            if ip.startswith("10.10.10."):
                conn.execute(
                    """INSERT INTO ip_addresses (ip_address, subnet_id, device_id, mac_address, hostname, status, assigned_to, updated_at)
                       VALUES (?, ?, ?, ?, ?, 'allocated', 'Trung tâm CNTT', ?)""",
                    (ip, subnet_ids["10.10.10.0/24"], dev_ids[hn], mac, hn, ts(hours_ago=240)),
                )
            elif ip.startswith("10.10.50."):
                conn.execute(
                    """INSERT INTO ip_addresses (ip_address, subnet_id, device_id, mac_address, hostname, status, assigned_to, updated_at)
                       VALUES (?, ?, ?, ?, ?, 'allocated', 'Cụm máy chủ DC-KMA', ?)""",
                    (ip, subnet_ids["10.10.50.0/24"], dev_ids[hn], mac, hn, ts(hours_ago=240)),
                )
        # Thêm các bản ghi IP bổ sung (allocated, reserved, free) để tổng > 65 IP
        extra_ips = [
            ("10.10.10.0/24", [(50, "reserved", "KMA-SIEM-COLLECTOR", "Tổ An toàn mạng"), (51, "reserved", "KMA-NTP-BACKUP", "Trung tâm CNTT"), (52, "free", None, None), (53, "free", None, None)]),
            ("10.10.20.0/24", [(10, "allocated", "PC-PHONG-DAOTAO-01", "Phòng Đào tạo"), (11, "allocated", "PC-PHONG-DAOTAO-02", "Phòng Đào tạo"), (12, "allocated", "PC-KHOA-ATTT-01", "Khoa ATTT"), (13, "allocated", "PC-KHOA-CNTT-01", "Khoa CNTT"), (14, "allocated", "PRINTER-TA1-F2", "Văn phòng Học viện"), (15, "reserved", "VIP-MEETING-ROOM", "Phòng họp Giao ban"), (16, "free", None, None), (17, "free", None, None)]),
            ("10.10.30.0/24", [(10 + i, "allocated" if i < 8 else "free", f"SV-TA2-P301-{i+1:02d}" if i < 8 else None, "Giảng đường TA2" if i < 8 else None) for i in range(12)]),
            ("10.10.40.0/24", [(10 + i, "allocated" if i < 10 else "reserved", f"LAB-ATTT-PC{i+1:02d}", "Phòng Lab ATTT-01") for i in range(12)]),
            ("10.10.50.0/24", [(30, "allocated", "KMA-SRV-PORTAL", "Cổng thông tin điện tử"), (31, "allocated", "KMA-SRV-DB-01", "Cơ sở dữ liệu Đào tạo"), (32, "allocated", "KMA-SRV-BACKUP", "Máy chủ sao lưu NAS"), (33, "reserved", "KMA-SRV-STAGING", "Môi trường kiểm thử"), (34, "free", None, None)]),
            ("10.10.60.0/24", [(10, "allocated", "GUEST-CONF-01", "Hội trường lớn"), (11, "allocated", "GUEST-CONF-02", "Hội trường lớn"), (12, "free", None, None)]),
            ("10.10.70.0/24", [(10, "allocated", "CAM-CONG-CHINH", "Bảo vệ"), (11, "allocated", "CAM-SAN-TA1", "Bảo vệ"), (12, "allocated", "CAM-KTX-A", "Ban Quản lý KTX"), (13, "allocated", "CAM-DC-KMA", "Trung tâm CNTT"), (14, "reserved", "CAM-BAI-XE", "Bảo vệ")]),
        ]
        for cidr, rows in extra_ips:
            prefix = ".".join(cidr.split(".")[:3])
            sid = subnet_ids[cidr]
            for last_oct, st, hname, owner in rows:
                ip = f"{prefix}.{last_oct}"
                mac = f"02:4B:4D:{last_oct:02X}:{sid:02X}:01" if st == "allocated" else None
                conn.execute(
                    """INSERT INTO ip_addresses (ip_address, subnet_id, device_id, mac_address, hostname, status, assigned_to, updated_at)
                       VALUES (?, ?, NULL, ?, ?, ?, ?, ?)""",
                    (ip, sid, mac, hname, st, owner, ts(hours_ago=rng.randint(2, 120))),
                )

        # 10. Alert Rules (10 luật cảnh báo thực tế)
        rules_spec = [
            ("CPU vượt ngưỡng cảnh báo", "cpu_pct", ">", 80.0, "WARNING", 1, "CPU vượt quá 80% trên thiết bị mạng/máy chủ"),
            ("CPU quá tải nghiêm trọng", "cpu_pct", ">", 92.0, "CRITICAL", 1, "CPU vượt quá 92%, nguy cơ nghẽn chuyển mạch"),
            ("Bộ nhớ RAM cao", "memory_pct", ">", 85.0, "WARNING", 1, "Bộ nhớ RAM sử dụng vượt quá 85%"),
            ("Bộ nhớ RAM cạn kiệt", "memory_pct", ">", 95.0, "CRITICAL", 1, "Bộ nhớ RAM vượt 95%, có thể khởi động lại tiến trình"),
            ("Độ trễ mạng tăng cao", "latency_ms", ">", 60.0, "WARNING", 1, "Độ trễ phản hồi vượt 60ms"),
            ("Độ trễ mạng nghiêm trọng", "latency_ms", ">", 150.0, "CRITICAL", 1, "Độ trễ vượt 150ms ảnh hưởng dịch vụ trực tuyến"),
            ("Mất gói tin bất thường", "packet_loss_pct", ">", 2.0, "WARNING", 1, "Tỷ lệ mất gói vượt 2%"),
            ("Mất gói tin nghiêm trọng", "packet_loss_pct", ">", 10.0, "CRITICAL", 1, "Tỷ lệ mất gói vượt 10%"),
            ("Thiết bị mất kết nối (Down)", "device_down", "==", 1.0, "CRITICAL", 1, "Thiết bị không phản hồi kiểm tra sống (ICMP/TCP)"),
            ("Cảnh báo thông tin CPU tăng nhẹ", "cpu_pct", ">", 70.0, "INFO", 0, "Luật theo dõi mềm (mặc định tắt)"),
        ]
        rule_ids = {}
        for name, mtype, op, thr, sev, en, desc in rules_spec:
            cur = conn.execute(
                """INSERT INTO alert_rules (name, metric_type, operator, threshold_value, severity, is_enabled, description)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (name, mtype, op, thr, sev, en, desc),
            )
            rule_ids[name] = cur.lastrowid

        # 11. Monitoring Metrics (24 giờ lịch sử, mỗi 60 phút = 25 mẫu/thiết bị => 500 mẫu)
        for hn, _, dtype, *_rest in devices_spec:
            did = dev_ids[hn]
            st = _rest[8]  # status
            base_cpu = 42.0 if dtype in ("CORE_SWITCH", "FIREWALL") else (55.0 if dtype == "SERVER" else 28.0)
            base_mem = 58.0 if dtype == "SERVER" else 44.0
            base_lat = 2.5 if "DC" in _rest[6] else 8.0
            for step in range(24, -1, -1):
                t_str = ts(hours_ago=step)
                if st == "down" and step <= 4:
                    cpu, mem, lat, loss, b_in, b_out, mst = 0.0, 0.0, 0.0, 100.0, 0.0, 0.0, "down"
                elif st == "maintenance" and step <= 2:
                    cpu, mem, lat, loss, b_in, b_out, mst = 15.0, 35.0, 5.0, 0.0, 12.0, 8.0, "maintenance"
                else:
                    # Tạo đỉnh CPU rõ nét cho KMA-FW-EDGE-01 và KMA-SRV-LMS-RAD ở mẫu gần nhất
                    spike = 40.0 if (hn == "KMA-FW-EDGE-01" and step == 0) else (32.0 if (hn == "KMA-SRV-LMS-RAD" and step == 0) else 0.0)
                    cpu = round(min(97.0, max(8.0, base_cpu + rng.uniform(-9, 11) + spike)), 1)
                    mem = round(min(94.0, max(18.0, base_mem + rng.uniform(-6, 8) + (18.0 if spike else 0))), 1)
                    lat = round(max(0.8, base_lat + rng.uniform(-1.0, 6.0) + (68.0 if hn == "KMA-DIST-KTX" and step == 0 else 0)), 2)
                    loss = round(3.4 if (hn == "KMA-DIST-KTX" and step == 0) else (0.0 if rng.random() > 0.1 else rng.uniform(0.1, 0.8)), 2)
                    b_in = round(rng.uniform(120, 950) if dtype in ("CORE_SWITCH", "FIREWALL", "ROUTER") else rng.uniform(25, 320), 1)
                    b_out = round(b_in * rng.uniform(0.65, 1.15), 1)
                    mst = "up"
                conn.execute(
                    """INSERT INTO monitoring_metrics (device_id, cpu_pct, memory_pct, latency_ms,
                       packet_loss_pct, bandwidth_in_mbps, bandwidth_out_mbps, status, collected_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (did, cpu, mem, lat, loss, b_in, b_out, mst, t_str),
                )

        # 12. Alerts (10 cảnh báo đủ trạng thái open / acknowledged / resolved)
        alerts_spec = [
            ("KMA-ACC-KTX-01", "Thiết bị mất kết nối (Down)", "CRITICAL", "Thiết bị KMA-ACC-KTX-01 mất kết nối", "Không nhận được phản hồi ICMP/TCP sau 3 lần thử", 1.0, "open", None, 4, None),
            ("KMA-FW-EDGE-01", "CPU vượt ngưỡng cảnh báo", "WARNING", "CPU KMA-FW-EDGE-01 đạt 84.5%", "Lưu lượng giờ cao điểm tăng đột biến trên cổng WAN", 84.5, "open", None, 1, None),
            ("KMA-SRV-LMS-RAD", "CPU vượt ngưỡng cảnh báo", "WARNING", "CPU KMA-SRV-LMS-RAD đạt 88.2%", "Lượng sinh viên đăng nhập thi trực tuyến tăng mạnh", 88.2, "acknowledged", "noc", 2, None),
            ("KMA-DIST-KTX", "Độ trễ mạng tăng cao", "WARNING", "Độ trễ KMA-DIST-KTX vượt 75ms", "Độ trễ uplink về Core Switch tăng cao", 75.8, "open", None, 1, None),
            ("KMA-DIST-KTX", "Mất gói tin bất thường", "WARNING", "Mất gói trên KMA-DIST-KTX đạt 3.4%", "Nghi ngờ suy hao tuyến cáp quang nối KTX", 3.4, "acknowledged", "neteng", 3, None),
            ("KMA-CORE-SW-01", "Bộ nhớ RAM cao", "WARNING", "RAM KMA-CORE-SW-01 đạt 86.1%", "Bảng định tuyến và ARP tăng cao", 86.1, "resolved", "neteng", 18, 16),
            ("KMA-RTR-VNPT-01", "Độ trễ mạng tăng cao", "WARNING", "Độ trễ tuyến VNPT tăng 92ms", "Nhà mạng bảo trì tuyến trục phía Bắc", 92.4, "resolved", "noc", 36, 33),
            ("KMA-ACC-LAB-01", "Mất gói tin bất thường", "WARNING", "Mất gói 2.8% tại phòng Lab ATTT-01", "Phát hiện lưu lượng quét mạng trong giờ thực hành", 2.8, "resolved", "noc", 48, 46),
            ("KMA-SRV-DNS-AD", "CPU quá tải nghiêm trọng", "CRITICAL", "CPU KMA-SRV-DNS-AD đạt 93.0%", "Dịch vụ DNS bị truy vấn lặp, đã áp dụng rate-limit", 93.0, "resolved", "neteng", 72, 70),
            ("KMA-AP-TA2-F3", "Độ trễ mạng tăng cao", "INFO", "Tải kết nối Wi-Fi tầng 3 TA2 tăng", "Số lượng client đồng thời đạt 85 thiết bị", 62.0, "resolved", "noc", 26, 24),
        ]
        alert_ids = []
        for hn, rname, sev, title, msg, mval, st, ack_u, c_h, r_h in alerts_spec:
            cur = conn.execute(
                """INSERT INTO alerts (device_id, rule_id, severity, title, message, metric_value, status,
                   acknowledged_by, created_at, resolved_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    dev_ids[hn],
                    rule_ids[rname],
                    sev,
                    title,
                    msg,
                    mval,
                    st,
                    user_ids[ack_u] if ack_u else None,
                    ts(hours_ago=c_h),
                    ts(hours_ago=r_h) if r_h is not None else None,
                ),
            )
            alert_ids.append(cur.lastrowid)

        # 13. Incident Tickets (8 phiếu sự cố đủ các trạng thái)
        year = now.year
        tickets_spec = [
            (f"INC-{year}-0001", "Mất kết nối toàn bộ tầng 3 Ký túc xá (KMA-ACC-KTX-01)", "Switch KMA-ACC-KTX-01 không phản hồi, kiểm tra nguồn PoE tại tủ RACK-KTX-01.", "URGENT", "in_progress", "KMA-ACC-KTX-01", alert_ids[0], "noc", "neteng", None, 4, None),
            (f"INC-{year}-0002", "Suy hao tuyến cáp quang kết nối Ký túc xá", "Độ trễ >75ms và mất gói 3.4% từ KMA-DIST-KTX về Core.", "HIGH", "assigned", "KMA-DIST-KTX", alert_ids[4], "noc", "neteng", None, 3, None),
            (f"INC-{year}-0003", "Phòng học TA2-302 không truy cập được Wi-Fi KMA-Staff", "Giảng viên phản ánh không nhận được IP từ DHCP khi kết nối SSID KMA-Staff.", "MEDIUM", "open", "KMA-AP-TA2-F3", None, "staff", None, None, 2, None),
            (f"INC-{year}-0004", "CPU máy chủ LMS tăng cao giờ thi giữa kỳ", "Hệ thống LMS phản hồi chậm do CPU đạt 88%.", "HIGH", "in_progress", "KMA-SRV-LMS-RAD", alert_ids[2], "noc", "noc", None, 2, None),
            (f"INC-{year}-0005", "Lỗi cấp phát địa chỉ IP tại phòng Lab ATTT-01", "Sinh viên không nhận được IP thuộc VLAN 40.", "MEDIUM", "resolved", "KMA-ACC-LAB-01", None, "staff", "neteng", "Đã mở rộng dải DHCP pool VLAN 40 và cấu hình lại ip helper-address.", 28, 25),
            (f"INC-{year}-0006", "Quá tải truy vấn DNS trên KMA-SRV-DNS-AD", "Phát hiện máy trạm bị nhiễm mã độc gửi truy vấn DNS liên tục.", "URGENT", "closed", "KMA-SRV-DNS-AD", alert_ids[8], "noc", "neteng", "Đã cô lập cổng switch máy trạm nhiễm mã độc và bật DNS Response Rate Limiting.", 72, 69),
            (f"INC-{year}-0007", "Độ trễ truy cập Internet tăng cao buổi sáng", "Đường truyền VNPT chập chờn do bảo trì tuyến trục.", "MEDIUM", "closed", "KMA-RTR-VNPT-01", alert_ids[6], "noc", "noc", "Đã chuyển định tuyến dự phòng sang tuyến Viettel (KMA-RTR-VTL-02).", 36, 33),
            (f"INC-{year}-0008", "Yêu cầu mở cổng truy cập phòng thực hành Lab ATTT-02", "Khoa ATTT đề nghị cấu hình tách VLAN cho lớp thực hành phân tích mã độc.", "LOW", "open", "KMA-ACC-LAB-02", None, "staff", None, None, 6, None),
        ]
        for code, title, desc, prio, st, hn, aid, rep, asg, res, c_h, r_h in tickets_spec:
            conn.execute(
                """INSERT INTO incident_tickets (ticket_code, title, description, priority, status, device_id,
                   alert_id, reporter_id, assignee_id, resolution_notes, created_at, updated_at, resolved_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    code,
                    title,
                    desc,
                    prio,
                    st,
                    dev_ids[hn] if hn else None,
                    aid,
                    user_ids[rep],
                    user_ids[asg] if asg else None,
                    res,
                    ts(hours_ago=c_h),
                    ts(hours_ago=r_h if r_h is not None else max(0, c_h - 1)),
                    ts(hours_ago=r_h) if r_h is not None else None,
                ),
            )

        # 14. Maintenance Schedules (5 lịch bảo trì)
        maint_spec = [
            ("Nâng cấp firmware IOS 15.2(7)E cho KMA-ACC-LAB-02", "KMA-ACC-LAB-02", "neteng", -2, 2, "in_progress", "Đang sao lưu cấu hình và nạp firmware mới ngoài giờ thực hành"),
            ("Bảo trì định kỳ kiểm tra nguồn dự phòng Core Switch", "KMA-CORE-SW-02", "neteng", 24, 27, "planned", "Kiểm tra quạt tản nhiệt và mô-đun quang 40G"),
            ("Cập nhật bản vá bảo mật FortiOS 7.4.4", "KMA-FW-EDGE-02", "neteng", 48, 51, "planned", "Nâng cấp node Passive trước khi failover"),
            ("Vệ sinh tủ rack và đo suy hao cáp quang Tòa TA2", "KMA-DIST-TA2", "noc", -72, -69, "completed", "Hoàn tất, suy hao các tuyến đều đạt < 0.8 dB"),
            ("Tối ưu kênh phát sóng Wi-Fi Thư viện", "KMA-AP-LIB-01", "noc", -120, -118, "completed", "Đã chuyển kênh 5GHz tránh nhiễu chéo"),
        ]
        for title, hn, tech, start_off, end_off, st, notes in maint_spec:
            s_t = (now + timedelta(hours=start_off)).strftime(TS_FMT)
            e_t = (now + timedelta(hours=end_off)).strftime(TS_FMT)
            conn.execute(
                """INSERT INTO maintenance_schedules (title, device_id, technician_id, scheduled_start,
                   scheduled_end, status, notes, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (title, dev_ids[hn], user_ids[tech], s_t, e_t, st, notes, ts(hours_ago=140)),
            )

        # 15. Config Backups (2-3 phiên bản cho các thiết bị trọng yếu, có khác biệt thực tế để diff)
        core_cfg_v1 = """! KMA-CORE-SW-01 Running Configuration
version 17.9
hostname KMA-CORE-SW-01
service timestamps log datetime msec
aaa new-model
!
vlan 10
 name VLAN10-MGMT
vlan 20
 name VLAN20-STAFF
vlan 30
 name VLAN30-STUDENT
vlan 40
 name VLAN40-LAB-ATTT
vlan 50
 name VLAN50-SERVER-DMZ
!
interface TenGig1/0/1
 description Uplink to KMA-FW-EDGE-01
 switchport mode trunk
 switchport trunk allowed vlan 10,20,30,40,50
 no shutdown
!
interface TenGig1/0/2
 description StackWise Link to KMA-CORE-SW-02
 switchport mode trunk
 no shutdown
!
ntp server 10.10.10.5
logging host 10.10.10.20
snmp-server community KMA_OLD_RO RO
ip ssh version 2
end
"""
        core_cfg_v2 = """! KMA-CORE-SW-01 Running Configuration
version 17.9
hostname KMA-CORE-SW-01
service timestamps log datetime msec
aaa new-model
!
vlan 10
 name VLAN10-MGMT
vlan 20
 name VLAN20-STAFF
vlan 30
 name VLAN30-STUDENT
vlan 40
 name VLAN40-LAB-ATTT
vlan 50
 name VLAN50-SERVER-DMZ
vlan 70
 name VLAN70-IOT-CAM
!
interface TenGig1/0/1
 description Uplink to KMA-FW-EDGE-01 (HA Active)
 switchport mode trunk
 switchport trunk allowed vlan 10,20,30,40,50,70
 storm-control broadcast level 15.00
 no shutdown
!
interface TenGig1/0/2
 description StackWise Link to KMA-CORE-SW-02
 switchport mode trunk
 no shutdown
!
ntp server 10.10.10.5 prefer
ntp server 10.10.50.10
logging host 10.10.10.20
snmp-server community KMA_RO_MONITOR RO
ip ssh version 2
end
"""
        fw_cfg_v1 = """# FortiGate 200F - KMA-FW-EDGE-01
config system global
    set hostname "KMA-FW-EDGE-01"
    set timezone 57
end
config firewall policy
    edit 1
        set name "Allow-Staff-Internet"
        set srcintf "port2"
        set dstintf "wan1"
        set action accept
        set service "HTTP" "HTTPS" "DNS"
        set nat enable
    next
end
"""
        fw_cfg_v2 = """# FortiGate 200F - KMA-FW-EDGE-01
config system global
    set hostname "KMA-FW-EDGE-01"
    set timezone 57
    set strong-crypto enable
end
config firewall policy
    edit 1
        set name "Allow-Staff-Internet"
        set srcintf "port2"
        set dstintf "wan1"
        set action accept
        set service "HTTPS" "DNS"
        set utm-status enable
        set ips-sensor "kma-high-security"
        set nat enable
    next
    edit 2
        set name "Block-Lab-Direct-WAN"
        set srcintf "vlan40"
        set dstintf "wan1"
        set action deny
        set logtraffic all
    next
end
"""
        backups_spec = [
            ("KMA-CORE-SW-01", "v1.0", core_cfg_v1, "neteng", "Bản sao lưu chuẩn ban đầu đầu học kỳ", 240),
            ("KMA-CORE-SW-01", "v2.0", core_cfg_v2, "neteng", "Bổ sung VLAN 70 Camera, bật storm-control và cập nhật SNMP", 24),
            ("KMA-FW-EDGE-01", "v1.0", fw_cfg_v1, "neteng", "Cấu hình tường lửa biên cơ sở", 180),
            ("KMA-FW-EDGE-01", "v2.0", fw_cfg_v2, "neteng", "Bật IPS sensor, strong-crypto và chặn Lab truy cập WAN trực tiếp", 12),
            ("KMA-RTR-VNPT-01", "v1.0", "hostname KMA-RTR-VNPT-01\nip route 0.0.0.0 0.0.0.0 203.162.1.1\nend\n", "noc", "Sao lưu cấu hình định tuyến VNPT", 72),
            ("KMA-DIST-LAB", "v1.0", "hostname KMA-DIST-LAB\nvlan 40\n name VLAN40-LAB-ATTT\nend\n", "neteng", "Sao lưu trước khi tách VLAN Lab ATTT", 48),
        ]
        for hn, vtag, cfg, creator, notes, h_ago in backups_spec:
            conn.execute(
                """INSERT INTO config_backups (device_id, version_tag, config_content, checksum_sha256,
                   created_by, notes, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (dev_ids[hn], vtag, cfg, _sha256(cfg), user_ids[creator], notes, ts(hours_ago=h_ago)),
            )

        # 16. Audit Logs (~30 bản ghi kiểm toán mẫu)
        audit_seed = [
            ("admin", "LOGIN_SUCCESS", "user", str(user_ids["admin"]), "Đăng nhập hệ thống thành công", "10.10.10.100", 50),
            ("neteng", "LOGIN_SUCCESS", "user", str(user_ids["neteng"]), "Đăng nhập hệ thống thành công", "10.10.20.12", 48),
            ("neteng", "DEVICE_CREATE", "device", str(dev_ids["KMA-CORE-SW-01"]), "Khai báo thiết bị KMA-CORE-SW-01", "10.10.20.12", 47),
            ("neteng", "VLAN_CREATE", "vlan", str(vlan_ids[40]), "Khởi tạo VLAN 40 - Phòng Lab ATTT", "10.10.20.12", 46),
            ("neteng", "IP_ALLOCATE", "ip_address", "1", "Cấp phát IP 10.10.40.10 cho LAB-ATTT-PC01", "10.10.20.12", 45),
            ("neteng", "BACKUP_CREATE", "config_backup", "2", "Sao lưu cấu hình KMA-CORE-SW-01 phiên bản v2.0", "10.10.20.12", 24),
            ("neteng", "BACKUP_CREATE", "config_backup", "4", "Sao lưu cấu hình KMA-FW-EDGE-01 phiên bản v2.0", "10.10.20.12", 12),
            ("noc", "LOGIN_SUCCESS", "user", str(user_ids["noc"]), "Đăng nhập ca trực NOC", "10.10.10.105", 6),
            ("noc", "ALERT_ACK", "alert", str(alert_ids[2]), "Xác nhận cảnh báo CPU cao trên KMA-SRV-LMS-RAD", "10.10.10.105", 2),
            ("noc", "INCIDENT_CREATE", "incident", "1", f"Tạo phiếu sự cố INC-{year}-0001 cho KMA-ACC-KTX-01", "10.10.10.105", 4),
            ("neteng", "INCIDENT_ASSIGN", "incident", "1", f"Nhận xử lý phiếu INC-{year}-0001", "10.10.20.12", 3),
            ("neteng", "MAINTENANCE_STATUS", "maintenance", "1", "Bắt đầu bảo trì nâng cấp firmware KMA-ACC-LAB-02", "10.10.20.12", 2),
            ("staff", "INCIDENT_CREATE", "incident", "3", f"Báo cáo sự cố Wi-Fi giảng đường TA2-302 (INC-{year}-0003)", "10.10.20.15", 2),
            ("leader", "LOGIN_SUCCESS", "user", str(user_ids["leader"]), "Đăng nhập xem báo cáo SLA định kỳ", "10.10.20.5", 1),
        ]
        for uname, act, etype, eid, det, ip, h_ago in audit_seed:
            conn.execute(
                """INSERT INTO audit_logs (user_id, username, action, entity_type, entity_id, details, ip_address, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (user_ids[uname], uname, act, etype, eid, det, ip, ts(hours_ago=h_ago)),
            )

        conn.commit()
        return db_path
    finally:
        conn.close()


if __name__ == "__main__":
    p = seed()
    print(f"Đã khởi tạo và nạp dữ liệu mẫu thành công tại: {p}")
