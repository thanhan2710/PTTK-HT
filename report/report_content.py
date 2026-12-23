"""Nội dung có cấu trúc (bảng biểu, đặc tả Use Case, lược đồ CSDL, thực nghiệm, tài liệu tham khảo) cho báo cáo KMA-NetInfra."""

ABBREVIATIONS = [
    ("API", "Application Programming Interface", "Giao diện lập trình ứng dụng trao đổi dữ liệu"),
    ("BCE", "Boundary – Control – Entity", "Mô hình phân tích lớp Biên, Điều khiển, Thực thể"),
    ("CIDR", "Classless Inter-Domain Routing", "Ký pháp định tuyến liên miền không phân lớp (vd: /24)"),
    ("CSDL", "Cơ sở dữ liệu", "Hệ thống lưu trữ dữ liệu quan hệ 16 bảng của KMA-NetInfra"),
    ("CSV", "Comma-Separated Values", "Tệp văn bản phân tách bằng dấu phẩy phục vụ xuất báo cáo"),
    ("DAL", "Data Access Layer", "Tầng truy cập dữ liệu (16 lớp Repository)"),
    ("ERD", "Entity Relationship Diagram", "Biểu đồ thực thể liên kết thiết kế CSDL"),
    ("HTML/CSS/JS", "HyperText Markup Language / Cascading Style Sheets / JavaScript", "Bộ công nghệ xây dựng giao diện Web SPA"),
    ("HTTP/REST", "HyperText Transfer Protocol / Representational State Transfer", "Giao thức và kiến trúc API giữa trình duyệt và máy chủ"),
    ("ICMP/SNMP", "Internet Control Message Protocol / Simple Network Management Protocol", "Giao thức kiểm tra kết nối và giám sát thiết bị mạng"),
    ("IPAM", "IP Address Management", "Quản lý quy hoạch địa chỉ IP và dải mạng Subnet"),
    ("KMA", "Academy of Cryptography Techniques", "Học viện Kỹ thuật Mật mã"),
    ("MTTR", "Mean Time To Repair", "Thời gian trung bình để khắc phục sự cố hạ tầng"),
    ("NOC", "Network Operations Center", "Trung tâm Điều hành và Giám sát mạng"),
    ("OOAD", "Object-Oriented Analysis and Design", "Phân tích và thiết kế hướng đối tượng"),
    ("PBKDF2", "Password-Based Key Derivation Function 2", "Thuật toán băm mật khẩu an toàn có muối (salt)"),
    ("RBAC", "Role-Based Access Control", "Kiểm soát truy cập dựa trên 5 vai trò người dùng"),
    ("SHA-256", "Secure Hash Algorithm 256-bit", "Hàm băm mật mã kiểm tra toàn vẹn bản sao lưu cấu hình"),
    ("SLA", "Service Level Agreement", "Cam kết chất lượng dịch vụ và tỷ lệ sẵn sàng thiết bị"),
    ("SPA", "Single-Page Application", "Ứng dụng web đơn trang phản hồi nhanh"),
    ("UML", "Unified Modeling Language", "Ngôn ngữ mô hình hóa thống nhất dùng trong báo cáo"),
    ("VLAN", "Virtual Local Area Network", "Mạng cục bộ ảo phân đoạn hạ tầng Học viện"),
]

GLOSSARY = [
    ("Hạ tầng mạng (Network Infrastructure)", "Tập hợp các thiết bị phần cứng (Router, Firewall, Switch, Access Point, Server), đường truyền cáp quang/đồng và cấu hình logic (VLAN, Subnet, định tuyến) phục vụ kết nối thông tin tại Học viện."),
    ("Thiết bị mạng (Network Device)", "Thực thể phần cứng có địa chỉ IP quản lý, mã tài sản, vị trí tủ rack và các cổng giao diện tham gia chuyển mạch, định tuyến hoặc cung cấp dịch vụ."),
    ("Sơ đồ Topology", "Biểu diễn trực quan cấu trúc kết nối phân tầng (Biên – Tường lửa – Lõi – Phân phối – Truy cập) giữa các thiết bị mạng kèm trạng thái hoạt động thời gian thực."),
    ("IPAM (Quản lý địa chỉ IP)", "Nghiệp vụ quy hoạch không gian địa chỉ IPv4 theo VLAN/Subnet, theo dõi tỷ lệ sử dụng, cấp phát và thu hồi IP nhằm tránh xung đột địa chỉ."),
    ("Telemetry", "Các chỉ số đo lường hiệu năng thu thập định kỳ từ thiết bị: tải CPU (%), RAM (%), độ trễ (ms), tỷ lệ mất gói (%) và lưu lượng băng thông (Mbps)."),
    ("Cảnh báo (Alert)", "Sự kiện bất thường do hệ thống tự động sinh ra khi một chỉ số telemetry vượt ngưỡng quy định trong Luật cảnh báo (Alert Rule)."),
    ("Phiếu sự cố (Incident Ticket)", "Hồ sơ theo dõi quá trình tiếp nhận, phân công, xử lý và đóng một sự cố hạ tầng mạng theo vòng đời chuẩn hóa."),
    ("Bản sao lưu cấu hình (Config Backup)", "Ảnh chụp tệp cấu hình đang chạy (running-config) của thiết bị tại một thời điểm, gắn mã băm SHA-256 để kiểm tra toàn vẹn và hỗ trợ so sánh/khôi phục."),
    ("Nhật ký kiểm toán (Audit Log)", "Lịch sử không thể chối bỏ ghi lại ai đã thực hiện thao tác nào, trên đối tượng nào, vào lúc nào và từ địa chỉ IP nào."),
]

# Thiết kế 4 cột rộng (3.0, 4.9, 3.8, 4.3 cm) để ở cỡ chữ 13pt KHÔNG ngắt từ giữa chừng,
# đồng thời giữ đủ 5 tiêu chí bắt buộc: nhu cầu nghiệp vụ, dịch vụ, môi trường, ưu điểm, hạn chế.
SIMILAR_SYSTEMS = [
    (
        "Zabbix\n(Mã nguồn mở)",
        "• Nghiệp vụ: Giám sát hiệu năng máy chủ, thiết bị mạng và cảnh báo ngưỡng quy mô lớn.\n"
        "• Dịch vụ: Thu thập SNMP, ICMP, Agent; vẽ đồ thị và gửi cảnh báo Email/Telegram.\n"
        "• Môi trường: Linux, MySQL/PostgreSQL, Web PHP.",
        "Miễn phí, năng lực giám sát mạnh, hỗ trợ đa giao thức chuẩn công nghiệp.",
        "Thiếu quản lý tài sản IPAM/VLAN chuyên sâu, chưa tích hợp phiếu sự cố và sao lưu cấu hình; cấu hình ban đầu phức tạp.",
    ),
    (
        "NetBox\n(Mã nguồn mở)",
        "• Nghiệp vụ: Quản lý tài sản trung tâm dữ liệu (DCIM) và không gian IP/VLAN (IPAM).\n"
        "• Dịch vụ: Quản lý tủ rack, thiết bị, cổng, dây nối, VLAN, Subnet và địa chỉ IP.\n"
        "• Môi trường: Python/Django, PostgreSQL, Redis.",
        "Mô hình dữ liệu DCIM/IPAM rất chuẩn mực, trực quan và dễ tra cứu.",
        "Chỉ đóng vai trò kho dữ liệu tĩnh (Source of Truth), không giám sát telemetry thời gian thực, không cảnh báo hay quản lý sự cố.",
    ),
    (
        "SolarWinds NPM\n(Thương mại)",
        "• Nghiệp vụ: Giám sát hạ tầng mạng doanh nghiệp toàn diện và vẽ sơ đồ tự động.\n"
        "• Dịch vụ: Giám sát hiệu năng, phân tích NetFlow, cảnh báo thông minh và báo cáo SLA.\n"
        "• Môi trường: Windows Server, MS SQL Server.",
        "Giao diện chuyên nghiệp, giàu tính năng tự động hóa, triển khai nhanh.",
        "Chi phí bản quyền rất cao, vượt ngân sách cơ sở đào tạo; cần kiểm soát chặt an ninh chuỗi cung ứng phần mềm.",
    ),
    (
        "PRTG Monitor\n(Thương mại)",
        "• Nghiệp vụ: Giám sát mạng, băng thông và dịch vụ dựa trên cảm biến (sensor).\n"
        "• Dịch vụ: Hơn 250 loại sensor (Ping, SNMP, WMI, HTTP) và bảng điều khiển trực quan.\n"
        "• Môi trường: Windows Server, Web & Desktop.",
        "Dễ cài đặt, giao diện thân thiện, phù hợp đội ngũ vận hành quy mô nhỏ.",
        "Bản miễn phí giới hạn 100 sensor; thiếu quản lý IPAM chi tiết, thiếu sao lưu và so sánh diff cấu hình thiết bị.",
    ),
    (
        "LibreNMS\n(Mã nguồn mở)",
        "• Nghiệp vụ: Tự động phát hiện và giám sát thiết bị mạng đa hãng qua SNMP.\n"
        "• Dịch vụ: Auto-discovery, đồ thị lưu lượng cổng, cảnh báo, tích hợp Oxidized sao lưu.\n"
        "• Môi trường: Linux, PHP, MariaDB, RRDtool.",
        "Hỗ trợ đa hãng thiết bị (Cisco, Fortinet, Aruba...), cộng đồng rộng lớn.",
        "Phải cài ghép nhiều công cụ rời (Oxidized cho backup, phần mềm riêng cho IPAM và phiếu sự cố), vận hành phân mảnh.",
    ),
]

USE_CASES = [
    {
        "name": "UC01 — Đăng nhập, xác thực và phân quyền (RBAC)",
        "actor": "Tất cả người dùng (Quản trị viên, Kỹ sư mạng, Nhân viên NOC, Lãnh đạo, Cán bộ/GV)",
        "brief": "Cho phép người dùng đăng nhập vào hệ thống bằng tài khoản được cấp, xác thực mật khẩu băm PBKDF2-SHA256 và nạp giao diện tương ứng với vai trò.",
        "pre": "• Người dùng đã có tài khoản đang hoạt động (is_active = 1).\n• Trình duyệt truy cập đúng địa chỉ hệ thống KMA-NetInfra.",
        "basic": "1. Người dùng mở trang đăng nhập, nhập tên đăng nhập và mật khẩu.\n2. Hệ thống kiểm tra trạng thái khóa tạm thời của tài khoản.\n3. Hệ thống đối chiếu mật khẩu với mã băm PBKDF2-SHA256 trong bảng users.\n4. Xác thực thành công: hệ thống tạo phiên (HttpOnly Session Cookie), cập nhật last_login, ghi nhật ký LOGIN_SUCCESS.\n5. Chuyển hướng người dùng sang trang Tổng quan NOC với thanh điều hướng đã lọc theo vai trò.",
        "alt": "2a (Sai quá 5 lần trong 5 phút): Hệ thống tạm khóa đăng nhập 5 phút, ghi LOGIN_BLOCKED và trả lỗi 429.\n3a (Sai tên đăng nhập hoặc mật khẩu): Hệ thống ghi LOGIN_FAILED và trả lỗi 401.\n3b (Tài khoản đã bị khóa): Hệ thống từ chối truy cập và thông báo liên hệ Quản trị viên.",
        "post": "• Phiên làm việc hợp lệ được thiết lập và lưu nhật ký đăng nhập.\n• Mọi yêu cầu API tiếp theo đều được kiểm tra quyền theo vai trò RBAC.",
        "special": "• Mật khẩu không bao giờ lưu dạng văn bản rõ (plaintext).\n• Cookie phiên bật thuộc tính HttpOnly và SameSite=Lax.",
    },
    {
        "name": "UC02 — Quản lý tài khoản người dùng",
        "actor": "Quản trị viên hệ thống (ADMIN)",
        "brief": "Cho phép Quản trị viên xem danh sách, tạo mới, cập nhật vai trò, khóa/mở khóa và đặt lại mật khẩu tài khoản người dùng.",
        "pre": "• Người dùng đã đăng nhập thành công với vai trò ADMIN.",
        "basic": "1. Quản trị viên mở mục 'Người dùng & RBAC'.\n2. Chọn '+ Thêm người dùng', nhập username, mật khẩu, họ tên, vai trò, email và đơn vị.\n3. Hệ thống kiểm tra hợp lệ (mật khẩu ≥ 8 ký tự gồm chữ và số, username không trùng).\n4. Băm mật khẩu bằng PBKDF2-SHA256, lưu bản ghi vào bảng users và ghi nhật ký USER_CREATE.\n5. Hiển thị tài khoản mới ngay trên bảng danh sách.",
        "alt": "3a (Trùng username): Hệ thống từ chối với mã lỗi 409 và yêu cầu chọn tên khác.\n2a (Khóa/Mở khóa tài khoản): Quản trị viên nhấn nút Khóa/Mở khóa, hệ thống đảo cờ is_active và ghi nhật ký.",
        "post": "• Danh sách tài khoản và phân quyền được cập nhật nhất quán trong CSDL.\n• Mọi thay đổi tài khoản đều lưu vết trong bảng audit_logs.",
        "special": "• Chỉ vai trò ADMIN được gọi nhóm API /api/users/*.\n• Không cho phép tự khóa tài khoản ADMIN đang đăng nhập.",
    },
    {
        "name": "UC03 — Quản lý thiết bị mạng",
        "actor": "Kỹ sư mạng (ENGINEER), Quản trị viên (ADMIN)",
        "brief": "Cho phép thêm mới, tìm kiếm, lọc, cập nhật thông số và ngừng sử dụng (xóa mềm) thiết bị hạ tầng mạng.",
        "pre": "• Người dùng đăng nhập với vai trò ENGINEER hoặc ADMIN.\n• Các vị trí (Location) và tủ rack tương ứng đã được khai báo.",
        "basic": "1. Kỹ sư mạng mở mục 'Thiết bị mạng', nhấn '+ Thêm thiết bị'.\n2. Nhập hostname, mã tài sản (asset_tag), chủng loại, hãng, model, IP quản lý, tủ rack và mức quan trọng.\n3. Hệ thống kiểm tra cú pháp IPv4, tính duy nhất của hostname, asset_tag và management_ip.\n4. Hệ thống lưu thiết bị mới vào bảng devices và ghi nhật ký DEVICE_CREATE.\n5. Hiển thị thiết bị mới trong danh mục và tự động đưa vào danh sách giám sát.",
        "alt": "3a (Trùng hostname, asset_tag hoặc IP quản lý): Hệ thống từ chối với mã lỗi 409.\n1a (Ngừng sử dụng thiết bị): Kỹ sư chọn 'Ngừng', hệ thống chuyển trạng thái sang 'retired' (xóa mềm) để giữ nguyên lịch sử sự cố và kiểm toán.",
        "post": "• Dữ liệu thiết bị được lưu nhất quán, sẵn sàng cho Topology, Giám sát và Sao lưu cấu hình.",
        "special": "• Hỗ trợ tìm kiếm tức thời theo hostname/IP/model và lọc nhanh theo trạng thái.",
    },
    {
        "name": "UC04 — Quản lý giao diện (Interface) và liên kết mạng",
        "actor": "Kỹ sư mạng (ENGINEER)",
        "brief": "Cho phép khai báo các cổng kết nối (Interface) trên thiết bị và thiết lập liên kết vật lý/logic (Network Link) giữa hai thiết bị.",
        "pre": "• Các thiết bị mạng nguồn và đích liên quan đã tồn tại trong hệ thống.",
        "basic": "1. Kỹ sư mở chi tiết thiết bị, khai báo cổng giao diện (tên cổng, tốc độ Mbps, địa chỉ MAC/IP, VLAN, trạng thái).\n2. Khai báo liên kết giữa thiết bị nguồn và thiết bị đích (loại cáp quang/đồng/logic, băng thông).\n3. Hệ thống kiểm tra thiết bị nguồn khác thiết bị đích và tên cổng không trùng trên cùng thiết bị.\n4. Lưu bản ghi vào bảng interfaces hoặc network_links và ghi nhật ký kiểm toán.",
        "alt": "3a (Liên kết tự trỏ vào chính mình hoặc trùng tên cổng): Hệ thống từ chối và trả lỗi 400/409.",
        "post": "• Dữ liệu cổng và liên kết được cập nhật, phản ánh trực tiếp lên sơ đồ Topology.",
        "special": "• Ràng buộc CHECK (source_device_id <> target_device_id) được thực thi đồng thời ở tầng Service và CSDL.",
    },
    {
        "name": "UC05 — Xem sơ đồ Topology hạ tầng mạng",
        "actor": "Kỹ sư mạng, Nhân viên NOC, Lãnh đạo TT CNTT, Quản trị viên",
        "brief": "Hiển thị trực quan cấu trúc kết nối phân tầng (Router – Firewall – Core – Distribution – Access/Server) và trạng thái từng thiết bị/đường truyền.",
        "pre": "• Người dùng đã đăng nhập với vai trò thuộc nhóm STAFF (ADMIN, ENGINEER, OPERATOR, LEADER).",
        "basic": "1. Người dùng chọn mục 'Sơ đồ Topology'.\n2. Giao diện gọi API GET /api/topology lấy danh sách nút thiết bị và cạnh liên kết.\n3. Hệ thống tự động bố trí 5 tầng mạng trên khung vẽ SVG, tô màu nút và đường truyền theo trạng thái (xanh: hoạt động, vàng: bảo trì/suy hao, đỏ: mất kết nối).\n4. Người dùng nhấp vào một thiết bị bất kỳ để mở hộp thoại xem thông số chi tiết và danh sách cổng.",
        "alt": "3a (Chưa có liên kết nào được khai báo): Hệ thống vẫn hiển thị các nút thiết bị theo tầng kèm thông báo chưa có đường nối.",
        "post": "• Người vận hành nắm bắt nhanh vị trí sự cố và phạm vi ảnh hưởng trên toàn khuôn viên Học viện.",
        "special": "• Sơ đồ SVG dựng trực tiếp tại trình duyệt, hoạt động 100% offline không phụ thuộc CDN bên ngoài.",
    },
    {
        "name": "UC06 — Quản lý VLAN và dải mạng Subnet",
        "actor": "Kỹ sư mạng (ENGINEER), Quản trị viên (ADMIN)",
        "brief": "Cho phép tạo, chỉnh sửa danh mục VLAN phân đoạn mạng và khai báo các dải địa chỉ Subnet (CIDR) gắn với từng VLAN.",
        "pre": "• Người dùng đăng nhập với vai trò ENGINEER hoặc ADMIN.",
        "basic": "1. Kỹ sư mở mục 'IPAM & VLAN', tạo mới VLAN (số hiệu 1–4094, tên, đơn vị quản lý).\n2. Tạo Subnet mới bằng cách nhập dải CIDR (vd: 10.10.80.0/24), gateway, VLAN và vị trí.\n3. Hệ thống kiểm tra cú pháp CIDR bằng mô-đun ipaddress, xác minh gateway thuộc subnet và không chồng lấn với các subnet đã có.\n4. Lưu vào bảng vlans/subnets, ghi nhật ký kiểm toán và cập nhật tỷ lệ sử dụng IP.",
        "alt": "1a (Số VLAN trùng hoặc ngoài miền 1–4094): Hệ thống báo lỗi 400/409.\n3a (CIDR chồng lấn với subnet hiện có): Hệ thống từ chối với mã lỗi 409.",
        "post": "• Không gian địa chỉ IP của Học viện được quy hoạch khoa học, không xung đột dải mạng.",
        "special": "• Tự động tính sức chứa tối đa (capacity) và phần trăm sử dụng cho từng subnet.",
    },
    {
        "name": "UC07 — Cấp phát và thu hồi địa chỉ IP",
        "actor": "Kỹ sư mạng (ENGINEER), Nhân viên NOC (OPERATOR)",
        "brief": "Cấp phát địa chỉ IP hợp lệ (tự động gợi ý IP trống kế tiếp hoặc chỉ định cụ thể) cho máy trạm/thiết bị và thu hồi khi ngừng sử dụng.",
        "pre": "• Subnet mục tiêu đã được khai báo và còn địa chỉ IP khả dụng.",
        "basic": "1. Người dùng chọn một Subnet trên màn hình IPAM & VLAN để mở bản đồ lưới IP.\n2. Nhấn '+ Cấp phát IP'; hệ thống gọi /api/ipam/next-free để gợi ý IP trống đầu tiên.\n3. Người dùng nhập hostname, MAC, đơn vị sử dụng và xác nhận.\n4. Hệ thống kiểm tra IP thuộc subnet, không phải địa chỉ network/broadcast/gateway và chưa bị cấp phát.\n5. Lưu trạng thái 'allocated' vào bảng ip_addresses, ghi nhật ký IP_ALLOCATE và cập nhật lưới IP.",
        "alt": "4a (IP ngoài subnet hoặc trùng gateway): Hệ thống trả lỗi 400.\n4b (IP đã được cấp phát trước đó): Hệ thống từ chối với mã lỗi 409.\n1a (Thu hồi IP): Người dùng nhấp vào ô IP đang cấp và xác nhận thu hồi, hệ thống chuyển trạng thái về 'free'.",
        "post": "• Trạng thái sử dụng địa chỉ IP được đồng bộ chính xác trên toàn hệ thống.",
        "special": "• Không cho phép thu hồi IP đang là địa chỉ quản lý (management_ip) của thiết bị đang hoạt động.",
    },
    {
        "name": "UC08 — Giám sát hiệu năng thiết bị thời gian thực",
        "actor": "Nhân viên NOC (OPERATOR), Kỹ sư mạng (ENGINEER), Hệ thống nền (Poller)",
        "brief": "Thu thập định kỳ (30 giây/lần) hoặc theo yêu cầu các chỉ số CPU, RAM, độ trễ, mất gói, băng thông và hiển thị biểu đồ lịch sử 24 giờ.",
        "pre": "• Các thiết bị mạng đang ở trạng thái hoạt động (không thuộc trạng thái maintenance/retired).",
        "basic": "1. Luồng nền MonitoringPoller (hoặc người dùng nhấn 'Thu thập telemetry ngay') gọi MonitoringService.collect_all().\n2. Hệ thống lấy mẫu chỉ số của từng thiết bị khả dụng và lưu vào bảng monitoring_metrics.\n3. Màn hình 'Giám sát & Cảnh báo' hiển thị bảng thông số mới nhất kèm thanh tiến trình màu theo mức tải.\n4. Người dùng mở chi tiết thiết bị để xem biểu đồ lịch sử CPU 24 giờ gần nhất.",
        "alt": "2a (Thiết bị đang ở trạng thái bảo trì): Bộ thu thập bỏ qua để không phát sinh cảnh báo giả.\n2b (Thiết bị mất kết nối): Ghi nhận mẫu với status = 'down' và packet_loss = 100%.",
        "post": "• Dữ liệu chuỗi thời gian được tích lũy đầy đủ để đánh giá luật cảnh báo và tính báo cáo SLA.",
        "special": "• Luồng nền chạy độc lập (daemon thread) kết hợp chế độ SQLite WAL để không khóa giao diện web.",
    },
    {
        "name": "UC09 — Quản lý luật cảnh báo và xử lý cảnh báo",
        "actor": "Kỹ sư mạng (ENGINEER), Nhân viên NOC (OPERATOR)",
        "brief": "Cấu hình các luật ngưỡng cảnh báo; tự động sinh/đóng cảnh báo khi vi phạm; cho phép xác nhận, đóng hoặc leo thang cảnh báo thành phiếu sự cố.",
        "pre": "• Các luật cảnh báo đã được định nghĩa trong bảng alert_rules.",
        "basic": "1. Ngay sau mỗi chu kỳ thu thập telemetry, hệ thống đối chiếu giá trị đo với các luật đang bật.\n2. Nếu vượt ngưỡng và chưa có cảnh báo mở cho cặp (thiết bị, luật), hệ thống tạo cảnh báo mới ở trạng thái 'open'.\n3. Nhân viên NOC xem danh sách cảnh báo, nhấn 'Xác nhận' (acknowledged) để báo đã tiếp nhận.\n4. Nếu cần xử lý chuyên sâu, nhân viên NOC nhấn 'Tạo phiếu' để leo thang thành phiếu sự cố (INC-YYYY-NNNN).\n5. Khi chỉ số trở lại ngưỡng an toàn hoặc đã khắc phục xong, cảnh báo chuyển sang 'resolved'.",
        "alt": "2a (Đã tồn tại cảnh báo mở cho cùng thiết bị và luật): Không tạo cảnh báo trùng lặp (chống bão cảnh báo).\n4a (Cảnh báo đã liên kết phiếu sự cố): Nút tạo phiếu hiển thị mã phiếu đã liên kết để tránh tạo trùng.",
        "post": "• Mọi bất thường hạ tầng đều được ghi nhận, theo dõi và không bị bỏ sót.",
        "special": "• Hỗ trợ tự động đóng cảnh báo (auto-resolve) khi chỉ số trở về mức an toàn.",
    },
    {
        "name": "UC10 — Quản lý vòng đời phiếu sự cố (Incident Ticket)",
        "actor": "Cán bộ/Giảng viên (USER), Nhân viên NOC (OPERATOR), Kỹ sư mạng (ENGINEER)",
        "brief": "Tiếp nhận phản ánh sự cố mạng, phân công người xử lý và kiểm soát chặt chẽ quá trình chuyển trạng thái cho đến khi đóng phiếu.",
        "pre": "• Người dùng đã đăng nhập với vai trò hợp lệ (trừ vai trò LEADER chỉ đọc).",
        "basic": "1. Người dùng tạo phiếu sự cố mới (hoặc sinh từ cảnh báo), hệ thống tự cấp mã INC-YYYY-NNNN ở trạng thái 'open'.\n2. Kỹ sư mạng/Quản trị viên phân công phiếu cho kỹ thuật viên → trạng thái chuyển sang 'assigned'.\n3. Người được giao bắt đầu xử lý → trạng thái chuyển sang 'in_progress'.\n4. Sau khi khắc phục, người xử lý nhập ghi chú biện pháp khắc phục (resolution_notes) → 'resolved'.\n5. Kỹ sư mạng kiểm tra xác nhận kết quả và đóng phiếu → 'closed'.",
        "alt": "2a (Chuyển trạng thái sai quy trình, vd open → closed): Hệ thống chặn và trả lỗi 409.\n4a (Đánh dấu resolved nhưng thiếu ghi chú xử lý): Hệ thống từ chối với mã lỗi 400.\n5a (Sự cố tái diễn): Cho phép mở lại phiếu từ trạng thái resolved → in_progress.",
        "post": "• Toàn bộ dòng thời gian xử lý sự cố được lưu lại để tính chỉ số MTTR và đối chiếu kiểm toán.",
        "special": "• Vai trò USER chỉ nhìn thấy và theo dõi được các phiếu sự cố do chính mình tạo ra.",
    },
    {
        "name": "UC11 — Lập lịch và điều phối bảo trì thiết bị",
        "actor": "Kỹ sư mạng (ENGINEER), Quản trị viên (ADMIN)",
        "brief": "Lên kế hoạch bảo trì thiết bị mạng, kiểm tra xung đột thời gian và tự động chuyển trạng thái thiết bị để tránh cảnh báo giả trong giờ bảo trì.",
        "pre": "• Thiết bị cần bảo trì đã tồn tại trong CSDL.\n• Người dùng đăng nhập với vai trò ENGINEER hoặc ADMIN.",
        "basic": "1. Kỹ sư mở mục 'Lịch Bảo trì', chọn '+ Lập lịch bảo trì', nhập thiết bị, thời gian bắt đầu/kết thúc và ghi chú.\n2. Hệ thống kiểm tra thời gian kết thúc > bắt đầu và không trùng khung giờ với lịch khác của cùng thiết bị.\n3. Lưu lịch bảo trì ở trạng thái 'planned'.\n4. Khi đến giờ, kỹ sư nhấn 'Bắt đầu' → lịch chuyển 'in_progress' và thiết bị tự chuyển sang 'maintenance'.\n5. Khi hoàn tất, kỹ sư nhấn 'Hoàn tất' → lịch chuyển 'completed' và thiết bị tự khôi phục về 'active'.",
        "alt": "2a (Trùng khung giờ bảo trì trên cùng thiết bị hoặc thời gian không hợp lệ): Hệ thống từ chối và trả lỗi 409/400.",
        "post": "• Hoạt động bảo trì diễn ra có kiểm soát, không phát sinh báo động giả cho đội ngũ NOC.",
        "special": "• Tự động ghi nhận nhật ký kiểm toán ở mọi bước tạo và chuyển trạng thái bảo trì.",
    },
    {
        "name": "UC12 — Sao lưu, kiểm tra toàn vẹn SHA-256, so sánh và khôi phục cấu hình",
        "actor": "Kỹ sư mạng (ENGINEER), Nhân viên NOC (OPERATOR)",
        "brief": "Lưu trữ các phiên bản cấu hình thiết bị kèm mã băm SHA-256, so sánh khác biệt từng dòng giữa hai phiên bản và hỗ trợ khôi phục an toàn.",
        "pre": "• Thiết bị mục tiêu đã tồn tại trong danh mục thiết bị mạng.",
        "basic": "1. Người dùng mở mục 'Sao lưu Cấu hình', chọn thiết bị cần thao tác.\n2. Nhấn '+ Chụp sao lưu mới' và nhập ghi chú; hệ thống sinh bản cấu hình, tính mã băm SHA-256 và lưu phiên bản mới.\n3. Khi thiết bị có từ 2 phiên bản trở lên, hệ thống đối chiếu SHA-256 (cờ integrity_ok) và hiển thị bảng so sánh song song (Side-by-Side Diff) tô màu dòng thêm/xóa.\n4. Nếu cần quay lại cấu hình cũ, kỹ sư nhấn 'Khôi phục'; hệ thống kiểm tra toàn vẹn SHA-256 rồi tạo phiên bản mới đánh dấu '-restore'.",
        "alt": "4a (Phát hiện nội dung cấu hình bị sửa đổi trái phép làm sai lệch SHA-256): Hiển thị cảnh báo 'Sai lệch' và chặn khôi phục với mã lỗi 400.",
        "post": "• Lịch sử thay đổi cấu hình được bảo toàn bất biến, rút ngắn thời gian khôi phục khi cấu hình sai.",
        "special": "• Cơ chế khôi phục tuân theo nguyên tắc bất biến (tạo phiên bản mới thay vì ghi đè lịch sử cũ).",
    },
    {
        "name": "UC13 — Xem báo cáo tổng hợp, SLA và xuất dữ liệu CSV",
        "actor": "Lãnh đạo Trung tâm CNTT (LEADER), Quản trị viên (ADMIN), Kỹ sư mạng (ENGINEER), Nhân viên NOC (OPERATOR)",
        "brief": "Tổng hợp các chỉ số vận hành (tỷ lệ sẵn sàng SLA theo từng thiết bị trong 30 ngày, thời gian khắc phục sự cố trung bình MTTR) và xuất dữ liệu ra tệp CSV chuẩn UTF-8.",
        "pre": "• Người dùng đăng nhập với vai trò thuộc nhóm STAFF.\n• Hệ thống đã có dữ liệu giám sát telemetry và phiếu sự cố.",
        "basic": "1. Người dùng mở mục 'Báo cáo & SLA'.\n2. Hệ thống gọi API GET /api/reports/summary tính số thiết bị đạt chuẩn SLA (≥ 99,5% với thiết bị lõi, ≥ 98% với thiết bị truy cập), chỉ số MTTR (giờ) và tỷ lệ uptime toàn hệ thống.\n3. Hệ thống hiển thị các thẻ KPI cùng bảng độ sẵn sàng chi tiết cho từng thiết bị.\n4. Người dùng nhấn nút xuất CSV tương ứng (Thiết bị, Địa chỉ IP, Cảnh báo, Sự cố hoặc Kiểm toán) để tải tệp về máy.",
        "alt": "4a (Vai trò không phải ADMIN/LEADER cố xuất nhật ký kiểm toán): Hệ thống chặn với mã lỗi 403.\n2a (Chưa có phiếu sự cố nào được đóng): Hệ thống hiển thị MTTR = 0 giờ thay vì phát sinh lỗi chia cho 0.",
        "post": "• Lãnh đạo và đội ngũ kỹ thuật nhận được số liệu định lượng và tệp CSV mở chuẩn tiếng Việt trên Excel.",
        "special": "• Mọi tệp CSV xuất ra đều chèn byte đánh dấu UTF-8 BOM (\\ufeff) chống lỗi phông chữ.",
    },
    {
        "name": "UC14 — Tra cứu nhật ký kiểm toán hệ thống (Audit Log)",
        "actor": "Quản trị viên hệ thống (ADMIN), Lãnh đạo Trung tâm CNTT (LEADER)",
        "brief": "Cho phép tra cứu, lọc lịch sử mọi thao tác đăng nhập, từ chối truy cập và thay đổi dữ liệu trong hệ thống nhằm phục vụ truy vết và kiểm toán an toàn thông tin.",
        "pre": "• Người dùng đã đăng nhập thành công với vai trò ADMIN hoặc LEADER.",
        "basic": "1. Người dùng mở mục 'Nhật ký Kiểm toán'.\n2. Hệ thống gọi API GET /api/audit-logs?limit=150 lấy danh sách bản ghi kiểm toán mới nhất từ bảng audit_logs.\n3. Hiển thị bảng gồm: thời điểm, tài khoản thực hiện, mã hành động (LOGIN_SUCCESS, DEVICE_CREATE, IP_ALLOCATE, BACKUP_RESTORE...), đối tượng tác động, IP nguồn và mô tả chi tiết.\n4. Người dùng lọc theo tài khoản hoặc mã hành động, hoặc xuất toàn bộ ra tệp CSV.",
        "alt": "2a (Vai trò ENGINEER, OPERATOR hoặc USER gọi API /api/audit-logs): Hệ thống chặn với mã lỗi 403 và tự động ghi một bản ghi ACCESS_DENIED vào bảng audit_logs.",
        "post": "• Mọi hành vi tác động lên hạ tầng đều được truy vết đầy đủ phục vụ thanh tra và điều tra sự cố.",
        "special": "• Nhật ký kiểm toán hoạt động theo cơ chế chỉ ghi bổ sung (append-only), không cung cấp API sửa hoặc xóa.",
    },
]

ANALYSIS_MECHANISMS = [
    ("Lưu trữ bền vững (Persistency)", "Quản lý lưu trữ, truy vấn và bảo đảm toàn vẹn giao dịch cho 16 thực thể nghiệp vụ.", "Mọi thao tác thêm/sửa/xóa tuân thủ giao dịch ACID, khóa ngoại luôn được kiểm tra."),
    ("Bảo mật & Phân quyền (Security)", "Xác thực danh tính người dùng, bảo vệ mật khẩu và kiểm soát quyền truy cập theo 5 vai trò.", "Băm mật khẩu có muối (salt), khóa tạm thời khi đăng nhập sai nhiều lần, chặn truy cập trái phép (401/403)."),
    ("Thu thập & Giám sát (Polling & Alerting)", "Thu thập chỉ số hiệu năng thiết bị theo chu kỳ mà không làm chậm giao diện người dùng.", "Chạy nền độc lập, tự động bỏ qua thiết bị bảo trì, chống sinh trùng cảnh báo đang mở."),
    ("Toàn vẹn & So sánh (Integrity & Diff)", "Đảm bảo tệp cấu hình sao lưu không bị sửa đổi trái phép và hỗ trợ đối chiếu nhanh giữa các phiên bản.", "Gắn mã băm mật mã cho từng bản sao lưu, so sánh chi tiết từng dòng cấu hình."),
    ("Kiểm toán & Xử lý lỗi (Auditing & Error Handling)", "Lưu vết mọi thay đổi quan trọng và phản hồi lỗi thân thiện, nhất quán.", "Mọi thao tác thay đổi đều ghi kèm tài khoản, thời điểm và IP nguồn; lỗi nghiệp vụ trả mã HTTP chuẩn."),
]

DESIGN_IMPL_MECHANISMS = [
    ("Lưu trữ bền vững", "Mẫu Repository (DAL) kết hợp trình quản lý ngữ cảnh giao dịch", "SQLite 3 (chế độ WAL, PRAGMA foreign_keys = ON), 16 lớp kế thừa BaseRepository dùng truy vấn tham số hóa (?) chống SQL Injection."),
    ("Bảo mật & Phân quyền", "Session Authentication + RBAC Decorator + Brute-force Lockout", "Werkzeug PBKDF2-HMAC-SHA256 (salt 16 byte), HttpOnly Session Cookie, decorator @login_required và @require_roles(*roles), khóa 5 phút sau 5 lần sai."),
    ("Thu thập & Giám sát nền", "Background Worker Thread + Rule Evaluator Engine", "Lớp MonitoringPoller kế thừa threading.Thread (daemon=True, chu kỳ 30 giây) gọi MonitoringService.collect_all() và đánh giá ngưỡng từ alert_rules."),
    ("Toàn vẹn & So sánh cấu hình", "Cryptographic Hashing + SequenceMatcher Side-by-Side Diff", "Thư viện chuẩn hashlib.sha256() kiểm tra integrity_ok khi đọc/khôi phục; difflib.SequenceMatcher sinh bảng so sánh song song."),
    ("Xử lý lỗi & Kiểm toán", "Phân cấp ngoại lệ ServiceError + Centralized Error Handler + Audit Helper", "Hệ thống ngoại lệ (ValidationError 400, AuthError 401, ForbiddenError 403, NotFoundError 404, ConflictError 409) xử lý tập trung tại api_bp.errorhandler; hàm audit_log() ghi bảng audit_logs."),
    ("Trực quan hóa Topology & Báo cáo", "Client-side SVG Layout Engine + CSV Exporter", "Thuật toán bố trí 5 tầng mạng bằng SVG thuần trong app.js (chạy 100% offline); ReportService xuất CSV chuẩn UTF-8 BOM mở trực tiếp trên Excel."),
]

# Thiết kế 3 cột rộng (4.4, 6.6, 5.0 cm) để ở 13pt tên bảng dài nhất (maintenance_schedules) không bao giờ gãy dòng!
DB_TABLES_SUMMARY = [
    ("users\n(PK: id)", "username (UQ), password_hash, full_name, email, role, department, is_active, created_at, last_login", "Lưu tài khoản người dùng và vai trò RBAC (5 vai trò)."),
    ("locations\n(PK: id)", "code (UQ), name, building, floor, description", "Danh mục khu vực, tòa nhà, tầng trong Học viện."),
    ("racks\n(PK: id)", "code (UQ), name, location_id (FK), u_height, power_capacity_w, status", "Quản lý các tủ mạng (Rack) và công suất điện."),
    ("devices\n(PK: id)", "hostname (UQ), asset_tag (UQ), device_type, vendor, model, serial_number, management_ip (UQ), rack_id (FK), status, critical_level", "Bảng trung tâm quản lý tài sản thiết bị mạng."),
    ("interfaces\n(PK: id)", "device_id (FK), name, speed_mbps, mac_address, ip_address, vlan_id (FK), admin_status, oper_status, UQ(device_id, name)", "Danh sách cổng giao diện vật lý/logic của từng thiết bị."),
    ("network_links\n(PK: id)", "source_device_id (FK), source_interface, target_device_id (FK), target_interface, link_type, bandwidth_mbps, status", "Các đường kết nối phục vụ dựng sơ đồ Topology."),
    ("vlans\n(PK: id)", "vlan_number (UQ, 1–4094), name, department, description", "Danh mục VLAN phân đoạn mạng nội bộ Học viện."),
    ("subnets\n(PK: id)", "cidr (UQ), gateway, vlan_id (FK), location_id (FK), description", "Các dải mạng con IPv4 gắn với VLAN và khu vực."),
    ("ip_addresses\n(PK: id)", "ip_address (UQ), subnet_id (FK), device_id (FK), mac_address, hostname, status, assigned_to, updated_at", "Quản lý chi tiết trạng thái cấp phát từng địa chỉ IP."),
    ("monitoring_metrics\n(PK: id)", "device_id (FK), cpu_pct, memory_pct, latency_ms, packet_loss_pct, bandwidth_in_mbps, bandwidth_out_mbps, status, collected_at", "Dữ liệu chuỗi thời gian giám sát hiệu năng (chỉ mục ghép device_id, collected_at)."),
    ("alert_rules\n(PK: id)", "name, metric_type, operator, threshold_value, severity, is_enabled, description", "Tập luật cấu hình ngưỡng sinh cảnh báo tự động."),
    ("alerts\n(PK: id)", "device_id (FK), rule_id (FK), severity, title, message, metric_value, status, acknowledged_by (FK), created_at, resolved_at", "Các cảnh báo phát sinh, trạng thái xác nhận và đóng."),
    ("incident_tickets\n(PK: id)", "ticket_code (UQ), title, priority, status, device_id (FK), alert_id (FK), reporter_id (FK), assignee_id (FK), resolution_notes", "Quản lý phiếu sự cố mạng theo máy trạng thái 5 bước."),
    ("maintenance_schedules\n(PK: id)", "title, device_id (FK), technician_id (FK), scheduled_start, scheduled_end, status, notes, created_at", "Kế hoạch bảo trì thiết bị và ràng buộc chống trùng lịch."),
    ("config_backups\n(PK: id)", "device_id (FK), version_tag, config_content, checksum_sha256, created_by (FK), notes, created_at", "Kho lưu trữ các phiên bản cấu hình kèm mã băm SHA-256."),
    ("audit_logs\n(PK: id)", "user_id, username, action, entity_type, entity_id, details, ip_address, created_at", "Nhật ký kiểm toán toàn bộ thao tác thay đổi hệ thống."),
]

TEST_CASES_TABLE = [
    ("TC01–TC05", "Xác thực & Bảo mật phiên", "Kiểm tra /api/health, đăng nhập đúng/sai, băm PBKDF2-SHA256, khóa tạm thời sau 5 lần sai (429), chặn truy cập chưa đăng nhập (401).", "5/5 Đạt"),
    ("TC06–TC09", "Phân quyền RBAC (5 vai trò)", "Kiểm tra USER không xem thiết bị (403), LEADER chỉ đọc (403 khi POST), OPERATOR không xóa/quản lý user, ADMIN CRUD & khóa tài khoản.", "4/4 Đạt"),
    ("TC10–TC12", "Tài sản thiết bị & Topology", "Thêm/sửa/xóa mềm thiết bị, chặn trùng hostname/IP (409), kiểm tra API Topology trả về 20 nút và 22 liên kết.", "3/3 Đạt"),
    ("TC13–TC16", "Quản lý IPAM & VLAN", "Cấp phát IP trống kế tiếp và thu hồi, chặn IP ngoài subnet/trùng gateway (400), chặn IP trùng & CIDR chồng lấn (409), kiểm tra tỷ lệ sử dụng.", "4/4 Đạt"),
    ("TC17–TC18", "Giám sát & Cảnh báo", "Thu thập telemetry tức thì, xác nhận cảnh báo (ack), leo thang thành phiếu sự cố (INC-YYYY-NNNN), đóng cảnh báo (resolve).", "2/2 Đạt"),
    ("TC19–TC20", "Quản lý phiếu sự cố", "Kiểm tra máy trạng thái open → assigned → in_progress → resolved → closed, chặn chuyển sai (409), bắt buộc ghi chú xử lý (400), cách ly phiếu của USER.", "2/2 Đạt"),
    ("TC21", "Lập lịch bảo trì", "Chặn trùng lịch bảo trì cùng thiết bị (409); tự động chuyển thiết bị sang 'maintenance' khi bắt đầu và 'active' khi hoàn tất.", "1/1 Đạt"),
    ("TC22", "Sao lưu, Diff & SHA-256", "Tạo sao lưu, so sánh diff 2 phiên bản, khôi phục phiên bản cũ, phát hiện sửa đổi trái phép trong CSDL qua SHA-256 và chặn khôi phục.", "1/1 Đạt"),
    ("TC23–TC24", "Báo cáo SLA, CSV & Kiểm toán", "Kiểm tra KPI Dashboard, tỷ lệ SLA [0–100%], xuất 5 loại CSV có UTF-8 BOM, xác minh thao tác thay đổi ghi đủ vào audit_logs.", "2/2 Đạt"),
]

# Số liệu đo hiệu năng thực nghiệm trực tiếp trên Flask test client (30 lượt lặp/API sau khởi động ấm, CSDL mẫu KMA 16 bảng)
API_BENCHMARK_TABLE = [
    ("GET /api/dashboard", "Tổng hợp 5 thẻ KPI NOC, Top CPU, cảnh báo", "6,36", "7,13", "Đạt"),
    ("GET /api/topology", "Truy vấn 20 nút thiết bị và 22 liên kết", "5,95", "7,32", "Đạt"),
    ("GET /api/devices", "Danh mục 20 thiết bị kèm tủ rack, trạng thái", "5,35", "6,12", "Đạt"),
    ("GET /api/ipam/utilization", "Thống kê 8 VLAN, 8 Subnet và 69 bản ghi IP", "5,63", "6,24", "Đạt"),
    ("GET /api/monitoring/overview", "Đọc telemetry mới nhất từ 500 mẫu lịch sử", "5,14", "5,75", "Đạt"),
    ("POST /api/monitoring/poll", "Thu thập 20 thiết bị và đánh giá 10 luật", "18,17", "21,17", "Đạt"),
    ("GET /api/backups/diff", "Xác minh SHA-256 và so sánh song song Diff", "6,45", "9,31", "Đạt"),
    ("GET /api/reports/sla", "Tính độ sẵn sàng SLA 30 ngày và MTTR", "6,75", "7,56", "Đạt"),
    ("GET /api/reports/export/devices.csv", "Xuất báo cáo thiết bị CSV UTF-8 BOM", "5,10", "5,94", "Đạt"),
]

# Danh mục tài liệu tham khảo chuẩn IEEE: (tag, prefix, italic_title, suffix)
REFERENCES = [
    ("[1]", "G. Booch, J. Rumbaugh, and I. Jacobson, ", "The Unified Modeling Language User Guide", ", 2nd ed. Boston, MA, USA: Addison-Wesley, 2005."),
    ("[2]", "C. Larman, ", "Applying UML and Patterns: An Introduction to Object-Oriented Analysis and Design and Iterative Development", ", 3rd ed. Upper Saddle River, NJ, USA: Prentice Hall, 2004."),
    ("[3]", "I. Sommerville, ", "Software Engineering", ", 10th ed. Harlow, U.K.: Pearson Education, 2016."),
    ("[4]", "R. S. Pressman and B. R. Maxim, ", "Software Engineering: A Practitioner's Approach", ", 9th ed. New York, NY, USA: McGraw-Hill, 2019."),
    ("[5]", "Object Management Group (OMG), ", "OMG Unified Modeling Language (OMG UML), Version 2.5.1", ", Dec. 2017. [Trực tuyến]. Địa chỉ: https://www.omg.org/spec/UML/."),
    ("[6]", "OWASP Foundation, ", "OWASP Application Security Verification Standard & Password Storage Cheat Sheet", ", 2024. [Trực tuyến]. Địa chỉ: https://owasp.org/."),
    ("[7]", "National Institute of Standards and Technology (NIST), ", "Security and Privacy Controls for Information Systems and Organizations (NIST SP 800-53 Rev. 5)", ", Gaithersburg, MD, USA, Sep. 2020."),
    ("[8]", "NetBox Labs, ", "NetBox Documentation — Network Source of Truth (DCIM & IPAM)", ". [Trực tuyến]. Địa chỉ: https://docs.netbox.dev/."),
    ("[9]", "Zabbix SIA, ", "Zabbix Documentation — Enterprise Network Monitoring", ". [Trực tuyến]. Địa chỉ: https://www.zabbix.com/documentation/."),
    ("[10]", "Pallets Projects, ", "Flask Web Framework and Werkzeug Security Documentation", ". [Trực tuyến]. Địa chỉ: https://flask.palletsprojects.com/."),
    ("[11]", "SQLite Consortium, ", "SQLite Documentation — Write-Ahead Logging (WAL) and Foreign Key Support", ". [Trực tuyến]. Địa chỉ: https://www.sqlite.org/docs.html."),
    ("[12]", "A. Roques, ", "PlantUML Language Reference Guide", ". [Trực tuyến]. Địa chỉ: https://plantuml.com/."),
]
