# PTTK-HT — Đề tài 27: Hệ thống Quản lý Hạ tầng Mạng Học viện Kỹ thuật Mật mã (`KMA-NetInfra`)

Kho lưu trữ toàn bộ **tài liệu Phân tích & Thiết kế Hệ thống Thông tin (OOAD + UML 2.5)**, **biểu đồ PlantUML** và **phần mềm hoàn chỉnh KMA-NetInfra** cho Đề tài 27: *Phân tích và thiết kế hệ thống Quản lý hạ tầng mạng của Học viện Kỹ thuật mật mã*.

---

## 1. Cấu trúc thư mục

```text
PTTK-HT/
├── Bao_cao_Do_an_PTTK_HTTT_De_tai_27_KMA_NetInfra_Final.docx  # Báo cáo đồ án hoàn chỉnh (Word, Times New Roman 13pt, 78 trang)
├── Bao_cao_Do_an_PTTK_HTTT_De_tai_27_KMA_NetInfra_Final.pdf   # Báo cáo đồ án hoàn chỉnh (PDF, đã cập nhật Mục lục/DM Hình/DM Bảng)
├── Yêu cầu Đồ án môn học_ThayCong.pdf                    # Đề bài & yêu cầu môn học
├── kma-netinfra/                                         # Mã nguồn phần mềm KMA-NetInfra (Flask + SQLite + Web SPA)
│   ├── app/                                              # Kiến trúc phân tầng (Controllers, Security, Services, Models, Engine, Static/Templates)
│   ├── database/                                         # schema.sql (16 bảng) & seed_kma.py (dữ liệu mẫu KMA)
│   ├── tests/                                            # 24 ca kiểm thử tự động (unittest)
│   ├── run.py                                            # Điểm khởi chạy ứng dụng
│   ├── run.bat                                           # Khởi chạy nhanh 1 chạm trên Windows (tự cài Flask nếu thiếu)
│   └── requirements.txt                                  # Thư viện Python cần thiết
├── diagrams/                                             # 21 mã nguồn PlantUML (.puml), ảnh UML (.png) & ảnh giao diện
└── report/                                               # Mã nguồn Python sinh báo cáo Word tự động
```

---

## 2. Hướng dẫn tải về và chạy ngay (Clone & Run)

**Yêu cầu môi trường:** Python 3.10 trở lên (không cần cài đặt CSDL ngoài vì dùng SQLite tích hợp sẵn, giao diện hoạt động 100% offline).

### Bước 1: Clone dự án
```bash
git clone https://github.com/thanhan2710/PTTK-HT.git
cd PTTK-HT/kma-netinfra
```

### Bước 2: Cài thư viện và khởi chạy
- **Trên Windows (nhanh nhất):** Nhấp đúp tệp `kma-netinfra\run.bat` (tự động cài `flask` nếu máy chưa có và khởi chạy server).
- **Hoặc chạy bằng dòng lệnh (Windows / Linux / macOS):**
```bash
pip install -r requirements.txt
python run.py
```

### Bước 3: Truy cập trình duyệt
Mở trình duyệt và truy cập: **`http://127.0.0.1:5055`**

> Lần chạy đầu tiên, hệ thống sẽ **tự động tạo cơ sở dữ liệu** `kma-netinfra/data/kma_netinfra.db` và nạp sẵn bộ dữ liệu mẫu mô phỏng hạ tầng mạng Học viện Kỹ thuật Mật mã (5 khu vực, 6 tủ rack, 20 thiết bị 5 tầng, 22 liên kết Topology, 8 VLAN, 8 Subnet, 65+ IP, lịch sử telemetry 24h, cảnh báo, sự cố, lịch bảo trì và bản sao lưu cấu hình kèm SHA-256).

---

## 3. Tài khoản dùng thử theo 5 vai trò (RBAC)

| Tài khoản | Mật khẩu | Vai trò | Phạm vi chức năng |
|---|---|---|---|
| `admin` | `Admin@123` | Quản trị viên (`ADMIN`) | Toàn quyền hệ thống, quản lý tài khoản & Nhật ký kiểm toán |
| `neteng` | `NetEng@123` | Kỹ sư mạng (`ENGINEER`) | Thiết bị, Topology, IPAM/VLAN, Luật cảnh báo, Sự cố, Bảo trì, Sao lưu/Khôi phục |
| `noc` | `Noc@123` | Vận hành NOC (`OPERATOR`) | Giám sát, Xác nhận/Đóng/Leo thang cảnh báo, Xử lý sự cố, Cấp phát IP |
| `leader` | `Leader@123` | Lãnh đạo TT CNTT (`LEADER`) | Chỉ đọc toàn hệ thống, Báo cáo SLA, xuất CSV & Nhật ký kiểm toán |
| `staff` | `Staff@123` | Cán bộ / Giảng viên (`USER`) | Báo cáo sự cố mạng và theo dõi phiếu sự cố của bản thân |

---

## 4. Chạy bộ kiểm thử tự động (24 ca kiểm thử)

```bash
cd kma-netinfra
python -m unittest discover -s tests -v
```
Kết quả kỳ vọng: **`Ran 24 tests ... OK`** (100% pass).
