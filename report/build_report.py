"""Tạo báo cáo đồ án môn học hoàn chỉnh (.docx) theo chuẩn Học viện Kỹ thuật Mật mã."""
import os
import sys
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from docx_helpers import (
    BLACK,
    FONT_NAME,
    add_bullet,
    add_center_title,
    add_centered_rule,
    add_chapter,
    add_code_block,
    add_figure,
    add_h2,
    add_h3,
    add_new_section,
    add_p,
    add_signature_block,
    add_styled_table,
    add_sub_label,
    add_toc_field,
    add_usecase_table,
    init_document,
)
from report_content import (
    ABBREVIATIONS,
    ANALYSIS_MECHANISMS,
    DB_TABLES_SUMMARY,
    DESIGN_IMPL_MECHANISMS,
    GLOSSARY,
    REFERENCES,
    SIMILAR_SYSTEMS,
    TEST_CASES_TABLE,
    USE_CASES,
)

BASE = os.path.abspath(os.path.join(ROOT, ".."))
IMG = os.path.join(BASE, "diagrams", "images")
SHOT = os.path.join(BASE, "diagrams", "screenshots")
OUT_DOCX = os.path.join(BASE, "Bao_cao_Do_an_PTTK_HTTT_De_tai_27_KMA_NetInfra.docx")


def build_cover_content(doc):
    """Dựng nội dung một trang bìa đúng chuẩn khung mẫu Học viện Kỹ thuật Mật mã."""
    def cp(text, size=14, bold=False, sb=0, sa=4, italic=False, line_spacing=1.2):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(sb)
        p.paragraph_format.space_after = Pt(sa)
        p.paragraph_format.line_spacing = line_spacing
        r = p.add_run(text)
        r.font.name = FONT_NAME
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = BLACK
        return p

    def lp(text, indent_cm=0.0, sb=0, sa=4, bold=False):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.left_indent = Cm(indent_cm)
        p.paragraph_format.space_before = Pt(sb)
        p.paragraph_format.space_after = Pt(sa)
        p.paragraph_format.line_spacing = 1.25
        r = p.add_run(text)
        r.font.name = FONT_NAME
        r.font.size = Pt(13)
        r.font.bold = bold
        r.font.color.rgb = BLACK
        return p

    cp("BAN CƠ YẾU CHÍNH PHỦ", size=14, bold=False, sb=4, sa=2)
    cp("HỌC VIỆN KỸ THUẬT MẬT MÃ", size=14, bold=True, sb=0, sa=4)
    add_centered_rule(doc, width_cm=4.2, sz="8", space_after=10)

    logo = os.path.join(IMG, "kma_logo.png")
    if os.path.exists(logo):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(32)
        p.add_run().add_picture(logo, width=Cm(3.6))

    cp("BÁO CÁO ĐỒ ÁN MÔN HỌC", size=17, bold=True, sb=8, sa=8)
    cp("PHÂN TÍCH THIẾT KẾ HỆ THỐNG THÔNG TIN", size=15, bold=True, sb=0, sa=14)
    cp(
        "ĐỀ TÀI 27: PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG QUẢN LÝ\nHẠ TẦNG MẠNG CỦA HỌC VIỆN KỸ THUẬT MẬT MÃ",
        size=14,
        bold=True,
        sb=0,
        sa=42,
        line_spacing=1.25,
    )

    lp("Người hướng dẫn:", indent_cm=0.0, sb=0, sa=4)
    lp("TS. Bùi Văn Công / Thầy Hiếu - Khoa ATTT, Học viện Kỹ thuật mật mã", indent_cm=1.0, sb=0, sa=18)

    lp("Sinh viên thực hiện:", indent_cm=0.0, sb=0, sa=4)
    for sv in (
        "Lê Thành An - AT210501",
        "Nguyễn Thế Anh - AT210203",
        "Lê Việt Hoàng - AT210521",
        "[Thành viên 4 - Mã SV]",
        "[Thành viên 5 - Mã SV]",
    ):
        lp(sv, indent_cm=1.0, sb=0, sa=3)

    cp("Hà Nội - 2026", size=13, bold=True, sb=108, sa=0)


def build_covers(doc):
    """Tạo Trang bìa chính (Trang 1, có khung), Trang 2 (trống) và Trang bìa phụ (Trang 3, có khung)."""
    build_cover_content(doc)
    add_new_section(doc, border=False, page_num_fmt=None)
    doc.add_paragraph()
    add_new_section(doc, border=True, page_num_fmt=None)
    build_cover_content(doc)


def build_front_matter(doc):
    # Section 2: Các trang thủ tục đầu báo cáo (KHÔNG khung viền, KHÔNG đánh số trang)
    add_new_section(doc, border=False, page_num_fmt=None)

    # 1. Nhận xét của giáo viên hướng dẫn (để khoảng trắng sạch cho giảng viên viết tay)
    add_center_title(doc, "NHẬN XÉT CỦA GIÁO VIÊN HƯỚNG DẪN", size=15, bold=True, space_before=6, space_after=12)
    add_signature_block(doc, "GIÁO VIÊN HƯỚNG DẪN", bold_title=True, space_before=270)

    # 2. Lời cảm ơn
    add_center_title(doc, "LỜI CẢM ƠN", size=15, bold=True, space_before=6, space_after=12, page_break=True)
    add_p(
        doc,
        "Nhóm sinh viên chúng em xin chân thành cảm ơn các thầy giảng dạy học phần Phân tích Thiết kế Hệ thống Thông tin — Khoa An toàn Thông tin, Học viện Kỹ thuật Mật mã đã tận tình truyền đạt kiến thức nền tảng về phương pháp hướng đối tượng (OOAD) và ngôn ngữ mô hình hóa UML, đồng thời định hướng chi tiết giúp nhóm hoàn thành đề tài 27: “Phân tích và thiết kế hệ thống Quản lý hạ tầng mạng của Học viện Kỹ thuật mật mã”.",
    )
    add_p(
        doc,
        "Trong quá trình thực hiện, mặc dù nhóm đã cố gắng bám sát toàn bộ yêu cầu của đồ án môn học, tự xây dựng đầy đủ các biểu đồ UML và hiện thực hóa hoàn chỉnh phần mềm KMA-NetInfra để kiểm chứng thiết kế, song do kinh nghiệm thực tế triển khai trên thiết bị mạng vật lý còn hạn chế nên báo cáo không tránh khỏi những thiếu sót nhất định. Nhóm rất mong nhận được ý kiến góp ý của quý thầy cô để tiếp tục hoàn thiện hệ thống.",
    )
    add_signature_block(doc, "Nhóm sinh viên thực hiện", bold_title=False, space_before=18)

    # 3. Lời cam đoan
    add_center_title(doc, "LỜI CAM ĐOAN", size=15, bold=True, space_before=6, space_after=12, page_break=True)
    add_p(
        doc,
        "Nhóm sinh viên thực hiện xin cam đoan toàn bộ nội dung tài liệu phân tích thiết kế, các biểu đồ UML (mã nguồn PlantUML kèm ảnh xuất), cơ sở dữ liệu và mã nguồn hệ thống KMA-NetInfra trình bày trong báo cáo này là sản phẩm do nhóm trực tiếp tìm hiểu, thiết kế và xây dựng cho đồ án môn học Phân tích Thiết kế Hệ thống Thông tin.",
    )
    add_p(
        doc,
        "Các tài liệu lý thuyết, tiêu chuẩn UML, quy trình quản trị mạng và phần mềm tham chiếu đều được trích dẫn rõ nguồn tại mục Tài liệu tham khảo. Mọi kết quả kiểm thử và ảnh chụp giao diện trong báo cáo đều được ghi nhận trực tiếp từ phần mềm chạy thực tế của nhóm.",
    )
    add_signature_block(doc, "Nhóm sinh viên thực hiện", bold_title=False, space_before=18)

    # 4. Mục lục
    add_center_title(doc, "MỤC LỤC", size=15, bold=True, space_before=6, space_after=12, page_break=True)
    add_toc_field(doc, ' TOC \\o "1-3" \\h \\z \\u ')

    # Section 3: Các danh mục (đánh số trang La Mã thường: i, ii, iii...)
    add_new_section(doc, border=False, page_num_fmt="lowerRoman", page_num_start=1)

    # 5. Danh mục từ viết tắt (Heading 1 căn giữa để tự động lên Mục lục trang i)
    add_chapter(doc, "DANH MỤC TỪ VIẾT TẮT", page_break=False)
    add_styled_table(
        doc,
        ["Viết tắt", "Diễn giải", "Ý nghĩa trong đề tài"],
        ABBREVIATIONS,
        col_widths=[2.6, 5.8, 7.6],
        font_size=10.5,
        cell_pad=(32, 32),
    )

    # 6. Danh mục hình (Heading 1 căn giữa + trường TOC tự động theo TC flag F)
    add_chapter(doc, "DANH MỤC HÌNH", page_break=True)
    add_toc_field(doc, ' TOC \\f F \\h \\z ')

    # 7. Danh mục bảng (Heading 1 căn giữa + trường TOC tự động theo TC flag T)
    add_chapter(doc, "DANH MỤC BẢNG", page_break=True)
    add_toc_field(doc, ' TOC \\f T \\h \\z ')

    # Section 4: Nội dung chính (đánh số trang Ả Rập bắt đầu từ 1 tại Lời mở đầu)
    add_new_section(doc, border=False, page_num_fmt="decimal", page_num_start=1)

    # 8. Lời mở đầu
    add_chapter(doc, "LỜI MỞ ĐẦU", page_break=False)
    add_sub_label(doc, "Lý do chọn đề tài")
    add_p(
        doc,
        "Tại Học viện Kỹ thuật Mật mã (KMA), hạ tầng mạng đóng vai trò huyết mạch phục vụ mọi hoạt động đào tạo, nghiên cứu khoa học, thực hành An toàn thông tin tại các phòng Lab cũng như vận hành các dịch vụ trực tuyến như Cổng thông tin, hệ thống LMS, thư viện số và Wi-Fi toàn khuôn viên. Khi số lượng thiết bị mạng (Router biên, Tường lửa, Core/Distribution/Access Switch, Wi-Fi Controller, Access Point, Máy chủ) và số lượng phân đoạn VLAN/IP ngày càng tăng, việc quản lý thủ công bằng bảng tính Excel rời rạc bộc lộ nhiều bất cập: khó tra cứu vị trí thiết bị và sơ đồ đấu nối, dễ xảy ra trùng lặp địa chỉ IP, phát hiện sự cố chậm (chỉ biết khi sinh viên hoặc giảng viên phản ánh), không kiểm soát được lịch sử thay đổi cấu hình và thiếu dữ liệu đánh giá độ sẵn sàng dịch vụ (SLA).",
    )
    add_p(
        doc,
        "Xuất phát từ nhu cầu thực tiễn đó, nhóm lựa chọn Đề tài 27: “Phân tích và thiết kế hệ thống Quản lý hạ tầng mạng của Học viện Kỹ thuật mật mã” (tên hệ thống: KMA-NetInfra) nhằm áp dụng bài bản quy trình Phân tích và Thiết kế hướng đối tượng (OOAD) cùng chuẩn UML 2.5 để xây dựng một giải pháp quản trị tập trung, dễ vận hành và đảm bảo an toàn thông tin.",
    )

    add_sub_label(doc, "Mục tiêu của đồ án")
    add_p(
        doc,
        "Để đảm bảo tính nhất quán xuyên suốt từ khâu khảo sát đến nghiệm thu sản phẩm, đồ án xác định 05 mục tiêu cụ thể (được đánh mã M1 đến M5 để đối chiếu trực tiếp tại phần Kết luận):",
    )
    add_bullet(doc, "Khảo sát thực trạng hạ tầng mạng tại Học viện Kỹ thuật Mật mã và so sánh các hệ thống quản lý mạng phổ biến (Zabbix, NetBox, SolarWinds NPM, PRTG, LibreNMS) để xác định rõ mục tiêu, phạm vi, đối tượng sử dụng và kiến trúc tổng thể.", bold_prefix="Mục tiêu M1 (Khảo sát và định hướng): ")
    add_bullet(doc, "Xác định đầy đủ yêu cầu nghiệp vụ của hệ thống thông qua mô tả quy trình bằng văn bản, biểu đồ hoạt động UML, biểu đồ ca sử dụng (mức tổng quát và chi tiết), đặc tả đầy đủ 14 ca sử dụng theo đúng mẫu chuẩn cùng các yêu cầu phi chức năng và yêu cầu hệ thống.", bold_prefix="Mục tiêu M2 (Xác định yêu cầu): ")
    add_bullet(doc, "Thực hiện phân tích hệ thống theo hướng đối tượng gồm phân tích kiến trúc theo mô hình Biên – Điều khiển – Thực thể (BCE), xây dựng mô hình miền (Domain Model), các biểu đồ tuần tự pha phân tích và mô tả các cơ chế phân tích.", bold_prefix="Mục tiêu M3 (Phân tích hướng đối tượng): ")
    add_bullet(doc, "Thiết kế chi tiết hệ thống gồm phân rã hệ thống con và giao diện, biểu đồ gói thiết kế, ánh xạ cơ chế thiết kế – triển khai, mô hình tiến trình, biểu đồ tuần tự thiết kế, biểu đồ lớp ngữ cảnh, thiết kế cơ sở dữ liệu 16 bảng và bản mẫu giao diện trực quan.", bold_prefix="Mục tiêu M4 (Thiết kế chi tiết hệ thống): ")
    add_bullet(doc, "Hiện thực hóa hoàn chỉnh 100% phần mềm KMA-NetInfra bám sát tài liệu thiết kế (bao gồm dữ liệu mẫu mô phỏng hạ tầng KMA, phân quyền RBAC 5 vai trò, luồng giám sát nền, so sánh cấu hình SHA-256) và kiểm chứng bằng bộ kiểm thử tự động để phục vụ nghiệm thu.", bold_prefix="Mục tiêu M5 (Hiện thực hóa và kiểm thử nghiệm thu): ")

    add_sub_label(doc, "Đối tượng và phạm vi nghiên cứu")
    add_p(
        doc,
        "Đối tượng nghiên cứu là các quy trình nghiệp vụ quản lý tài sản thiết bị mạng, quy hoạch VLAN/IP (IPAM), giám sát hiệu năng, xử lý sự cố – bảo trì và quản lý cấu hình tại Trung tâm Công nghệ Thông tin của Học viện Kỹ thuật Mật mã. Phạm vi thực hiện bao gồm toàn bộ tài liệu phân tích thiết kế hướng đối tượng bằng công cụ PlantUML và một ứng dụng web chạy thực tế trên nền Python/Flask + SQLite cùng giao diện đơn trang (SPA) không phụ thuộc mạng ngoài.",
    )

    add_sub_label(doc, "Phương pháp thực hiện và bố cục báo cáo")
    add_p(
        doc,
        "Nhóm áp dụng phương pháp phân tích và thiết kế hướng đối tượng (OOAD) theo chuẩn UML 2.5, sử dụng công cụ PlantUML để sinh toàn bộ biểu đồ chuẩn xác, đồng thời phát triển mã nguồn theo kiến trúc phân tầng và kiểm thử tự động bằng thư viện unittest. Báo cáo được tổ chức thành 06 chương: Chương 1 trình bày giới thiệu tài liệu và từ điển thuật ngữ; Chương 2 trình bày tổng quan và khảo sát hệ thống; Chương 3 xác định yêu cầu nghiệp vụ và ca sử dụng; Chương 4 phân tích kiến trúc và ca sử dụng; Chương 5 thiết kế chi tiết hệ thống, cơ sở dữ liệu và giao diện; Chương 6 trình bày triển khai, kiểm thử và nghiệm thu phần mềm; cuối cùng là Kết luận (đối chiếu 1-1 với M1–M5), Tài liệu tham khảo và Phụ lục.",
    )


def build_chapter_1(doc):
    add_chapter(doc, "CHƯƠNG 1 GIỚI THIỆU")

    add_h2(doc, "1.1 Mục đích tài liệu")
    add_p(
        doc,
        "Tài liệu này được biên soạn nhằm đặc tả đầy đủ các yêu cầu nghiệp vụ, mô hình phân tích và bản thiết kế kỹ thuật theo cách tiếp cận hướng đối tượng cho hệ thống Quản lý hạ tầng mạng Học viện Kỹ thuật Mật mã (KMA-NetInfra). Tài liệu đóng vai trò là bản thiết kế gốc (blueprint) giúp giảng viên hướng dẫn đánh giá mức độ chuẩn xác của quy trình phân tích thiết kế, giúp đội ngũ lập trình viên triển khai mã nguồn thống nhất từng lớp/phương thức, đồng thời làm cơ sở đối chiếu cho quá trình kiểm thử và nghiệm thu hệ thống.",
    )

    add_h2(doc, "1.2 Phạm vi tài liệu")
    add_p(
        doc,
        "Tài liệu bao phủ toàn bộ vòng đời phát triển phần mềm từ bước khảo sát hiện trạng, xác định yêu cầu (quy trình nghiệp vụ, biểu đồ hoạt động, biểu đồ ca sử dụng và đặc tả chi tiết), phân tích hướng đối tượng (kiến trúc BCE, mô hình miền, biểu đồ tuần tự phân tích, cơ chế phân tích), thiết kế chi tiết (hệ thống con, gói thiết kế, cơ chế thiết kế – triển khai, mô hình tiến trình, biểu đồ tuần tự thiết kế, biểu đồ lớp ngữ cảnh, thiết kế CSDL 16 bảng, bản mẫu giao diện) cho đến kết quả triển khai và kiểm thử tự động phần mềm thực tế.",
    )

    add_h2(doc, "1.3 Từ điển thuật ngữ")
    add_p(
        doc,
        "Để đảm bảo người đọc và các thành viên trong nhóm hiểu thống nhất các khái niệm về mạng máy tính và kỹ thuật phần mềm xuyên suốt báo cáo, Bảng 1.1 tổng hợp các thuật ngữ cốt lõi được sử dụng trong tài liệu.",
    )
    add_styled_table(
        doc,
        ["Thuật ngữ", "Định nghĩa và ý nghĩa trong hệ thống KMA-NetInfra"],
        GLOSSARY,
        caption="Bảng 1.1 Từ điển thuật ngữ chuyên ngành sử dụng trong tài liệu",
        col_widths=[4.8, 11.2],
        font_size=11,
    )

    add_h2(doc, "1.4 Tổng kết chương 1")
    add_p(
        doc,
        "Chương 1 đã làm rõ mục đích biên soạn tài liệu, xác định phạm vi bao phủ từ phân tích thiết kế hướng đối tượng đến kiểm thử sản phẩm thực tế, đồng thời chuẩn hóa 09 thuật ngữ chuyên ngành cốt lõi trong Bảng 1.1. Đây là nền tảng ngôn ngữ thống nhất để Chương 2 đi sâu vào khảo sát hiện trạng, đối chiếu các hệ thống thực tế và xác lập kiến trúc tổng thể cho KMA-NetInfra.",
    )


def build_chapter_2(doc):
    add_chapter(doc, "CHƯƠNG 2 TỔNG QUAN VỀ HỆ THỐNG")

    add_h2(doc, "2.1 Khảo sát hiện trạng")
    add_h3(doc, "2.1.1 Thực trạng quản lý hạ tầng mạng tại Học viện Kỹ thuật Mật mã")
    add_p(
        doc,
        "Hạ tầng mạng của Học viện Kỹ thuật Mật mã trải rộng trên nhiều khu vực chức năng gồm Trung tâm Dữ liệu CNTT (Tòa TA1 tầng 3), khối phòng ban Hành chính (TA1), khu Giảng đường (TA2), khu Phòng Lab thực hành ATTT/CNTT (Tòa TB) và khu Ký túc xá – Thư viện. Hệ thống mạng vận hành theo mô hình phân tầng chuẩn gồm Router biên (kết nối hai đường truyền VNPT và Viettel dự phòng), cụm Tường lửa biên HA, cặp Core Switch 10G/40G, các Switch phân phối từng tòa nhà, Switch truy cập, bộ điều khiển Wi-Fi (WLC), các điểm phát Access Point và cụm máy chủ dịch vụ (AD/DNS/DHCP, LMS/RADIUS).",
    )
    add_p(
        doc,
        "Qua khảo sát nhu cầu vận hành thực tế ở các đơn vị đào tạo có quy mô tương đương, công tác quản lý hạ tầng hiện vẫn gặp bốn khó khăn điển hình: (1) thông tin kiểm kê thiết bị, tủ rack và sơ đồ đấu nối thường lưu rời rạc trong nhiều tệp văn bản nên dễ lỗi thời khi thay thế thiết bị; (2) việc cấp phát địa chỉ IP và VLAN thủ công dễ gây trùng IP hoặc cạn dải IP ở các phòng Lab mà không được cảnh báo trước; (3) công tác phát hiện sự cố còn bị động, thiếu công cụ theo dõi độ sẵn sàng (SLA) và luồng tiếp nhận – phân công phiếu sự cố tập trung; (4) các tệp cấu hình thiết bị chưa được lưu phiên bản có kiểm tra toàn vẹn nên mất nhiều thời gian khôi phục khi cấu hình nhầm.",
    )

    add_h3(doc, "2.1.2 Khảo sát các hệ thống tương tự trong thực tế")
    add_p(
        doc,
        "Trước khi thiết kế KMA-NetInfra, nhóm đã khảo sát 05 giải pháp quản lý hạ tầng mạng tiêu biểu đang được sử dụng rộng rãi ngoài thực tế để rút ra bài học thiết kế (Bảng 2.1).",
    )
    add_styled_table(
        doc,
        ["Hệ thống", "Nhu cầu nghiệp vụ", "Dịch vụ cung cấp", "Môi trường vận hành", "Ưu điểm", "Hạn chế"],
        SIMILAR_SYSTEMS,
        caption="Bảng 2.1 So sánh các hệ thống quản lý hạ tầng mạng phổ biến hiện nay",
        col_widths=[2.2, 2.7, 2.7, 2.2, 2.8, 3.4],
        font_size=9.5,
    )
    add_p(
        doc,
        "Nhận xét từ khảo sát: Các phần mềm mã nguồn mở như Zabbix hay NetBox rất mạnh ở từng mảng riêng lẻ (Zabbix mạnh về giám sát, NetBox mạnh về kiểm kê & IPAM) nhưng lại tách rời nhau; trong khi các bộ thương mại như SolarWinds có chi phí bản quyền quá cao. Do đó, hướng đi phù hợp cho Học viện là xây dựng một hệ thống hợp nhất gọn nhẹ (All-in-One), kết hợp 6 nhóm nghiệp vụ cốt lõi (Kiểm kê & Topology, IPAM/VLAN, Giám sát & Cảnh báo, Sự cố & Bảo trì, Sao lưu cấu hình có SHA-256, Báo cáo SLA & Kiểm toán) trên cùng một nền tảng Web và CSDL thống nhất.",
    )

    add_h2(doc, "2.2 Mục tiêu hệ thống")
    add_p(doc, "Hệ thống KMA-NetInfra hướng tới các mục tiêu trọng tâm sau (bám sát mục tiêu M1–M5 của Lời mở đầu):")
    add_bullet(doc, "Quản lý tập trung 100% danh mục thiết bị mạng, vị trí tòa nhà/tủ rack, cổng giao diện và tự động dựng sơ đồ Topology phân tầng trực quan.", bold_prefix="Chuẩn hóa tài sản và sơ đồ mạng: ")
    add_bullet(doc, "Quy hoạch VLAN và dải mạng Subnet chặt chẽ, tự động kiểm tra chồng lấn CIDR, chống trùng IP và hiển thị bản đồ lưới IP trực quan.", bold_prefix="Kiểm soát địa chỉ IP không xung đột: ")
    add_bullet(doc, "Giám sát chủ động tải CPU, RAM, độ trễ, mất gói theo chu kỳ nền, tự động phát sinh/đóng cảnh báo và chuyển đổi nhanh thành phiếu sự cố.", bold_prefix="Giám sát chủ động và rút ngắn MTTR: ")
    add_bullet(doc, "Quản lý vòng đời phiếu sự cố theo máy trạng thái rõ ràng và điều phối lịch bảo trì có tự động tạm dừng cảnh báo giả.", bold_prefix="Minh bạch quy trình vận hành: ")
    add_bullet(doc, "Bảo vệ cấu hình thiết bị bằng mã băm SHA-256, so sánh khác biệt từng dòng (Diff) và ghi nhật ký kiểm toán đầy đủ gắn với phân quyền 5 vai trò RBAC.", bold_prefix="Đảm bảo an toàn và toàn vẹn: ")

    add_h2(doc, "2.3 Phạm vi hệ thống")
    add_h3(doc, "2.3.1 Người dùng cuối (End Users)")
    add_p(doc, "Hệ thống phục vụ 05 nhóm người dùng cuối với phạm vi quyền hạn tách biệt theo mô hình RBAC như trình bày tại Bảng 2.2.")
    add_styled_table(
        doc,
        ["Nhóm người dùng (Vai trò)", "Tài khoản mẫu", "Nhiệm vụ và quyền hạn chính trong KMA-NetInfra"],
        [
            ("Quản trị viên hệ thống (ADMIN)", "admin", "Toàn quyền trên tất cả phân hệ; quản lý tài khoản người dùng, phân quyền, khóa/mở khóa và tra cứu nhật ký kiểm toán."),
            ("Kỹ sư mạng (ENGINEER)", "neteng", "Quản lý thiết bị, cổng, liên kết Topology; quy hoạch VLAN/Subnet/IPAM; cấu hình luật cảnh báo; phân công/đóng phiếu sự cố; lập lịch bảo trì; sao lưu & khôi phục cấu hình."),
            ("Nhân viên vận hành NOC (OPERATOR)", "noc", "Theo dõi bảng giám sát thời gian thực; kích hoạt thu thập telemetry; xác nhận/đóng/leo thang cảnh báo thành phiếu sự cố; cập nhật phiếu được giao; cấp phát/thu hồi IP; chụp sao lưu cấu hình."),
            ("Lãnh đạo Trung tâm CNTT (LEADER)", "leader", "Quyền chỉ đọc (Read-only) toàn bộ hệ thống; xem sơ đồ Topology, Dashboard KPI, báo cáo độ sẵn sàng SLA, xuất CSV và xem nhật ký kiểm toán."),
            ("Cán bộ / Giảng viên / Sinh viên (USER)", "staff", "Xem tình trạng tổng quan mạng Học viện; gửi phiếu báo cáo sự cố mạng (mất Wi-Fi, lỗi phòng Lab...) và theo dõi tiến độ các phiếu do mình tạo."),
        ],
        caption="Bảng 2.2 Phân loại nhóm người dùng cuối (End Users) và quyền hạn trong hệ thống",
        col_widths=[4.2, 2.3, 9.5],
        font_size=11,
    )

    add_h3(doc, "2.3.2 Các bên liên quan (Stakeholders)")
    add_styled_table(
        doc,
        ["Bên liên quan", "Vai trò và mối quan tâm chính"],
        [
            ("Ban Giám đốc Học viện & Lãnh đạo TT CNTT", "Quan tâm đến độ ổn định mạng (SLA ≥ 99,5% cho thiết bị lõi), hiệu quả đầu tư thiết bị và báo cáo minh bạch."),
            ("Tổ Hạ tầng mạng & Phòng NOC", "Trực tiếp sử dụng hệ thống hằng ngày; cần giao diện nhanh, cảnh báo chính xác, giảm thao tác thủ công và rút ngắn thời gian xử lý sự cố."),
            ("Khoa ATTT, Khoa CNTT & các phòng ban", "Cần hạ tầng phòng Lab, giảng đường và Wi-Fi ổn định, kênh phản ánh sự cố rõ ràng và được xử lý kịp thời."),
            ("Tổ An toàn thông tin / Kiểm toán nội bộ", "Yêu cầu hệ thống phân quyền chặt chẽ, bảo vệ mật khẩu an toàn, lưu vết Audit Log đầy đủ và kiểm tra toàn vẹn cấu hình."),
        ],
        caption="Bảng 2.3 Các bên liên quan (Stakeholders) và mối quan tâm chính",
        col_widths=[5.2, 10.8],
        font_size=11,
    )

    add_h3(doc, "2.3.3 Kiến trúc tổng thể hệ thống (Overall System Architecture)")
    add_p(
        doc,
        "KMA-NetInfra được tổ chức theo kiến trúc phân tầng hiện đại gồm 4 tầng chính (Presentation – Controllers/Security – Services – Repositories/Database) kết hợp với một luồng nền giám sát (MonitoringPoller) chạy song song. Cách tổ chức này giúp tách biệt hoàn toàn giao diện hiển thị, kiểm soát bảo mật, nghiệp vụ xử lý và lưu trữ dữ liệu, rất thuận lợi cho sinh viên bảo trì và mở rộng (Hình 2.1).",
    )
    add_figure(doc, os.path.join(IMG, "fig_2_1_overall_architecture.png"), "Hình 2.1 Kiến trúc tổng thể hệ thống KMA-NetInfra", width_cm=15.5)

    add_h2(doc, "2.4 Tổng kết chương 2")
    add_p(
        doc,
        "Chương 2 đã hoàn thành mục tiêu M1 bằng cách khảo sát thực trạng quản lý hạ tầng mạng tại Học viện Kỹ thuật Mật mã, so sánh chi tiết 05 hệ thống thực tế (Zabbix, NetBox, SolarWinds NPM, PRTG, LibreNMS) và xác định rõ mục tiêu, 05 nhóm người dùng cuối, các bên liên quan cùng kiến trúc tổng thể 4 tầng của KMA-NetInfra. Trên cơ sở đó, Chương 3 sẽ đi sâu vào xác định chi tiết các quy trình nghiệp vụ và mô hình ca sử dụng.",
    )


def build_chapter_3(doc):
    add_chapter(doc, "CHƯƠNG 3 XÁC ĐỊNH YÊU CẦU")

    add_h2(doc, "3.1 Các quy trình nghiệp vụ")
    add_h3(doc, "3.1.1 Mô tả các quy trình nghiệp vụ dưới dạng văn bản")
    add_p(doc, "Hệ thống KMA-NetInfra chuẩn hóa 06 quy trình nghiệp vụ cốt lõi trong hoạt động vận hành hạ tầng mạng tại Học viện:")
    add_bullet(doc, "Khi tiếp nhận thiết bị mới hoặc thay đổi vị trí lắp đặt, Kỹ sư mạng khai báo thông số (hostname, mã tài sản, IP quản lý, loại thiết bị, tủ rack). Hệ thống kiểm tra hợp lệ và chống trùng lặp; sau khi lưu sẽ khởi tạo cổng giao diện, khai báo liên kết lên Topology, chụp bản cấu hình gốc và đưa vào danh sách giám sát. Khi thiết bị hết vòng đời, hệ thống chuyển trạng thái 'retired' (xóa mềm) để giữ lịch sử kiểm toán.", bold_prefix="Quy trình 1 — Quản lý và kiểm kê vòng đời thiết bị mạng: ")
    add_bullet(doc, "Kỹ sư mạng tạo VLAN (1–4094) theo từng đơn vị, sau đó khai báo Subnet (CIDR, gateway) gắn với VLAN đó. Hệ thống tự kiểm tra không chồng lấn dải mạng. Khi có nhu cầu cấp IP cho máy chủ/phòng Lab, hệ thống gợi ý IP trống kế tiếp, kiểm tra không trùng gateway/network/broadcast và đánh dấu 'allocated'; khi không còn dùng sẽ thu hồi về 'free'.", bold_prefix="Quy trình 2 — Quy hoạch VLAN, Subnet và cấp phát IP (IPAM): ")
    add_bullet(doc, "Luồng nền MonitoringPoller định kỳ 30 giây thu thập CPU, RAM, độ trễ, mất gói và đối chiếu với các luật ngưỡng đang bật. Nếu vượt ngưỡng sẽ tự động sinh cảnh báo (không sinh trùng nếu đã mở). Nhân viên NOC xác nhận cảnh báo; nếu cần xử lý sâu sẽ tạo phiếu sự cố và bàn giao Kỹ sư mạng xử lý qua vòng đời open → assigned → in_progress → resolved → closed.", bold_prefix="Quy trình 3 — Giám sát, cảnh báo và xử lý sự cố (Incident Management): ")
    add_bullet(doc, "Trước khi nâng cấp firmware hoặc bảo dưỡng phần cứng, Kỹ sư mạng lập lịch bảo trì kèm kiểm tra chống trùng giờ. Khi bắt đầu bảo trì, thiết bị tự chuyển trạng thái 'maintenance' để tạm dừng cảnh báo giả; khi hoàn tất, thiết bị trở về 'active'.", bold_prefix="Quy trình 4 — Lập lịch và điều phối bảo trì thiết bị: ")
    add_bullet(doc, "Trước và sau khi thay đổi cấu hình thiết bị, Kỹ sư mạng chụp bản sao lưu (running-config). Hệ thống tính mã băm SHA-256 lưu cùng phiên bản. Khi cần kiểm tra thay đổi, hệ thống xác minh toàn vẹn SHA-256 và hiển thị so sánh từng dòng (Side-by-Side Diff); nếu cấu hình lỗi có thể khôi phục về phiên bản trước bằng cách tạo bản mới đánh dấu restore.", bold_prefix="Quy trình 5 — Sao lưu, đối chiếu và khôi phục cấu hình: ")
    add_bullet(doc, "Lãnh đạo Trung tâm CNTT và Quản trị viên xem Dashboard tổng hợp, báo cáo tỷ lệ sẵn sàng SLA theo từng thiết bị, thời gian khắc phục trung bình (MTTR), xuất tệp CSV phục vụ báo cáo giao ban và tra cứu nhật ký kiểm toán mọi thao tác.", bold_prefix="Quy trình 6 — Thống kê báo cáo SLA và kiểm toán hệ thống: ")

    add_h3(doc, "3.1.2 Mô hình hóa các quy trình nghiệp vụ bằng biểu đồ hoạt động UML")
    add_p(doc, "Bốn quy trình nghiệp vụ trọng tâm có nhiều nhánh rẽ và sự phối hợp giữa nhiều vai trò được mô hình hóa bằng Biểu đồ hoạt động UML phân làn (Swimlane Activity Diagrams) dưới đây.")
    add_figure(doc, os.path.join(IMG, "fig_3_1_act_device_lifecycle.png"), "Hình 3.1 Biểu đồ hoạt động UML: Quy trình quản lý và kiểm kê thiết bị mạng", width_cm=13.8)
    add_figure(doc, os.path.join(IMG, "fig_3_2_act_ipam_allocation.png"), "Hình 3.2 Biểu đồ hoạt động UML: Quy trình quy hoạch VLAN, Subnet và cấp phát IP", width_cm=13.8)
    add_figure(doc, os.path.join(IMG, "fig_3_3_act_monitoring_incident.png"), "Hình 3.3 Biểu đồ hoạt động UML: Quy trình giám sát, cảnh báo và xử lý sự cố", width_cm=14.8)
    add_figure(doc, os.path.join(IMG, "fig_3_4_act_config_backup.png"), "Hình 3.4 Biểu đồ hoạt động UML: Quy trình sao lưu, so sánh và khôi phục cấu hình", width_cm=13.5)

    add_h2(doc, "3.2 Các mô hình ca sử dụng")
    add_h3(doc, "3.2.1 Biểu đồ ca sử dụng mức tổng quát")
    add_p(
        doc,
        "Biểu đồ ca sử dụng mức tổng quát (Hình 3.5) khái quát toàn bộ 14 ca sử dụng (UC01–UC14) của hệ thống KMA-NetInfra cùng mối quan hệ tương tác với 05 tác nhân (Actor) tương ứng 05 vai trò RBAC. Cách bố trí tác nhân hai bên giúp nhìn rõ ngay phạm vi chức năng của từng nhóm người dùng khi thuyết trình.",
    )
    add_figure(doc, os.path.join(IMG, "fig_3_5_uc_general.png"), "Hình 3.5 Biểu đồ ca sử dụng mức tổng quát của hệ thống KMA-NetInfra", width_cm=12.5)

    add_h3(doc, "3.2.2 Các biểu đồ ca sử dụng mức chi tiết")
    add_p(
        doc,
        "Để làm rõ các quan hệ bao hàm (<<include>>) và mở rộng (<<extend>>) trong từng nhóm nghiệp vụ, hệ thống được tách thành 03 biểu đồ ca sử dụng mức chi tiết (Hình 3.6 đến Hình 3.8).",
    )
    add_figure(doc, os.path.join(IMG, "fig_3_6_uc_asset_ipam.png"), "Hình 3.6 Biểu đồ ca sử dụng mức chi tiết: Phân hệ Thiết bị, Topology và IPAM", width_cm=15.0)
    add_figure(doc, os.path.join(IMG, "fig_3_7_uc_monitoring_incident.png"), "Hình 3.7 Biểu đồ ca sử dụng mức chi tiết: Phân hệ Giám sát, Cảnh báo, Sự cố và Bảo trì", width_cm=15.0)
    add_figure(doc, os.path.join(IMG, "fig_3_8_uc_backup_report_admin.png"), "Hình 3.8 Biểu đồ ca sử dụng mức chi tiết: Phân hệ Cấu hình, Báo cáo và Quản trị", width_cm=15.0)

    add_h3(doc, "3.2.3 Đặc tả chi tiết các ca sử dụng")
    add_p(
        doc,
        "Toàn bộ 14 ca sử dụng của hệ thống (UC01 đến UC14) được đặc tả chi tiết theo đúng mẫu bảng 8 thành phần (Use Case, Actor, Brief Description, Pre-Conditions, Basic Flows, Alternative Flows, Post-Conditions, Special Requirements) quy định trong yêu cầu đồ án môn học (Bảng 3.1 đến Bảng 3.14).",
    )
    for idx, uc in enumerate(USE_CASES, 1):
        add_usecase_table(doc, uc, f"Bảng 3.{idx} Đặc tả ca sử dụng {uc['name']}")

    add_h2(doc, "3.3 Các đặc tả bổ sung")
    add_h3(doc, "3.3.1 Các yêu cầu phi chức năng")
    add_styled_table(
        doc,
        ["Nhóm yêu cầu", "Chỉ tiêu cụ thể"],
        [
            ("Hiệu năng (Performance)", "Thời gian phản hồi các API tra cứu thông thường < 300 ms với dữ liệu 20–200 thiết bị và hàng nghìn mẫu telemetry; luồng thu thập nền không gây treo giao diện web."),
            ("An toàn & Bảo mật (Security)", "Băm mật khẩu bằng PBKDF2-SHA256 kèm salt ngẫu nhiên 16 byte; cookie phiên bật HttpOnly & SameSite=Lax; khóa đăng nhập 5 phút sau 5 lần sai; truy vấn SQL tham số hóa 100% chống SQL Injection; kiểm soát chặt phân quyền RBAC trên mọi API; kiểm tra toàn vẹn cấu hình bằng SHA-256."),
            ("Độ tin cậy & Toàn vẹn (Reliability)", "Cơ sở dữ liệu bật PRAGMA foreign_keys = ON và chế độ WAL; xóa thiết bị theo cơ chế xóa mềm (retired) để bảo toàn lịch sử sự cố và kiểm toán."),
            ("Khả năng sử dụng (Usability)", "Giao diện tiếng Việt hoàn toàn, bố cục NOC trực quan theo mã màu trạng thái (xanh/vàng/đỏ), hoạt động 100% offline không phụ thuộc CDN mạng ngoài."),
            ("Khả năng bảo trì & Mở rộng", "Tổ chức mã nguồn theo kiến trúc phân tầng rõ ràng (Controllers – Services – Repositories – Engine), dễ dàng nâng cấp từ SQLite sang PostgreSQL hoặc bổ sung giao thức SNMPv3 thật."),
        ],
        caption="Bảng 3.15 Các yêu cầu phi chức năng của hệ thống KMA-NetInfra",
        col_widths=[4.6, 11.4],
        font_size=11,
    )

    add_h3(doc, "3.3.2 Các yêu cầu hệ thống")
    add_styled_table(
        doc,
        ["Hạng mục", "Yêu cầu tối thiểu", "Môi trường triển khai thực tế của đồ án"],
        [
            ("Máy chủ ứng dụng", "CPU 2 nhân, RAM 2 GB, Ổ cứng trống 500 MB", "Windows 10/11 hoặc Linux, RAM ≥ 4 GB"),
            ("Nền tảng thực thi", "Python 3.10 trở lên", "Python 3.14.7, Flask 3.x, Werkzeug, Jinja2"),
            ("Hệ quản trị CSDL", "SQLite 3 (tích hợp sẵn trong Python)", "SQLite 3 chế độ WAL (tệp data/kma_netinfra.db)"),
            ("Trình duyệt máy khách", "Chrome / Edge / Firefox phiên bản hỗ trợ ES6 & SVG", "Google Chrome / Microsoft Edge (độ phân giải ≥ 1280×720)"),
            ("Công cụ mô hình hóa", "Công cụ hỗ trợ chuẩn UML 2.5", "PlantUML 1.2024.7 + Graphviz 16.1.3"),
        ],
        caption="Bảng 3.16 Yêu cầu hệ thống về phần cứng, phần mềm và môi trường vận hành",
        col_widths=[4.0, 5.8, 6.2],
        font_size=11,
    )

    add_h2(doc, "3.4 Tổng kết chương 3")
    add_p(
        doc,
        "Chương 3 đã đáp ứng đầy đủ mục tiêu M2: mô tả 06 quy trình nghiệp vụ cốt lõi kèm 04 biểu đồ hoạt động UML phân làn, xây dựng hệ thống biểu đồ ca sử dụng từ mức tổng quát đến chi tiết, đặc tả đầy đủ toàn bộ 14 ca sử dụng theo mẫu bảng chuẩn và liệt kê rõ các yêu cầu phi chức năng cùng yêu cầu hệ thống. Toàn bộ đặc tả này là đầu vào trực tiếp cho pha Phân tích hướng đối tượng ở Chương 4.",
    )


def build_chapter_4(doc):
    add_chapter(doc, "CHƯƠNG 4 PHÂN TÍCH HỆ THỐNG")

    add_h2(doc, "4.1 Phân tích kiến trúc")
    add_h3(doc, "4.1.1 Kiến trúc hệ thống theo mô hình Biên – Điều khiển – Thực thể (BCE)")
    add_p(
        doc,
        "Trong pha phân tích hướng đối tượng, hệ thống được cấu trúc theo mô hình BCE (Boundary – Control – Entity) gồm ba nhóm lớp phân tích: (1) Lớp Biên (<<boundary>>) đảm nhiệm giao tiếp với người dùng qua các biểu mẫu và màn hình hiển thị (LoginForm, DeviceForm, TopologyView, IpamForm, MonitoringView, BackupDiffView...); (2) Lớp Điều khiển (<<control>>) điều phối luồng nghiệp vụ và quy tắc kiểm tra (AuthControl, AssetControl, IpamControl, MonitoringControl, IncidentControl, BackupControl, ReportControl); (3) Lớp Thực thể (<<entity>>) biểu diễn dữ liệu bền vững của miền bài toán. Mô hình phân tầng BCE giúp cô lập thay đổi giao diện khỏi nghiệp vụ lõi (Hình 4.1).",
    )
    add_figure(doc, os.path.join(IMG, "fig_4_1_layered_architecture.png"), "Hình 4.1 Kiến trúc phân tích theo mô hình Biên – Điều khiển – Thực thể (BCE)", width_cm=15.0)

    add_h3(doc, "4.1.2 Mô hình miền (Domain Model)")
    add_p(
        doc,
        "Mô hình miền (Hình 4.2) biểu diễn các khái niệm nghiệp vụ trọng tâm của bài toán Quản lý hạ tầng mạng Học viện Kỹ thuật Mật mã cùng thuộc tính chính và bản số (multiplicity) giữa chúng. Điểm nhấn của mô hình là thực thể trung tâm NetworkDevice kết nối đồng thời tới 4 nhóm nghiệp vụ: không gian vật lý (Location – Rack – Interface – NetworkLink), quy hoạch địa chỉ (VLAN – Subnet – IPAddress), giám sát – sự cố – bảo trì (MetricSample – AlertRule – Alert – IncidentTicket – MaintenanceSchedule) và quản lý cấu hình – kiểm toán (ConfigBackup – User – AuditLog).",
    )
    add_figure(doc, os.path.join(IMG, "fig_4_2_domain_model.png"), "Hình 4.2 Biểu đồ mô hình miền (Domain Model) của hệ thống KMA-NetInfra", width_cm=15.6)

    add_h2(doc, "4.2 Phân tích ca sử dụng")
    add_h3(doc, "4.2.1 Các hiện thực hóa ca sử dụng (Biểu đồ tuần tự pha phân tích)")
    add_p(
        doc,
        "Để kiểm chứng sự phối hợp giữa các lớp Biên, Điều khiển và Thực thể trong các kịch bản nghiệp vụ phức tạp nhất, nhóm xây dựng 03 biểu đồ tuần tự pha phân tích đại diện cho ba nghiệp vụ cốt lõi: Cấp phát địa chỉ IP (Hình 4.3), Giám sát ngưỡng cảnh báo & leo thang phiếu sự cố (Hình 4.4), và Sao lưu – So sánh – Khôi phục cấu hình thiết bị (Hình 4.5).",
    )
    add_figure(doc, os.path.join(IMG, "fig_4_3_seq_analysis_ipam.png"), "Hình 4.3 Biểu đồ tuần tự pha phân tích: Cấp phát địa chỉ IP và gán VLAN", width_cm=14.8)
    add_figure(doc, os.path.join(IMG, "fig_4_4_seq_analysis_incident.png"), "Hình 4.4 Biểu đồ tuần tự pha phân tích: Giám sát ngưỡng cảnh báo và tạo phiếu sự cố", width_cm=15.2)
    add_figure(doc, os.path.join(IMG, "fig_4_5_seq_analysis_backup.png"), "Hình 4.5 Biểu đồ tuần tự pha phân tích: Sao lưu, so sánh và khôi phục cấu hình", width_cm=14.8)

    add_h3(doc, "4.2.2 Các cơ chế phân tích (Analysis Mechanisms)")
    add_p(
        doc,
        "Cơ chế phân tích mô tả các giải pháp kỹ thuật dùng chung ở mức khái niệm nhằm đáp ứng các yêu cầu phi chức năng đã nêu ở Chương 3 mà chưa ràng buộc vào công nghệ cài đặt cụ thể (Bảng 4.1).",
    )
    add_styled_table(
        doc,
        ["Cơ chế phân tích", "Vai trò trong hệ thống", "Đặc trưng cốt lõi cần đảm bảo"],
        ANALYSIS_MECHANISMS,
        caption="Bảng 4.1 Mô tả các cơ chế phân tích (Analysis Mechanisms)",
        col_widths=[4.2, 5.8, 6.0],
        font_size=11,
    )

    add_h2(doc, "4.3 Tổng kết chương 4")
    add_p(
        doc,
        "Chương 4 đã hoàn thành mục tiêu M3: chuyển hóa các yêu cầu ở Chương 3 thành kiến trúc phân tích BCE, mô hình miền hoàn chỉnh với đầy đủ thực thể và bản số, 03 biểu đồ tuần tự pha phân tích cho các luồng nghiệp vụ trọng tâm và 05 cơ chế phân tích dùng chung. Kết quả này tạo tiền đề trực tiếp để Chương 5 thiết kế chi tiết ở mức lớp, gói, tiến trình và cơ sở dữ liệu.",
    )


def build_chapter_5(doc):
    add_chapter(doc, "CHƯƠNG 5 THIẾT KẾ HỆ THỐNG")

    add_h2(doc, "5.1 Các hệ thống con và các giao diện")
    add_p(
        doc,
        "Từ kiến trúc phân tích ở Chương 4, hệ thống được phân rã thành 07 hệ thống con (Subsystems) có tính gắn kết cao và liên kết lỏng lẻo thông qua các giao diện dịch vụ tường minh (IAuthService, IAssetService, IIpamService, IMonitoringService, IIncidentService, IBackupReportService và IRepositoryDAL). Biểu đồ thành phần UML (Hình 5.1) thể hiện rõ giao diện cung cấp (provided) và giao diện yêu cầu (required) giữa các phân hệ.",
    )
    add_figure(doc, os.path.join(IMG, "fig_5_1_component_subsystems.png"), "Hình 5.1 Biểu đồ thành phần UML: Các hệ thống con và giao diện", width_cm=15.0)

    add_h2(doc, "5.2 Các gói thiết kế và mối quan hệ giữa chúng")
    add_p(
        doc,
        "Các hệ thống con được ánh xạ 1-1 sang cấu trúc gói mã nguồn Python trong thư mục app/ (Hình 5.2). Mối quan hệ phụ thuộc tuân thủ nghiêm ngặt quy tắc một chiều từ trên xuống: Presentation (templates/static) → Controllers → Security & Services → Models (Repositories) → Core/Database, đảm bảo không có phụ thuộc vòng (circular dependency) và rất dễ kiểm thử đơn vị.",
    )
    add_figure(doc, os.path.join(IMG, "fig_5_2_package_diagram.png"), "Hình 5.2 Biểu đồ gói thiết kế UML và mối quan hệ phụ thuộc", width_cm=14.6)

    add_h2(doc, "5.3 Các cơ chế thiết kế và cơ chế triển khai tương ứng")
    add_p(
        doc,
        "Bảng 5.1 trình bày ánh xạ chi tiết từ 05 cơ chế phân tích (Chương 4) sang các cơ chế thiết kế và công nghệ triển khai cụ thể trong mã nguồn dự án KMA-NetInfra.",
    )
    add_styled_table(
        doc,
        ["Cơ chế phân tích", "Cơ chế thiết kế", "Cơ chế triển khai cụ thể trong KMA-NetInfra"],
        DESIGN_IMPL_MECHANISMS,
        caption="Bảng 5.1 Ánh xạ từ Cơ chế phân tích sang Cơ chế thiết kế và Cơ chế triển khai",
        col_widths=[3.4, 4.8, 7.8],
        font_size=10.5,
    )

    add_h2(doc, "5.4 Mô hình tiến trình của hệ thống")
    add_p(
        doc,
        "Mô hình tiến trình và triển khai (Hình 5.3) mô tả cách hệ thống vận hành đồng thời trong thực tế: tiến trình chính Flask WSGI (run.py) lắng nghe trên cổng 5055 phục vụ đồng thời các yêu cầu HTTP/REST từ trình duyệt người dùng; song song đó, một luồng nền MonitoringPoller (daemon thread) chạy độc lập theo chu kỳ 30 giây để thu thập telemetry và đánh giá luật cảnh báo. Hai luồng chia sẻ an toàn tệp cơ sở dữ liệu SQLite nhờ chế độ ghi đồng thời WAL (Write-Ahead Logging).",
    )
    add_figure(doc, os.path.join(IMG, "fig_5_3_process_deployment.png"), "Hình 5.3 Mô hình tiến trình và triển khai hệ thống KMA-NetInfra", width_cm=15.0)

    add_h2(doc, "5.5 Các biểu đồ tuần tự pha thiết kế")
    add_p(
        doc,
        "Khác với pha phân tích chỉ dừng ở các lớp khái niệm BCE, biểu đồ tuần tự pha thiết kế chi tiết hóa chính xác tên tệp, tên lớp, phương thức, mã lỗi HTTP và câu lệnh SQL thực thi. Hình 5.4 minh họa luồng thêm thiết bị mạng mới có kiểm tra RBAC và chống trùng lặp; Hình 5.5 minh họa chu kỳ thu thập telemetry và tự động mở/đóng cảnh báo của luồng nền MonitoringPoller.",
    )
    add_figure(doc, os.path.join(IMG, "fig_5_4_seq_design_device.png"), "Hình 5.4 Biểu đồ tuần tự pha thiết kế: Thêm thiết bị mạng mới", width_cm=15.2)
    add_figure(doc, os.path.join(IMG, "fig_5_5_seq_design_monitoring.png"), "Hình 5.5 Biểu đồ tuần tự pha thiết kế: Chu kỳ thu thập telemetry và đánh giá cảnh báo", width_cm=15.2)

    add_h2(doc, "5.6 Các biểu đồ lớp ngữ cảnh cho các hệ thống con")
    add_p(
        doc,
        "Biểu đồ lớp ngữ cảnh thiết kế chi tiết hóa các thuộc tính, kiểu dữ liệu, phạm vi truy cập (+ public, - private) và chữ ký phương thức của các lớp dịch vụ (Service) cùng lớp truy cập dữ liệu (Repository) cho hai cụm phân hệ chính (Hình 5.6 và Hình 5.7).",
    )
    add_figure(doc, os.path.join(IMG, "fig_5_6_class_asset_ipam.png"), "Hình 5.6 Biểu đồ lớp ngữ cảnh thiết kế: Phân hệ Tài sản mạng, Topology và IPAM", width_cm=15.0)
    add_figure(doc, os.path.join(IMG, "fig_5_7_class_monitoring_incident.png"), "Hình 5.7 Biểu đồ lớp ngữ cảnh thiết kế: Phân hệ Giám sát, Sự cố, Sao lưu và Bảo mật", width_cm=15.0)

    add_h2(doc, "5.7 Thiết kế cơ sở dữ liệu")
    add_p(
        doc,
        "Cơ sở dữ liệu quan hệ của KMA-NetInfra gồm 16 bảng chuẩn hóa ở dạng chuẩn 3NF, đầy đủ khóa chính (PK), khóa ngoại (FK), ràng buộc duy nhất (UNIQUE), ràng buộc miền giá trị (CHECK) và chỉ mục tối ưu truy vấn chuỗi thời gian trên monitoring_metrics(device_id, collected_at). Sơ đồ ERD tổng thể được trình bày ở Hình 5.8 và bảng đặc tả tóm tắt 16 bảng ở Bảng 5.2.",
    )
    add_figure(doc, os.path.join(IMG, "fig_5_8_erd_database.png"), "Hình 5.8 Sơ đồ thiết kế cơ sở dữ liệu quan hệ (ERD 16 bảng)", width_cm=15.6)
    add_styled_table(
        doc,
        ["Tên bảng", "Khóa chính", "Các cột chính và khóa ngoại", "Chức năng lưu trữ"],
        DB_TABLES_SUMMARY,
        caption="Bảng 5.2 Đặc tả tóm tắt lược đồ cơ sở dữ liệu quan hệ (16 bảng)",
        col_widths=[3.0, 1.8, 6.4, 4.8],
        font_size=9.5,
    )

    add_h2(doc, "5.8 Bản mẫu các giao diện")
    add_p(
        doc,
        "Thay vì chỉ dừng ở bản vẽ phác thảo tĩnh (wireframe), toàn bộ giao diện người dùng của KMA-NetInfra đã được thiết kế và hiện thực hóa hoàn chỉnh bằng HTML5, CSS3, JavaScript và SVG thuần với tông màu Xanh Navy kết hợp Đỏ đặc trưng Học viện Kỹ thuật Mật mã. Dưới đây là 09 màn hình thực tế chụp trực tiếp từ hệ thống đang vận hành (Hình 5.9 đến Hình 5.17).",
    )
    ui_figs = [
        ("ui_01_login.png", "Hình 5.9 Giao diện đăng nhập hệ thống và chọn tài khoản phân quyền RBAC"),
        ("ui_02_dashboard.png", "Hình 5.10 Giao diện Tổng quan NOC (Dashboard KPIs, Top CPU và Cảnh báo gần đây)"),
        ("ui_03_topology.png", "Hình 5.11 Giao diện Sơ đồ Topology phân tầng mạng Học viện Kỹ thuật Mật mã"),
        ("ui_04_devices.png", "Hình 5.12 Giao diện Quản lý và kiểm kê thiết bị hạ tầng mạng"),
        ("ui_05_ipam.png", "Hình 5.13 Giao diện Quản lý IPAM, danh mục VLAN, Subnet và bản đồ lưới IP"),
        ("ui_06_monitoring_alerts.png", "Hình 5.14 Giao diện Giám sát hiệu năng thời gian thực, Cảnh báo và Luật ngưỡng"),
        ("ui_07_incidents_maintenance.png", "Hình 5.15 Giao diện Quản lý vòng đời phiếu sự cố hạ tầng mạng"),
        ("ui_08_backups_diff.png", "Hình 5.16 Giao diện Sao lưu, kiểm tra toàn vẹn SHA-256 và so sánh cấu hình (Diff)"),
        ("ui_09_reports_audit.png", "Hình 5.17 Giao diện Báo cáo SLA, chỉ số MTTR và xuất dữ liệu CSV"),
    ]
    for fname, cap in ui_figs:
        add_figure(doc, os.path.join(SHOT, fname), cap, width_cm=15.0)

    add_h2(doc, "5.9 Tổng kết chương 5")
    add_p(
        doc,
        "Chương 5 đã hoàn thành trọn vẹn mục tiêu M4 với đầy đủ 08 hạng mục thiết kế bắt buộc của đồ án môn học: hệ thống con và giao diện, biểu đồ gói thiết kế, bảng ánh xạ cơ chế thiết kế – triển khai, mô hình tiến trình triển khai, các biểu đồ tuần tự thiết kế, biểu đồ lớp ngữ cảnh, thiết kế CSDL 16 bảng và 09 giao diện thực tế trực quan. Chương 6 tiếp theo sẽ trình bày quá trình hiện thực hóa mã nguồn và kết quả kiểm thử nghiệm thu.",
    )


def build_chapter_6(doc):
    add_chapter(doc, "CHƯƠNG 6 TRIỂN KHAI, KIỂM THỬ VÀ NGHIỆM THU HỆ THỐNG")

    add_h2(doc, "6.1 Tổ chức mã nguồn và môi trường triển khai")
    add_p(
        doc,
        "Hệ thống KMA-NetInfra được xây dựng hoàn chỉnh trong thư mục d:\\PTTK\\kma-netinfra\\ bằng ngôn ngữ Python 3.14 kết hợp khung ứng dụng Flask và SQLite 3. Cấu trúc mã nguồn bám sát 100% Biểu đồ gói thiết kế ở Hình 5.2, giúp người chấm hoặc sinh viên dễ dàng đối chiếu từng lớp thiết kế với tệp mã nguồn thực tế:",
    )
    add_code_block(
        doc,
        "kma-netinfra/\n"
        "├── app/\n"
        "│   ├── __init__.py, config.py, database.py, errors.py, utils.py\n"
        "│   ├── controllers/  (web_controller.py, api_controller.py)\n"
        "│   ├── security/     (auth.py — PBKDF2-SHA256, RBAC, Audit Log)\n"
        "│   ├── services/     (auth, asset, ipam, monitoring, incident, maintenance, backup, report)\n"
        "│   ├── models/       (repositories.py — 16 lớp Repository)\n"
        "│   ├── engine/       (poller.py — MonitoringPoller luồng nền 30s)\n"
        "│   ├── templates/    (index.html)\n"
        "│   └── static/       (css/style.css, js/app.js)\n"
        "├── database/         (schema.sql, seed_kma.py)\n"
        "├── tests/            (test_kma_netinfra.py — 24 ca kiểm thử tự động)\n"
        "└── run.py, run.bat, requirements.txt, README.md",
    )

    add_h2(doc, "6.2 Kết quả hiện thực hóa các phân hệ và dữ liệu mẫu KMA")
    add_p(
        doc,
        "Khi khởi chạy bằng lệnh python run.py (hoặc nhấp đúp run.bat), hệ thống tự động khởi tạo tệp cơ sở dữ liệu và nạp bộ dữ liệu mẫu mô phỏng sát thực tế hạ tầng Học viện Kỹ thuật Mật mã gồm: 05 khu vực (Trung tâm Dữ liệu DC-KMA, Tòa TA1, Tòa TA2, Phòng Lab TB, Khu KTX–Thư viện), 06 tủ rack, 20 thiết bị mạng phân theo 5 tầng (2 Router biên VNPT/Viettel, 2 Tường lửa FortiGate HA, 2 Core Switch Catalyst 9500, 4 Distribution Switch, 5 Access Switch, 1 WLC, 2 Access Point, 2 Máy chủ AD/DNS & LMS/RADIUS), 22 liên kết Topology, 08 VLAN, 08 Subnet với hơn 65 bản ghi IP, 500 mẫu telemetry lịch sử 24 giờ, 10 luật cảnh báo, 10 cảnh báo, 08 phiếu sự cố, 05 lịch bảo trì, 06 bản sao lưu cấu hình kèm mã băm SHA-256 và 05 tài khoản đại diện đủ 05 vai trò RBAC.",
    )

    add_h2(doc, "6.3 Kiểm thử tự động và kết quả nghiệm thu")
    add_p(
        doc,
        "Để chứng minh phần mềm hoạt động đúng đắn theo đúng thiết kế thay vì chỉ chạy thử thủ công, nhóm đã xây dựng bộ kiểm thử tự động gồm 24 ca kiểm thử tích hợp (Integration/API Tests) trong tệp tests/test_kma_netinfra.py sử dụng thư viện unittest của Python. Mỗi ca kiểm thử chạy trên một bản sao cơ sở dữ liệu độc lập. Kết quả chạy thực tế đạt 24/24 ca kiểm thử thành công (100% pass) trong 21,17 giây (Bảng 6.1 và Hình 6.1).",
    )
    add_styled_table(
        doc,
        ["Nhóm ca kiểm thử", "Phân hệ kiểm chứng", "Nội dung kiểm thử chính", "Kết quả"],
        TEST_CASES_TABLE,
        caption="Bảng 6.1 Kết quả kiểm thử tự động các phân hệ của KMA-NetInfra",
        col_widths=[2.4, 3.6, 7.6, 2.4],
        font_size=10.5,
    )
    add_figure(doc, os.path.join(SHOT, "ui_10_test_results.png"), "Hình 6.1 Kết quả thực thi bộ kiểm thử tự động (24/24 ca kiểm thử đạt 100%)", width_cm=15.0)

    add_h2(doc, "6.4 Tổng kết chương 6")
    add_p(
        doc,
        "Chương 6 đã hoàn thành mục tiêu M5 khi chứng minh bản thiết kế hướng đối tượng ở các chương trước được chuyển hóa trọn vẹn thành phần mềm KMA-NetInfra chạy ổn định, đầy đủ chức năng, có dữ liệu mẫu sát thực tế Học viện Kỹ thuật Mật mã và vượt qua 100% bộ 24 ca kiểm thử tự động.",
    )


def build_conclusion_refs_appendix(doc):
    add_chapter(doc, "KẾT LUẬN")
    add_p(
        doc,
        "Đồ án môn học Phân tích Thiết kế Hệ thống Thông tin với Đề tài 27: “Phân tích và thiết kế hệ thống Quản lý hạ tầng mạng của Học viện Kỹ thuật mật mã” đã được nhóm triển khai bài bản từ khâu khảo sát nghiệp vụ, mô hình hóa hướng đối tượng bằng UML 2.5 đến hiện thực hóa và kiểm thử hoàn chỉnh phần mềm KMA-NetInfra.",
    )

    add_sub_label(doc, "Đối chiếu mức độ hoàn thành các mục tiêu ở Lời mở đầu")
    add_p(
        doc,
        "Toàn bộ 05 mục tiêu (M1 đến M5) đề ra trong phần Lời mở đầu đều đã được giải quyết trọn vẹn và có minh chứng cụ thể trong báo cáo cũng như trong sản phẩm nghiệm thu (Bảng K.1).",
    )
    add_styled_table(
        doc,
        ["Mục tiêu ở Lời mở đầu", "Kết quả đạt được trong đồ án", "Minh chứng đối chiếu"],
        [
            ("M1: Khảo sát hiện trạng & các hệ thống tương tự", "Phân tích rõ đặc thù hạ tầng mạng KMA; so sánh 05 hệ thống thực tế (Zabbix, NetBox, SolarWinds, PRTG, LibreNMS); xác định 5 nhóm End Users, Stakeholders và kiến trúc tổng thể.", "Chương 2 (Bảng 2.1–2.3, Hình 2.1)"),
            ("M2: Xác định đầy đủ yêu cầu hệ thống", "Mô tả 06 quy trình nghiệp vụ kèm 04 biểu đồ hoạt động UML; xây dựng biểu đồ Use Case tổng quát và 03 biểu đồ chi tiết; đặc tả đầy đủ 14/14 Use Case theo đúng mẫu 8 dòng; nêu rõ yêu cầu phi chức năng & hệ thống.", "Chương 3 (Hình 3.1–3.8, Bảng 3.1–3.16)"),
            ("M3: Phân tích hướng đối tượng (OOAD)", "Xây dựng kiến trúc phân tích BCE, mô hình miền 17 lớp/thực thể, 03 biểu đồ tuần tự pha phân tích và 05 cơ chế phân tích dùng chung.", "Chương 4 (Hình 4.1–4.5, Bảng 4.1)"),
            ("M4: Thiết kế chi tiết hệ thống & giao diện", "Thiết kế 07 hệ thống con, biểu đồ gói, ánh xạ cơ chế thiết kế–triển khai, mô hình tiến trình, biểu đồ tuần tự thiết kế, biểu đồ lớp ngữ cảnh, CSDL 16 bảng chuẩn 3NF và 09 giao diện thực tế.", "Chương 5 (Hình 5.1–5.17, Bảng 5.1–5.2)"),
            ("M5: Hiện thực hóa 100% phần mềm & kiểm thử", "Xây dựng hoàn chỉnh KMA-NetInfra (Flask + SQLite + SPA offline), nạp đủ dữ liệu hạ tầng KMA, bảo mật RBAC/PBKDF2/SHA-256 và đạt 24/24 ca kiểm thử tự động (100% pass).", "Chương 6 (Bảng 6.1, Hình 6.1) & thư mục kma-netinfra/"),
        ],
        caption="Bảng K.1 Đối chiếu kết quả đạt được với các mục tiêu đặt ra ở Lời mở đầu",
        col_widths=[3.8, 7.6, 4.6],
        font_size=10.5,
    )

    add_sub_label(doc, "Hạn chế còn tồn tại")
    add_p(
        doc,
        "Bên cạnh những kết quả đạt được, nhóm thẳng thắn nhìn nhận ba giới hạn trong phạm vi một đồ án môn học: (1) dữ liệu giám sát telemetry hiện đang sử dụng bộ mô phỏng dao động thực tế thay vì truy vấn trực tiếp qua SNMPv3/NetFlow tới thiết bị Cisco/Fortinet vật lý; (2) cơ sở dữ liệu SQLite rất thuận tiện cho triển khai gọn nhẹ và nghiệm thu nhưng chưa phù hợp khi mở rộng hàng nghìn thiết bị với nhiều máy chủ ứng dụng song song; (3) hệ thống mới gửi cảnh báo trực tiếp trên giao diện NOC, chưa tích hợp kênh thông báo đẩy qua Telegram/Email ngoài hệ thống.",
    )

    add_sub_label(doc, "Hướng phát triển trong tương lai")
    add_p(
        doc,
        "Trong các giai đoạn phát triển tiếp theo, hệ thống có thể dễ dàng nâng cấp nhờ kiến trúc phân tầng đã thiết kế: (1) bổ sung mô-đun thu thập SNMPv3/SSH (Netmiko/PySNMP) để kết nối trực tiếp thiết bị mạng thật và lấy running-config tự động; (2) chuyển tầng lưu trữ sang PostgreSQL kết hợp TimescaleDB/Prometheus cho dữ liệu chuỗi thời gian lớn; (3) tích hợp cảnh báo đa kênh (Telegram Bot, Email) và mô hình học máy phát hiện bất thường lưu lượng mạng sớm.",
    )

    # Tài liệu tham khảo
    add_chapter(doc, "TÀI LIỆU THAM KHẢO", page_break=True)
    for ref in REFERENCES:
        add_p(doc, ref, indent=False, space_after=5)

    # Phụ lục
    add_chapter(doc, "PHỤ LỤC", page_break=True)
    add_h2(doc, "Phụ lục A. Trích yếu lược đồ SQL DDL (database/schema.sql)")
    add_code_block(
        doc,
        "CREATE TABLE IF NOT EXISTS devices (\n"
        "  id INTEGER PRIMARY KEY AUTOINCREMENT,\n"
        "  hostname TEXT NOT NULL UNIQUE, asset_tag TEXT NOT NULL UNIQUE,\n"
        "  device_type TEXT NOT NULL CHECK (device_type IN ('CORE_SWITCH','DISTRIBUTION_SWITCH',\n"
        "    'ACCESS_SWITCH','ROUTER','FIREWALL','WIRELESS_CONTROLLER','ACCESS_POINT','SERVER','LOAD_BALANCER')),\n"
        "  management_ip TEXT NOT NULL UNIQUE, rack_id INTEGER REFERENCES racks(id),\n"
        "  status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','down','maintenance','retired')),\n"
        "  critical_level TEXT NOT NULL DEFAULT 'MEDIUM'\n"
        ");\n"
        "CREATE TABLE IF NOT EXISTS config_backups (\n"
        "  id INTEGER PRIMARY KEY AUTOINCREMENT, device_id INTEGER NOT NULL REFERENCES devices(id),\n"
        "  version_tag TEXT NOT NULL, config_content TEXT NOT NULL,\n"
        "  checksum_sha256 TEXT NOT NULL, created_by INTEGER NOT NULL REFERENCES users(id), created_at TEXT NOT NULL\n"
        ");",
    )

    add_h2(doc, "Phụ lục B. Danh mục nhóm REST API chính của KMA-NetInfra")
    add_styled_table(
        doc,
        ["Nhóm phân hệ", "Các Endpoint tiêu biểu", "Quyền tối thiểu"],
        [
            ("Xác thực & Tài khoản", "POST /api/auth/login, /logout, GET /api/auth/me, CRUD /api/users", "Công khai / ADMIN"),
            ("Thiết bị & Topology", "GET/POST/PUT/DELETE /api/devices, /interfaces, GET /api/topology, /links", "STAFF / ENGINEER"),
            ("IPAM & VLAN", "CRUD /api/vlans, /subnets, GET /api/ipam/next-free, POST /allocate, /release", "STAFF / OPERATOR / ENGINEER"),
            ("Giám sát & Cảnh báo", "GET /api/monitoring/overview, POST /poll, GET /api/alerts, POST /ack, /resolve, /create-ticket", "STAFF / OPERATOR"),
            ("Sự cố & Bảo trì", "GET/POST /api/incidents, POST /assign, /status; GET/POST /api/maintenance", "USER / OPERATOR / ENGINEER"),
            ("Sao lưu & Báo cáo", "GET/POST /api/devices/<id>/backups, GET /backups/diff, POST /restore; GET /api/reports/sla, /export/<kind>.csv", "STAFF / ENGINEER / LEADER"),
        ],
        col_widths=[3.6, 8.8, 3.6],
        font_size=10,
    )

    add_h2(doc, "Phụ lục C. Hướng dẫn cài đặt và chạy nghiệm thu")
    add_p(doc, "1. Mở PowerShell tại thư mục d:\\PTTK\\kma-netinfra\\ và chạy lệnh: python run.py (hoặc nhấp đúp tệp run.bat).", indent=False, space_after=4)
    add_p(doc, "2. Truy cập trình duyệt tại địa chỉ: http://127.0.0.1:5055 và đăng nhập bằng một trong 05 tài khoản mẫu (admin/Admin@123, neteng/NetEng@123, noc/Noc@123, leader/Leader@123, staff/Staff@123).", indent=False, space_after=4)
    add_p(doc, "3. Chạy bộ kiểm thử tự động 24 ca bằng lệnh: python -m unittest discover -s tests -v.", indent=False, space_after=4)
    add_p(doc, "4. Toàn bộ 21 tệp mã nguồn biểu đồ PlantUML (.puml) được lưu tại thư mục d:\\PTTK\\diagrams\\puml\\ để dễ dàng chỉnh sửa và kết xuất lại khi cần.", indent=False, space_after=4)


def main():
    doc = init_document()
    build_covers(doc)
    build_front_matter(doc)
    build_chapter_1(doc)
    build_chapter_2(doc)
    build_chapter_3(doc)
    build_chapter_4(doc)
    build_chapter_5(doc)
    build_chapter_6(doc)
    build_conclusion_refs_appendix(doc)
    doc.save(OUT_DOCX)
    print(f"SAVED REPORT: {OUT_DOCX} ({os.path.getsize(OUT_DOCX):,} bytes)")


if __name__ == "__main__":
    main()
