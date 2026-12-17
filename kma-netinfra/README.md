# KMA-NetInfra — Hệ thống Quản lý Hạ tầng Mạng Học viện Kỹ thuật Mật mã

Dự án phần mềm hoàn chỉnh đi kèm đồ án môn học **Phân tích Thiết kế Hệ thống Thông tin** (Đề tài 27: *Phân tích và thiết kế hệ thống Quản lý hạ tầng mạng của Học viện Kỹ thuật mật mã*).

## 1. Kiến trúc hệ thống (Hướng đối tượng — Phân tầng)
- **Presentation (`app/templates/`, `app/static/`)**: Giao diện Web SPA (HTML5, CSS3, Vanilla JS, SVG Topology & biểu đồ), hoạt động hoàn toàn offline.
- **Controllers (`app/controllers/`)**: `web_controller.py` và `api_controller.py` (RESTful API `/api/*`, trả về JSON).
- **Security (`app/security/auth.py`)**: Băm mật khẩu PBKDF2-SHA256, xác thực phiên, phân quyền theo vai trò RBAC (`@require_roles`), giới hạn đăng nhập sai và ghi nhật ký kiểm toán (`audit_logs`).
- **Services (`app/services/`)**: 7 lớp nghiệp vụ (`AuthService`, `AssetService`, `IpamService`, `MonitoringService`, `IncidentService`, `MaintenanceService`, `BackupService`, `ReportService`).
- **Repositories (`app/models/repositories.py`)**: 16 lớp truy cập dữ liệu SQLite sử dụng truy vấn tham số hóa.
- **Monitoring Engine (`app/engine/poller.py`)**: Luồng nền thu thập telemetry định kỳ và đánh giá ngưỡng cảnh báo tự động.

## 2. Hướng dẫn cài đặt và khởi chạy
Yêu cầu: Python 3.10+ và thư viện `flask`.
```powershell
cd kma-netinfra
pip install -r requirements.txt
python run.py
```
Hoặc nhấp đúp tệp **`run.bat`**, sau đó mở trình duyệt tại: **http://127.0.0.1:5055**

## 3. Tài khoản dùng thử theo 5 vai trò (RBAC)
| Tài khoản | Mật khẩu | Vai trò | Quyền hạn chính |
|---|---|---|---|
| `admin` | `Admin@123` | Quản trị viên (ADMIN) | Toàn quyền hệ thống, quản lý tài khoản & nhật ký kiểm toán |
| `neteng` | `NetEng@123` | Kỹ sư mạng (ENGINEER) | Quản lý thiết bị, Topology, IPAM/VLAN, luật cảnh báo, bảo trì, sao lưu/khôi phục |
| `noc` | `Noc@123` | Vận hành NOC (OPERATOR) | Giám sát, xác nhận/đóng cảnh báo, tạo & xử lý phiếu sự cố, cấp phát IP |
| `leader` | `Leader@123` | Lãnh đạo TT CNTT (LEADER) | Xem tổng quan, sơ đồ mạng, báo cáo SLA, xuất CSV và nhật ký kiểm toán (chỉ đọc) |
| `staff` | `Staff@123` | Cán bộ/Giảng viên (USER) | Gửi phiếu báo cáo sự cố mạng và theo dõi phiếu của bản thân |

## 4. Chạy bộ kiểm thử tự động
```powershell
cd kma-netinfra
python -m unittest discover -s tests -v
```
