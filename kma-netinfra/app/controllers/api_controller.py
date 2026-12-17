"""REST API Controller (/api/*) ánh xạ yêu cầu HTTP sang tầng Services."""
from flask import Blueprint, Response, current_app, g, jsonify, request, session

from ..database import get_db
from ..errors import ServiceError
from ..security.auth import ENGINEERS, OPERATORS, STAFF, load_current_user, login_required, require_roles
from ..services.asset_service import AssetService
from ..services.auth_service import AuthService
from ..services.backup_service import BackupService
from ..services.incident_service import IncidentService
from ..services.ipam_service import IpamService
from ..services.maintenance_service import MaintenanceService
from ..services.monitoring_service import MonitoringService
from ..services.report_service import ReportService

api_bp = Blueprint("api", __name__, url_prefix="/api")


def _body():
    return request.get_json(silent=True) or {}


@api_bp.errorhandler(ServiceError)
def handle_service_error(err):
    return jsonify({"error": err.message}), err.status


# --- Health & Auth ---
@api_bp.route("/health")
def health():
    return jsonify({"status": "ok", "service": "KMA-NetInfra"})


@api_bp.route("/auth/login", methods=["POST"])
def login():
    data = _body()
    svc = AuthService(
        get_db(),
        max_attempts=current_app.config.get("LOGIN_MAX_ATTEMPTS", 5),
        lock_seconds=current_app.config.get("LOGIN_LOCK_SECONDS", 300),
    )
    user = svc.login(data.get("username"), data.get("password"))
    session["user_id"] = user["id"]
    g.user = user
    return jsonify({"user": user})


@api_bp.route("/auth/logout", methods=["POST"])
def logout():
    user = load_current_user()
    if user:
        AuthService(get_db()).log_logout(user)
    session.clear()
    g.user = None
    return jsonify({"ok": True})


@api_bp.route("/auth/me")
@login_required
def me():
    return jsonify({"user": g.user})


@api_bp.route("/auth/change-password", methods=["POST"])
@login_required
def change_password():
    AuthService(get_db()).change_password(g.user, _body())
    return jsonify({"ok": True})


# --- Dashboard ---
@api_bp.route("/dashboard")
@login_required
def dashboard():
    data = ReportService(get_db()).dashboard()
    if g.user["role"] == "USER":
        # Người dùng thường chỉ thấy thống kê tổng quan nhẹ & phiếu của mình
        return jsonify({
            "devices": {"total": data["devices"]["total"], "active": data["devices"]["active"],
                        "down": data["devices"]["down"], "maintenance": data["devices"]["maintenance"]},
            "monitoring": {"uptime_pct": data["monitoring"]["uptime_pct"],
                           "avg_latency_ms": data["monitoring"]["avg_latency_ms"]},
            "my_incidents": IncidentService(get_db()).list_incidents(g.user),
        })
    return jsonify(data)


# --- Locations & Racks ---
@api_bp.route("/locations")
@require_roles(*STAFF)
def list_locations():
    return jsonify({"items": AssetService(get_db()).list_locations()})


@api_bp.route("/racks")
@require_roles(*STAFF)
def list_racks():
    return jsonify({"items": AssetService(get_db()).list_racks()})


# --- Devices & Interfaces ---
@api_bp.route("/devices", methods=["GET"])
@require_roles(*STAFF)
def list_devices():
    svc = AssetService(get_db())
    items = svc.list_devices(
        q=request.args.get("q"),
        device_type=request.args.get("device_type"),
        status=request.args.get("status"),
    )
    return jsonify({"items": items})


@api_bp.route("/devices", methods=["POST"])
@require_roles(*ENGINEERS)
def create_device():
    dev = AssetService(get_db()).create_device(_body(), g.user)
    return jsonify(dev), 201


@api_bp.route("/devices/<int:device_id>", methods=["GET"])
@require_roles(*STAFF)
def get_device(device_id):
    return jsonify(AssetService(get_db()).get_device(device_id))


@api_bp.route("/devices/<int:device_id>", methods=["PUT"])
@require_roles(*ENGINEERS)
def update_device(device_id):
    return jsonify(AssetService(get_db()).update_device(device_id, _body(), g.user))


@api_bp.route("/devices/<int:device_id>", methods=["DELETE"])
@require_roles(*ENGINEERS)
def retire_device(device_id):
    return jsonify(AssetService(get_db()).retire_device(device_id, g.user))


@api_bp.route("/devices/<int:device_id>/interfaces", methods=["GET"])
@require_roles(*STAFF)
def list_interfaces(device_id):
    return jsonify({"items": AssetService(get_db()).list_interfaces(device_id)})


@api_bp.route("/devices/<int:device_id>/interfaces", methods=["POST"])
@require_roles(*ENGINEERS)
def create_interface(device_id):
    return jsonify(AssetService(get_db()).create_interface(device_id, _body(), g.user)), 201


@api_bp.route("/interfaces/<int:iface_id>", methods=["PUT"])
@require_roles(*ENGINEERS)
def update_interface(iface_id):
    return jsonify(AssetService(get_db()).update_interface(iface_id, _body(), g.user))


# --- Topology & Links ---
@api_bp.route("/topology")
@require_roles(*STAFF)
def topology():
    return jsonify(AssetService(get_db()).topology())


@api_bp.route("/links", methods=["POST"])
@require_roles(*ENGINEERS)
def create_link():
    return jsonify(AssetService(get_db()).create_link(_body(), g.user)), 201


@api_bp.route("/links/<int:link_id>", methods=["DELETE"])
@require_roles(*ENGINEERS)
def delete_link(link_id):
    AssetService(get_db()).delete_link(link_id, g.user)
    return jsonify({"ok": True})


# --- IPAM (VLAN, Subnet, IP) ---
@api_bp.route("/vlans", methods=["GET"])
@require_roles(*STAFF)
def list_vlans():
    return jsonify({"items": IpamService(get_db()).list_vlans()})


@api_bp.route("/vlans", methods=["POST"])
@require_roles(*ENGINEERS)
def create_vlan():
    return jsonify(IpamService(get_db()).create_vlan(_body(), g.user)), 201


@api_bp.route("/vlans/<int:vlan_id>", methods=["PUT"])
@require_roles(*ENGINEERS)
def update_vlan(vlan_id):
    return jsonify(IpamService(get_db()).update_vlan(vlan_id, _body(), g.user))


@api_bp.route("/vlans/<int:vlan_id>", methods=["DELETE"])
@require_roles(*ENGINEERS)
def delete_vlan(vlan_id):
    IpamService(get_db()).delete_vlan(vlan_id, g.user)
    return jsonify({"ok": True})


@api_bp.route("/subnets", methods=["GET"])
@require_roles(*STAFF)
def list_subnets():
    return jsonify({"items": IpamService(get_db()).list_subnets()})


@api_bp.route("/subnets", methods=["POST"])
@require_roles(*ENGINEERS)
def create_subnet():
    return jsonify(IpamService(get_db()).create_subnet(_body(), g.user)), 201


@api_bp.route("/subnets/<int:subnet_id>/ips")
@require_roles(*STAFF)
def subnet_ips(subnet_id):
    return jsonify(IpamService(get_db()).subnet_ips(subnet_id))


@api_bp.route("/ipam/next-free/<int:subnet_id>")
@require_roles(*OPERATORS)
def next_free_ip(subnet_id):
    return jsonify(IpamService(get_db()).next_free(subnet_id))


@api_bp.route("/ipam/allocate", methods=["POST"])
@require_roles(*OPERATORS)
def allocate_ip():
    return jsonify(IpamService(get_db()).allocate(_body(), g.user)), 201


@api_bp.route("/ipam/release/<int:ip_id>", methods=["POST"])
@require_roles(*OPERATORS)
def release_ip(ip_id):
    return jsonify(IpamService(get_db()).release(ip_id, g.user))


@api_bp.route("/ipam/utilization")
@require_roles(*STAFF)
def ipam_utilization():
    svc = IpamService(get_db())
    data = svc.utilization()
    data["items"] = svc.list_subnets()
    return jsonify(data)


# --- Monitoring & Alerting ---
@api_bp.route("/monitoring/overview")
@require_roles(*STAFF)
def monitoring_overview():
    return jsonify({"items": MonitoringService(get_db()).overview()})


@api_bp.route("/monitoring/devices/<int:device_id>/metrics")
@require_roles(*STAFF)
def device_metrics(device_id):
    hours = request.args.get("hours", 24, type=int)
    return jsonify(MonitoringService(get_db()).device_metrics(device_id, hours=hours))


@api_bp.route("/monitoring/poll", methods=["POST"])
@require_roles(*OPERATORS)
def poll_now():
    return jsonify(MonitoringService(get_db()).poll_now(g.user))


@api_bp.route("/alert-rules", methods=["GET"])
@require_roles(*STAFF)
def list_alert_rules():
    return jsonify({"items": MonitoringService(get_db()).list_rules()})


@api_bp.route("/alert-rules", methods=["POST"])
@require_roles(*ENGINEERS)
def create_alert_rule():
    return jsonify(MonitoringService(get_db()).create_rule(_body(), g.user)), 201


@api_bp.route("/alert-rules/<int:rule_id>", methods=["PUT"])
@require_roles(*ENGINEERS)
def update_alert_rule(rule_id):
    return jsonify(MonitoringService(get_db()).update_rule(rule_id, _body(), g.user))


@api_bp.route("/alert-rules/<int:rule_id>", methods=["DELETE"])
@require_roles(*ENGINEERS)
def delete_alert_rule(rule_id):
    MonitoringService(get_db()).delete_rule(rule_id, g.user)
    return jsonify({"ok": True})


@api_bp.route("/alerts", methods=["GET"])
@require_roles(*STAFF)
def list_alerts():
    items = MonitoringService(get_db()).list_alerts(
        status=request.args.get("status"),
        severity=request.args.get("severity"),
    )
    return jsonify({"items": items})


@api_bp.route("/alerts/<int:alert_id>/ack", methods=["POST"])
@require_roles(*OPERATORS)
def ack_alert(alert_id):
    return jsonify(MonitoringService(get_db()).acknowledge(alert_id, g.user))


@api_bp.route("/alerts/<int:alert_id>/resolve", methods=["POST"])
@require_roles(*OPERATORS)
def resolve_alert(alert_id):
    return jsonify(MonitoringService(get_db()).resolve(alert_id, g.user))


@api_bp.route("/alerts/<int:alert_id>/create-ticket", methods=["POST"])
@require_roles(*OPERATORS)
def create_ticket_from_alert(alert_id):
    return jsonify(IncidentService(get_db()).create_from_alert(alert_id, g.user)), 201


# --- Incidents ---
@api_bp.route("/incidents", methods=["GET"])
@login_required
def list_incidents():
    return jsonify({"items": IncidentService(get_db()).list_incidents(g.user, status=request.args.get("status"))})


@api_bp.route("/incidents", methods=["POST"])
@login_required
def create_incident():
    if g.user["role"] == "LEADER":
        return jsonify({"error": "Vai trò Lãnh đạo chỉ có quyền xem báo cáo"}), 403
    return jsonify(IncidentService(get_db()).create_incident(_body(), g.user)), 201


@api_bp.route("/incidents/<int:ticket_id>", methods=["GET"])
@login_required
def get_incident(ticket_id):
    return jsonify(IncidentService(get_db()).get_incident(ticket_id, g.user))


@api_bp.route("/incidents/<int:ticket_id>/assign", methods=["POST"])
@require_roles(*ENGINEERS)
def assign_incident(ticket_id):
    return jsonify(IncidentService(get_db()).assign(ticket_id, _body(), g.user))


@api_bp.route("/incidents/<int:ticket_id>/status", methods=["POST"])
@require_roles(*OPERATORS)
def change_incident_status(ticket_id):
    return jsonify(IncidentService(get_db()).change_status(ticket_id, _body(), g.user))


# --- Maintenance ---
@api_bp.route("/maintenance", methods=["GET"])
@require_roles(*STAFF)
def list_maintenance():
    return jsonify({"items": MaintenanceService(get_db()).list_schedules()})


@api_bp.route("/maintenance", methods=["POST"])
@require_roles(*ENGINEERS)
def create_maintenance():
    return jsonify(MaintenanceService(get_db()).create_schedule(_body(), g.user)), 201


@api_bp.route("/maintenance/<int:maint_id>/status", methods=["POST"])
@require_roles(*ENGINEERS)
def change_maintenance_status(maint_id):
    return jsonify(MaintenanceService(get_db()).change_status(maint_id, _body(), g.user))


# --- Config Backups ---
@api_bp.route("/devices/<int:device_id>/backups", methods=["GET"])
@require_roles(*STAFF)
def list_device_backups(device_id):
    return jsonify({"items": BackupService(get_db()).list_for_device(device_id)})


@api_bp.route("/devices/<int:device_id>/backups", methods=["POST"])
@require_roles(*OPERATORS)
def create_device_backup(device_id):
    return jsonify(BackupService(get_db()).create_backup(device_id, _body(), g.user)), 201


@api_bp.route("/backups/<int:backup_id>", methods=["GET"])
@require_roles(*STAFF)
def get_backup(backup_id):
    return jsonify(BackupService(get_db()).get_backup(backup_id))


@api_bp.route("/backups/diff", methods=["GET"])
@require_roles(*STAFF)
def diff_backups():
    a = request.args.get("a", type=int)
    b = request.args.get("b", type=int)
    return jsonify(BackupService(get_db()).diff_backups(a, b))


@api_bp.route("/backups/<int:backup_id>/restore", methods=["POST"])
@require_roles(*ENGINEERS)
def restore_backup(backup_id):
    return jsonify(BackupService(get_db()).restore_backup(backup_id, g.user)), 201


# --- Reports & Export ---
@api_bp.route("/reports/summary")
@require_roles(*STAFF)
def report_summary():
    return jsonify(ReportService(get_db()).summary_report())


@api_bp.route("/reports/sla")
@require_roles(*STAFF)
def report_sla():
    days = request.args.get("days", 30, type=int)
    return jsonify(ReportService(get_db()).sla_report(days=days))


@api_bp.route("/reports/export/<kind>.csv")
@require_roles(*STAFF)
def export_csv(kind):
    if kind == "audit" and g.user["role"] not in ("ADMIN", "LEADER"):
        return jsonify({"error": "Chỉ Quản trị viên và Lãnh đạo mới được xuất nhật ký kiểm toán"}), 403
    csv_text = ReportService(get_db()).export_csv(kind)
    return Response(
        csv_text.encode("utf-8"),
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="kma_{kind}.csv"'},
    )


# --- Users & Audit ---
@api_bp.route("/users/assignable", methods=["GET"])
@require_roles(*OPERATORS)
def list_assignable_users():
    return jsonify({"items": AuthService(get_db()).list_assignable()})


@api_bp.route("/users", methods=["GET"])
@require_roles("ADMIN")
def list_users():
    return jsonify({"items": AuthService(get_db()).list_users()})


@api_bp.route("/users", methods=["POST"])
@require_roles("ADMIN")
def create_user():
    return jsonify(AuthService(get_db()).create_user(_body(), g.user)), 201


@api_bp.route("/users/<int:user_id>", methods=["PUT"])
@require_roles("ADMIN")
def update_user(user_id):
    return jsonify(AuthService(get_db()).update_user(user_id, _body(), g.user))


@api_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@require_roles("ADMIN")
def toggle_user(user_id):
    return jsonify(AuthService(get_db()).toggle_user(user_id, g.user))


@api_bp.route("/users/<int:user_id>/reset-password", methods=["POST"])
@require_roles("ADMIN")
def reset_password(user_id):
    AuthService(get_db()).reset_password(user_id, _body(), g.user)
    return jsonify({"ok": True})


@api_bp.route("/audit-logs", methods=["GET"])
@require_roles("ADMIN", "LEADER")
def audit_logs():
    items = AuthService(get_db()).audit_logs(
        limit=request.args.get("limit", 200, type=int),
        username=request.args.get("user"),
        action=request.args.get("action"),
    )
    return jsonify({"items": items})
