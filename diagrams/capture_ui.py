"""Chụp ảnh màn hình thực tế từ hệ thống KMA-NetInfra đang chạy bằng Chrome Headless."""
import http.server
import json
import os
import subprocess
import sys
import threading
import time
import urllib.request
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(ROOT, "screenshots")
os.makedirs(SHOTS, exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
APP_DIR = os.path.abspath(os.path.join(ROOT, "..", "kma-netinfra"))
BACKEND_URL = "http://127.0.0.1:5055"
PROXY_PORT = 5056


def wait_backend():
    for _ in range(40):
        try:
            with urllib.request.urlopen(f"{BACKEND_URL}/api/health", timeout=2) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.4)
    return False


def get_cookie(username, password):
    req = urllib.request.Request(
        f"{BACKEND_URL}/api/auth/login",
        data=json.dumps({"username": username, "password": password}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=5) as r:
        cookie = r.headers.get("Set-Cookie", "")
        return cookie.split(";")[0]


def get_admin_cookie():
    return get_cookie("admin", "Admin@123")


def start_auth_proxy(cookie_header):
    class ProxyHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def do_GET(self):
            url = BACKEND_URL + self.path
            req = urllib.request.Request(url, headers={"Cookie": cookie_header})
            try:
                with urllib.request.urlopen(req, timeout=10) as resp:
                    body = resp.read()
                    self.send_response(resp.status)
                    ct = resp.headers.get("Content-Type", "application/octet-stream")
                    self.send_header("Content-Type", ct)
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
            except urllib.error.HTTPError as e:
                body = e.read()
                self.send_response(e.code)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(body)

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PROXY_PORT), ProxyHandler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv


def snap(url, out_name, size="1440,900"):
    out_path = os.path.join(SHOTS, out_name)
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        f"--window-size={size}",
        "--virtual-time-budget=3500",
        f"--screenshot={out_path}",
        url,
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
    sz = os.path.getsize(out_path) if os.path.exists(out_path) else 0
    print(f"SNAP {out_name}: {sz} bytes")


def render_test_terminal_png():
    txt_path = os.path.join(APP_DIR, "tests", "last_test_run.txt")
    if not os.path.exists(txt_path):
        return
    raw_bytes = open(txt_path, "rb").read()
    enc = "utf-16" if raw_bytes.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8"
    raw = raw_bytes.decode(enc, errors="replace").splitlines()
    lines = ["$ cd kma-netinfra", "$ python -m unittest discover -s tests -v", ""]
    for ln in raw:
        s = ln.strip()
        if s.startswith("test_") or s.endswith("... ok") or s.startswith("Ran ") or s in ("OK", "FAILED") or s.startswith("---"):
            lines.append(s[:118])
    W, line_h = 1120, 21
    H = max(420, 48 + len(lines) * line_h + 24)
    img = Image.new("RGB", (W, H), (18, 24, 38))
    draw = ImageDraw.Draw(img)
    # Thanh tiêu đề terminal
    draw.rectangle([0, 0, W, 34], fill=(30, 41, 59))
    for i, col in enumerate([(239, 68, 68), (245, 158, 11), (34, 197, 94)]):
        draw.ellipse([14 + i * 20, 11, 26 + i * 20, 23], fill=col)
    try:
        font = ImageFont.truetype("consola.ttf", 14)
        font_b = ImageFont.truetype("consolab.ttf", 14)
    except Exception:
        font = ImageFont.load_default()
        font_b = font
    draw.text((88, 9), "PowerShell — KMA-NetInfra Automated Test Suite (unittest)", fill=(203, 213, 225), font=font_b)
    y = 46
    for ln in lines:
        col = (226, 232, 240)
        if ln.startswith("$"):
            col = (96, 165, 250)
        elif ln.strip() == "OK" or ln.endswith("... ok"):
            col = (74, 222, 128)
        elif ln.startswith("Ran "):
            col = (250, 204, 21)
        draw.text((18, y), ln, fill=col, font=font)
        y += line_h
    out = os.path.join(SHOTS, "ui_10_test_results.png")
    img.save(out)
    print(f"SNAP ui_10_test_results.png: {os.path.getsize(out)} bytes")


def main():
    env = os.environ.copy()
    env["KMA_PORT"] = "5055"
    proc = subprocess.Popen(
        [sys.executable, "run.py"],
        cwd=APP_DIR,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    proxy = None
    try:
        if not wait_backend():
            print("ERROR: Backend did not start")
            sys.exit(1)
        # 1. Login screen (chưa đăng nhập -> truy cập thẳng backend)
        snap(f"{BACKEND_URL}/#/login", "ui_01_login.png", "1280,800")

        # 2. Authenticated screens qua proxy
        cookie = get_admin_cookie()
        proxy = start_auth_proxy(cookie)
        base = f"http://127.0.0.1:{PROXY_PORT}"
        screens = [
            ("ui_02_dashboard.png", f"{base}/#/dashboard", "1440,920"),
            ("ui_03_topology.png", f"{base}/#/topology", "1440,860"),
            ("ui_04_devices.png", f"{base}/#/devices", "1440,900"),
            ("ui_05_ipam.png", f"{base}/#/ipam", "1440,940"),
            ("ui_06_monitoring_alerts.png", f"{base}/#/monitoring", "1440,940"),
            ("ui_07_incidents_maintenance.png", f"{base}/#/incidents", "1440,860"),
            ("ui_08_backups_diff.png", f"{base}/#/backups", "1440,960"),
            ("ui_09_reports_audit.png", f"{base}/#/reports", "1440,900"),
            ("ui_11_maintenance.png", f"{base}/#/maintenance", "1440,860"),
            ("ui_12_users_rbac.png", f"{base}/#/users", "1440,860"),
            ("ui_13_audit_log.png", f"{base}/#/audit", "1440,900"),
        ]
        for fname, url, sz in screens:
            snap(url, fname, sz)

        # 3. Staff role view (chứng minh RBAC trực quan)
        proxy.shutdown()
        staff_cookie = get_cookie("staff", "Staff@123")
        proxy = start_auth_proxy(staff_cookie)
        snap(f"{base}/#/dashboard", "ui_14_staff_view.png", "1440,820")

        render_test_terminal_png()
    finally:
        if proxy:
            proxy.shutdown()
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    main()
