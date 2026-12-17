"""Dịch vụ quản lý địa chỉ IP (IPAM), VLAN và subnet."""
import ipaddress

from ..errors import ConflictError, NotFoundError, ValidationError
from ..models.repositories import (DeviceRepository, IpAddressRepository, LocationRepository, SubnetRepository,
                                   VlanRepository)
from ..security.auth import audit_log
from ..utils import clean_choice, clean_int, clean_str, now_str, validate_ipv4, validate_mac

MIN_PREFIX, MAX_PREFIX = 22, 30


class IpamService:
    def __init__(self, db):
        self.db = db
        self.vlans = VlanRepository(db)
        self.subnets = SubnetRepository(db)
        self.ips = IpAddressRepository(db)
        self.devices = DeviceRepository(db)
        self.locations = LocationRepository(db)

    # ---- VLAN -------------------------------------------------------
    def list_vlans(self):
        return self.vlans.list_with_usage()

    def _vlan_values(self, data, partial=False):
        out = {}
        if not partial or "vlan_number" in data:
            out["vlan_number"] = clean_int(data, "vlan_number", "Số VLAN", required=True, minimum=1, maximum=4094)
        if not partial or "name" in data:
            out["name"] = clean_str(data, "name", "Tên VLAN", required=True, max_len=80)
        if not partial or "department" in data:
            out["department"] = clean_str(data, "department", "Đơn vị", max_len=100)
        if not partial or "description" in data:
            out["description"] = clean_str(data, "description", "Mô tả", max_len=300)
        return out

    def create_vlan(self, data, actor):
        values = self._vlan_values(data)
        if self.vlans.get_by_number(values["vlan_number"]):
            raise ConflictError(f"VLAN {values['vlan_number']} đã tồn tại")
        vid = self.vlans.insert(**values)
        audit_log("VLAN_CREATE", "vlan", vid, f"Tạo VLAN {values['vlan_number']} - {values['name']}", self.db, actor)
        self.db.commit()
        return self.vlans.get(vid)

    def update_vlan(self, vlan_id, data, actor):
        vlan = self.vlans.get(vlan_id)
        if not vlan:
            raise NotFoundError("Không tìm thấy VLAN")
        values = self._vlan_values(data, partial=True)
        if "vlan_number" in values:
            other = self.vlans.get_by_number(values["vlan_number"])
            if other and other["id"] != vlan_id:
                raise ConflictError(f"VLAN {values['vlan_number']} đã tồn tại")
        self.vlans.update(vlan_id, **values)
        audit_log("VLAN_UPDATE", "vlan", vlan_id, f"Cập nhật VLAN {vlan['vlan_number']}", self.db, actor)
        self.db.commit()
        return self.vlans.get(vlan_id)

    def delete_vlan(self, vlan_id, actor):
        vlan = self.vlans.get(vlan_id)
        if not vlan:
            raise NotFoundError("Không tìm thấy VLAN")
        subnets, ifaces = self.vlans.usage(vlan_id)
        if subnets or ifaces:
            raise ConflictError(f"VLAN đang được sử dụng ({subnets} subnet, {ifaces} cổng) nên không thể xóa")
        self.vlans.delete(vlan_id)
        audit_log("VLAN_DELETE", "vlan", vlan_id, f"Xóa VLAN {vlan['vlan_number']}", self.db, actor)
        self.db.commit()

    # ---- Subnet -----------------------------------------------------
    @staticmethod
    def _network(subnet):
        return ipaddress.ip_network(subnet["cidr"], strict=True)

    def _capacity(self, subnet):
        net = self._network(subnet)
        return max(net.num_addresses - 2, 0)

    def _used_count(self, subnet, counts):
        used = counts.get("allocated", 0) + counts.get("reserved", 0)
        gw = subnet.get("gateway")
        if gw and not self.ips.get_by_ip(gw):   # gateway luôn được coi là đã dùng
            used += 1
        elif gw:
            row = self.ips.get_by_ip(gw)
            if row["status"] == "free":
                used += 1
        return used

    def _decorate(self, subnet, counts):
        cap = self._capacity(subnet)
        used = self._used_count(subnet, counts)
        subnet["capacity"] = cap
        subnet["allocated"] = counts.get("allocated", 0)
        subnet["reserved"] = counts.get("reserved", 0)
        subnet["used"] = used
        subnet["free"] = max(cap - used, 0)
        subnet["utilization_pct"] = round(used * 100.0 / cap, 1) if cap else 0.0
        return subnet

    def list_subnets(self):
        counts = self.ips.counts_by_subnet()
        return [self._decorate(s, counts.get(s["id"], {})) for s in self.subnets.list_with_vlan()]

    def create_subnet(self, data, actor):
        cidr_raw = clean_str(data, "cidr", "CIDR", required=True, max_len=18)
        try:
            net = ipaddress.ip_network(cidr_raw, strict=True)
        except ValueError:
            raise ValidationError(f"CIDR '{cidr_raw}' không hợp lệ (ví dụ 10.10.20.0/24, địa chỉ mạng phải đúng)")
        if net.version != 4:
            raise ValidationError("Chỉ hỗ trợ IPv4")
        if not MIN_PREFIX <= net.prefixlen <= MAX_PREFIX:
            raise ValidationError(f"Độ dài prefix phải từ /{MIN_PREFIX} đến /{MAX_PREFIX}")
        for s in self.subnets.list():
            other = ipaddress.ip_network(s["cidr"])
            if net.overlaps(other):
                raise ConflictError(f"CIDR {net} chồng lấn với subnet {s['cidr']} đã có")
        vlan_id = clean_int(data, "vlan_id", "VLAN", required=True, minimum=1)
        if not self.vlans.get(vlan_id):
            raise ValidationError("VLAN không tồn tại")
        location_id = clean_int(data, "location_id", "Vị trí", minimum=1)
        if location_id is not None and not self.locations.get(location_id):
            raise ValidationError("Vị trí không tồn tại")
        gateway = data.get("gateway")
        if gateway in (None, ""):
            gateway = str(next(net.hosts()))
        else:
            gateway = validate_ipv4(gateway, "Gateway")
            gw = ipaddress.ip_address(gateway)
            if gw not in net or gw in (net.network_address, net.broadcast_address):
                raise ValidationError("Gateway phải là địa chỉ host nằm trong subnet")
        sid = self.subnets.insert(cidr=str(net), gateway=gateway, vlan_id=vlan_id, location_id=location_id,
                                  description=clean_str(data, "description", "Mô tả", max_len=300))
        self.ips.insert(ip_address=gateway, subnet_id=sid, status="reserved", hostname="gateway",
                        assigned_to="Default gateway", updated_at=now_str())
        audit_log("SUBNET_CREATE", "subnet", sid, f"Tạo subnet {net} (gateway {gateway})", self.db, actor)
        self.db.commit()
        return self._decorate(self.subnets.get(sid), self.ips.counts_by_subnet().get(sid, {}))

    def _get_subnet(self, subnet_id):
        subnet = self.subnets.get(subnet_id)
        if not subnet:
            raise NotFoundError("Không tìm thấy subnet")
        return subnet

    def subnet_ips(self, subnet_id):
        """Bản đồ toàn bộ địa chỉ host của subnet (gộp dòng DB với địa chỉ còn trống)."""
        subnet = self._get_subnet(subnet_id)
        net = self._network(subnet)
        rows = {r["ip_address"]: r for r in self.ips.list_for_subnet(subnet_id)}
        out = []
        for host in net.hosts():
            ip = str(host)
            row = rows.get(ip)
            if row:
                item = dict(row)
            else:
                item = {"id": None, "ip_address": ip, "subnet_id": subnet_id, "device_id": None, "mac_address": None,
                        "hostname": None, "status": "free", "assigned_to": None, "updated_at": None,
                        "device_hostname": None}
            item["is_gateway"] = ip == subnet["gateway"]
            if item["is_gateway"] and item["status"] == "free":
                item["status"] = "reserved"
            out.append(item)
        return {"subnet": self._decorate(dict(subnet), self.ips.counts_by_subnet().get(subnet_id, {})), "ips": out}

    def next_free(self, subnet_id):
        subnet = self._get_subnet(subnet_id)
        net = self._network(subnet)
        taken = {r["ip_address"] for r in self.ips.list_for_subnet(subnet_id) if r["status"] != "free"}
        taken.add(subnet["gateway"])
        for host in net.hosts():
            if str(host) not in taken:
                return str(host)
        raise ConflictError("Subnet đã hết địa chỉ IP trống")

    def allocate(self, data, actor):
        subnet_id = clean_int(data, "subnet_id", "Subnet", required=True, minimum=1)
        subnet = self._get_subnet(subnet_id)
        net = self._network(subnet)
        ip_raw = data.get("ip_address")
        ip = self.next_free(subnet_id) if ip_raw in (None, "") else validate_ipv4(ip_raw)
        addr = ipaddress.ip_address(ip)
        if addr not in net:
            raise ValidationError(f"Địa chỉ {ip} không thuộc subnet {subnet['cidr']}")
        if addr == net.network_address or addr == net.broadcast_address:
            raise ValidationError(f"{ip} là địa chỉ mạng/broadcast, không thể cấp phát")
        if ip == subnet["gateway"]:
            raise ValidationError(f"{ip} là địa chỉ gateway, không thể cấp phát")
        mac = validate_mac(data.get("mac_address"))
        device_id = clean_int(data, "device_id", "Thiết bị", minimum=1)
        device = None
        if device_id is not None:
            device = self.devices.get(device_id)
            if not device:
                raise ValidationError("Thiết bị không tồn tại")
        hostname = clean_str(data, "hostname", "Hostname", max_len=64) or (device["hostname"] if device else None)
        status = clean_choice(data, "status", "Trạng thái", ("allocated", "reserved"), required=False,
                              default="allocated")
        assigned_to = clean_str(data, "assigned_to", "Người/đơn vị sử dụng", max_len=120)
        existing = self.ips.get_by_ip(ip)
        if existing and existing["status"] != "free":
            raise ConflictError(f"Địa chỉ {ip} đã được {'cấp phát' if existing['status'] == 'allocated' else 'đặt trước'}")
        if mac:
            dup = self.ips.get_by_mac(mac, existing["id"] if existing else None)
            if dup:
                raise ConflictError(f"Địa chỉ MAC {mac} đã được dùng cho IP {dup['ip_address']}")
        values = dict(subnet_id=subnet_id, device_id=device_id, mac_address=mac, hostname=hostname,
                      status=status, assigned_to=assigned_to, updated_at=now_str())
        if existing:
            self.ips.update(existing["id"], **values)
            ip_id = existing["id"]
        else:
            ip_id = self.ips.insert(ip_address=ip, **values)
        audit_log("IP_ALLOCATE", "ip", ip_id, f"Cấp phát {ip} trong {subnet['cidr']} cho {hostname or assigned_to or '-'}",
                  self.db, actor)
        self.db.commit()
        return self.ips.get(ip_id)

    def release(self, ip_id, actor):
        row = self.ips.get(ip_id)
        if not row:
            raise NotFoundError("Không tìm thấy địa chỉ IP")
        subnet = self.subnets.get(row["subnet_id"])
        if row["status"] == "free":
            raise ConflictError("Địa chỉ IP này đang ở trạng thái trống")
        if subnet and row["ip_address"] == subnet["gateway"]:
            raise ValidationError("Không thể giải phóng địa chỉ gateway của subnet")
        dev = self.devices.get_by_field("management_ip", row["ip_address"])
        if dev and dev["status"] != "retired":
            raise ConflictError(f"IP đang là IP quản lý của thiết bị {dev['hostname']}, không thể giải phóng")
        self.ips.update(ip_id, status="free", device_id=None, mac_address=None, hostname=None, assigned_to=None,
                        updated_at=now_str())
        audit_log("IP_RELEASE", "ip", ip_id, f"Giải phóng {row['ip_address']}", self.db, actor)
        self.db.commit()
        return self.ips.get(ip_id)

    def utilization(self):
        subnets = self.list_subnets()
        cap = sum(s["capacity"] for s in subnets)
        used = sum(s["used"] for s in subnets)
        return {
            "subnets": [{"id": s["id"], "cidr": s["cidr"], "vlan_number": s["vlan_number"], "vlan_name": s["vlan_name"],
                         "capacity": s["capacity"], "used": s["used"], "free": s["free"],
                         "utilization_pct": s["utilization_pct"]} for s in subnets],
            "total_capacity": cap, "total_used": used, "total_free": cap - used,
            "overall_pct": round(used * 100.0 / cap, 1) if cap else 0.0,
        }
