"""Tạo báo cáo đồ án môn học hoàn chỉnh (.docx) theo chuẩn Học viện Kỹ thuật Mật mã."""
import os
import sys
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from docx.shared import Cm, Pt

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from docx_helpers import (
    BLACK,
    FONT_NAME,
    add_booktabs_table,
    add_bullet,
    add_center_title,
    add_chapter,
    add_code_block,
    add_figure,
    add_h2,
    add_h3,
    add_new_section,
    add_p,
    add_reference_item,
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
    API_BENCHMARK_TABLE,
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
OUT_DOCX = os.environ.get(
    "KMA_OUT_DOCX",
    os.path.join(BASE, "Bao_cao_Do_an_PTTK_HTTT_De_tai_27_KMA_NetInfra.docx"),
)


def build_cover_content(doc):
    """Dựng nội dung trang bìa chuẩn bố cục ĐATN_Hong_Ngan.pdf."""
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

    def lp(text, indent_cm=0.0, sb=0, sa=3, bold=False, size=13):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.left_indent = Cm(indent_cm)
        p.paragraph_format.space_before = Pt(sb)
        p.paragraph_format.space_after = Pt(sa)
        p.paragraph_format.line_spacing = 1.25
        r = p.add_run(text)
        r.font.name = FONT_NAME
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = BLACK
        return p

    cp("HỌC VIỆN KỸ THUẬT MẬT MÃ", size=14, bold=False, sb=10, sa=2)
    cp("KHOA AN TOÀN THÔNG TIN", size=14, bold=True, sb=0, sa=22)

    logo = os.path.join(IMG, "kma_logo.png")
    if os.path.exists(logo):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(36)
        p.add_run().add_picture(logo, width=Cm(4.2))

    cp("BÁO CÁO ĐỒ ÁN MÔN HỌC", size=22, bold=True, sb=6, sa=22)
    cp(
        "Phân tích và thiết kế hệ thống Quản lý\nhạ tầng mạng của Học viện Kỹ thuật mật mã",
        size=16,
        bold=True,
        sb=0,
        sa=36,
        line_spacing=1.25,
    )

    lp("Sinh viên thực hiện:", indent_cm=2.0, sb=0, sa=4, bold=False, size=13)
    sv_tbl = doc.add_table(rows=4, cols=2)
    sv_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    sv_tbl._tbl.tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            "</w:tblBorders>"
        )
    )
    for i, (name, mssv) in enumerate((
        ("Ngô Văn Tú", "CT090146"),
        ("Lê Thành An", "AT210501"),
        ("Nguyễn Đăng Khải", "AT210526"),
        ("Nguyễn Hoàng Phúc", "CT090135"),
    )):
        c0, c1 = sv_tbl.rows[i].cells[0], sv_tbl.rows[i].cells[1]
        c0.width = Cm(6.2)
        c1.width = Cm(3.6)
        for cell, txt in ((c0, name), (c1, mssv)):
            p_sv = cell.paragraphs[0]
            p_sv.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p_sv.paragraph_format.first_line_indent = Cm(0)
            p_sv.paragraph_format.space_before = Pt(0)
            p_sv.paragraph_format.space_after = Pt(3)
            r_sv = p_sv.add_run(txt)
            r_sv.font.name = FONT_NAME
            r_sv.font.size = Pt(13)
            r_sv.font.bold = True
            r_sv.font.color.rgb = BLACK

    cp("Học phần: Phân tích thiết kế hệ thống thông tin", size=13, bold=True, sb=22, sa=2)
    cp("Đề tài số: 27  —  Hệ thống KMA-NetInfra", size=13, bold=True, sb=0, sa=36)

    lp("Người hướng dẫn:", indent_cm=0.4, sb=0, sa=4, bold=False, size=13)
    lp("TS. Bùi Văn Công / Thầy Hiếu - Khoa ATTT, Học viện Kỹ thuật mật mã", indent_cm=0.8, sb=0, sa=4, bold=True, size=13)

    cp("Hà Nội, 12-2026", size=13, bold=False, sb=48, sa=0)


def build_covers(doc):
    """Trang 1: bìa chính có khung viền đôi; Trang 2: bìa phụ không khung (giống ĐATN_Hong_Ngan.pdf)."""
    build_cover_content(doc)
    add_new_section(doc, border=False, page_num_fmt=None)
    build_cover_content(doc)


def build_front_matter(doc):
    # Section 2: Các trang thủ tục đầu báo cáo (KHÔNG khung viền, KHÔNG đánh số trang)
    add_new_section(doc, border=False, page_num_fmt=None)

    # 1. Nhận xét của giáo viên hướng dẫn
    add_center_title(doc, "NHẬN XÉT CỦA GIÁO VIÊN HƯỚNG DẪN", size=15, bold=True, space_before=6, space_after=12)
    add_signature_block(doc, "GIÁO VIÊN HƯỚNG DẪN", bold_title=True, space_before=270)

    # 2. Lời cảm ơn (chắt lọc phong cách ĐATN_Hong_Ngan.pdf)
    add_center_title(doc, "LỜI CẢM ƠN", size=15, bold=True, space_before=6, space_after=12, page_break=True)
    add_p(
        doc,
        "Trước hết, nhóm sinh viên chúng em xin gửi lời cảm ơn chân thành tới TS. Bùi Văn Công cùng Thầy Hiếu — giảng viên Khoa An toàn Thông tin, Học viện Kỹ thuật Mật mã đã tận tình truyền đạt kiến thức nền tảng về phương pháp Phân tích và Thiết kế hướng đối tượng (OOAD), chuẩn mô hình hóa UML 2.5 cũng như trực tiếp hướng dẫn, định hướng nhóm hoàn thành Đề tài 27: “Phân tích và thiết kế hệ thống Quản lý hạ tầng mạng của Học viện Kỹ thuật mật mã”.",
    )
    add_p(
        doc,
        "Nhóm cũng xin gửi lời cảm ơn tới quý thầy cô Khoa An toàn Thông tin và Trung tâm Công nghệ Thông tin, Học viện Kỹ thuật Mật mã đã tạo môi trường học tập thuận lợi để nhóm tiếp cận các bài toán vận hành hạ tầng mạng thực tiễn. Bên cạnh đó, cảm ơn các thành viên trong nhóm đã phối hợp chặt chẽ trong suốt quá trình khảo sát, thiết kế, lập trình và kiểm thử sản phẩm KMA-NetInfra.",
    )
    add_p(
        doc,
        "Mặc dù đã nỗ lực bám sát đầy đủ yêu cầu của đồ án môn học và kiểm chứng thiết kế bằng phần mềm chạy thực tế, song do kinh nghiệm triển khai trên thiết bị mạng vật lý quy mô lớn còn hạn chế, báo cáo khó tránh khỏi những thiếu sót nhất định. Nhóm rất mong nhận được ý kiến đóng góp quý báu của quý thầy cô để tiếp tục hoàn thiện đề tài.",
    )
    add_signature_block(doc, "NHÓM SINH VIÊN THỰC HIỆN", bold_title=True, space_before=18)

    # 3. Lời cam đoan (nêu rõ họ tên & MSSV như ĐATN_Hong_Ngan.pdf)
    add_center_title(doc, "LỜI CAM ĐOAN", size=15, bold=True, space_before=6, space_after=12, page_break=True)
    add_p(
        doc,
        "Nhóm sinh viên thực hiện gồm: Ngô Văn Tú (CT090146), Lê Thành An (AT210501), Nguyễn Đăng Khải (AT210526) và Nguyễn Hoàng Phúc (CT090135) xin cam đoan rằng toàn bộ tài liệu phân tích thiết kế, 21 biểu đồ UML (mã nguồn PlantUML cùng ảnh kết xuất), lược đồ cơ sở dữ liệu 16 bảng và mã nguồn phần mềm KMA-NetInfra trình bày trong báo cáo này là công trình do nhóm trực tiếp nghiên cứu, thiết kế và xây dựng cho học phần Phân tích Thiết kế Hệ thống Thông tin.",
    )
    add_p(
        doc,
        "Các tài liệu lý thuyết, tiêu chuẩn UML, hướng dẫn bảo mật và hệ thống tham chiếu đều được trích dẫn đầy đủ, trung thực tại danh mục Tài liệu tham khảo. Toàn bộ ảnh chụp giao diện, số liệu đo hiệu năng API và kết quả 24 ca kiểm thử tự động trong báo cáo đều được ghi nhận trực tiếp từ thực nghiệm trên phần mềm của nhóm.",
    )
    add_signature_block(doc, "NHÓM SINH VIÊN THỰC HIỆN", bold_title=True, space_before=18)

    # 4. Mục lục
    add_center_title(doc, "MỤC LỤC", size=15, bold=True, space_before=6, space_after=10, page_break=True)
    add_toc_field(doc, ' TOC \\o "1-3" \\h \\z \\u ')

    # Section 3: Các danh mục (đánh số trang La Mã thường: i, ii, iii...)
    add_new_section(doc, border=False, page_num_fmt="lowerRoman", page_num_start=1)

    # 5. Danh mục từ viết tắt (phong cách booktabs)
    add_chapter(doc, "DANH MỤC TỪ VIẾT TẮT", page_break=False)
    add_booktabs_table(
        doc,
        ["Viết tắt", "Diễn giải", "Ý nghĩa trong đề tài"],
        ABBREVIATIONS,
        col_widths=[2.8, 5.7, 7.5],
        font_size=13,
    )

    # 6. Danh mục hình (Heading 1 căn giữa + trường TOC tự động theo TC flag F)
    add_chapter(doc, "DANH MỤC HÌNH", page_break=True)
    add_toc_field(doc, ' TOC \\f F \\h \\z ')

    # 7. Danh mục bảng (Heading 1 căn giữa + trường TOC tự động theo TC flag T)
    add_chapter(doc, "DANH MỤC BẢNG", page_break=True)
    add_toc_field(doc, ' TOC \\f T \\h \\z ')

    # Section 4: Nội dung chính (đánh số trang Ả Rập bắt đầu từ 1 tại Lời mở đầu)
    add_new_section(doc, border=False, page_num_fmt="decimal", page_num_start=1)

    # 8. Lời mở đầu (bố cục mạch lạc theo ĐATN_Hong_Ngan.pdf: Bối cảnh → Mục tiêu M1-M5 → Đóng góp chính → Bố cục báo cáo)
    add_chapter(doc, "LỜI MỞ ĐẦU", page_break=False)
    add_p(
        doc,
        "Tại Học viện Kỹ thuật Mật mã (KMA), hạ tầng mạng là nền tảng thiết yếu bảo đảm vận hành liên tục cho hoạt động đào tạo, nghiên cứu khoa học, thực hành An toàn thông tin tại các phòng Lab và các dịch vụ số như Cổng thông tin, hệ thống LMS, thư viện số cùng mạng Wi-Fi toàn khuôn viên. Khi quy mô thiết bị mạng (Router biên, Tường lửa HA, Core/Distribution/Access Switch, WLC, Access Point, Máy chủ) và số lượng phân đoạn VLAN/IP ngày càng mở rộng, phương thức quản lý rời rạc qua bảng tính thủ công bộc lộ rõ các hạn chế: khó tra cứu vị trí thiết bị và sơ đồ kết nối, dễ phát sinh xung đột địa chỉ IP, phát hiện sự cố chậm, thiếu cơ chế bảo toàn phiên bản cấu hình và chưa có số liệu định lượng đánh giá độ sẵn sàng dịch vụ (SLA).",
    )
    add_p(
        doc,
        "Xuất phát từ thực tiễn đó, nhóm lựa chọn Đề tài 27: “Phân tích và thiết kế hệ thống Quản lý hạ tầng mạng của Học viện Kỹ thuật mật mã” (hệ thống KMA-NetInfra), vận dụng quy trình Phân tích và Thiết kế hướng đối tượng (OOAD) cùng chuẩn UML 2.5 [1], [5] để xây dựng một giải pháp quản trị tập trung, an toàn và dễ triển khai. Xuyên suốt báo cáo, đồ án xác định 05 mục tiêu cụ thể (M1–M5) làm căn cứ đối chiếu trực tiếp tại phần Kết luận:",
    )
    add_bullet(doc, "Khảo sát thực trạng hạ tầng mạng KMA và đối chiếu 05 hệ thống thực tế (Zabbix, NetBox, SolarWinds NPM, PRTG, LibreNMS) nhằm xác định mục tiêu, phạm vi, 05 nhóm người dùng cuối và kiến trúc tổng thể.", bold_prefix="M1 (Khảo sát và định hướng): ")
    add_bullet(doc, "Chuẩn hóa yêu cầu nghiệp vụ qua 06 quy trình văn bản, 04 biểu đồ hoạt động UML, hệ thống biểu đồ ca sử dụng (tổng quát và chi tiết), đặc tả đủ 14/14 ca sử dụng cùng yêu cầu phi chức năng và yêu cầu hệ thống.", bold_prefix="M2 (Xác định yêu cầu): ")
    add_bullet(doc, "Thực hiện phân tích hướng đối tượng gồm kiến trúc Biên – Điều khiển – Thực thể (BCE), mô hình miền (Domain Model), 03 biểu đồ tuần tự pha phân tích và 05 cơ chế phân tích dùng chung.", bold_prefix="M3 (Phân tích hướng đối tượng): ")
    add_bullet(doc, "Thiết kế chi tiết 07 hệ thống con, biểu đồ gói, ánh xạ cơ chế thiết kế – triển khai, mô hình tiến trình, biểu đồ tuần tự thiết kế, biểu đồ lớp ngữ cảnh, CSDL 16 bảng chuẩn 3NF và giao diện thực nghiệm.", bold_prefix="M4 (Thiết kế chi tiết hệ thống): ")
    add_bullet(doc, "Hiện thực hóa hoàn chỉnh 100% ứng dụng KMA-NetInfra bám sát tài liệu thiết kế, nạp dữ liệu mô phỏng hạ tầng KMA và nghiệm thu bằng bộ kiểm thử tự động cùng đo đạc hiệu năng thực tế.", bold_prefix="M5 (Hiện thực hóa và nghiệm thu): ")

    add_p(doc, "Những đóng góp chính mà đồ án đạt được gồm:", indent=True, space_after=2)
    add_bullet(doc, "Hoàn thiện bộ hồ sơ OOAD/UML 2.5 thống nhất gồm 21 biểu đồ sinh từ mã nguồn PlantUML, 14 bảng đặc tả Use Case và lược đồ CSDL 16 bảng chuẩn 3NF kèm 15 chỉ mục B-Tree.")
    add_bullet(doc, "Xây dựng hoàn chỉnh phần mềm KMA-NetInfra kiến trúc 4 tầng (Flask + SQLite WAL + SPA chạy 100% offline), mô phỏng hạ tầng 5 tầng mạng KMA (20 thiết bị, 22 liên kết, 8 VLAN/Subnet, 69 bản ghi IP, 500 mẫu telemetry).")
    add_bullet(doc, "Tích hợp cơ chế bảo mật thực chất (PBKDF2-SHA256, khóa đăng nhập 429, RBAC 5 vai trò, kiểm tra toàn vẹn cấu hình SHA-256, nhật ký kiểm toán append-only), vượt qua 24/24 ca kiểm thử tự động (100% pass) với độ trễ API trung bình 5,1–18,2 ms.")

    add_p(doc, "Nội dung báo cáo được tổ chức thành 06 chương và các phần kết luận, tham khảo, phụ lục như sau:", indent=True, space_after=2)
    add_bullet(doc, "Trình bày mục đích, phạm vi tài liệu và chuẩn hóa 09 thuật ngữ chuyên ngành cốt lõi.", bold_prefix="Chương 1. Giới thiệu: ")
    add_bullet(doc, "Khảo sát thực trạng tại KMA, so sánh 05 hệ thống tương tự, xác định mục tiêu, người dùng, bên liên quan và kiến trúc tổng thể.", bold_prefix="Chương 2. Tổng quan về hệ thống: ")
    add_bullet(doc, "Mô tả 06 quy trình nghiệp vụ, 04 biểu đồ hoạt động UML, 04 biểu đồ ca sử dụng, 14 đặc tả Use Case và các đặc tả bổ sung.", bold_prefix="Chương 3. Xác định yêu cầu: ")
    add_bullet(doc, "Phân tích kiến trúc BCE, mô hình miền, 03 biểu đồ tuần tự pha phân tích và 05 cơ chế phân tích.", bold_prefix="Chương 4. Phân tích hệ thống: ")
    add_bullet(doc, "Thiết kế hệ thống con, gói, cơ chế thiết kế – triển khai, tiến trình, tuần tự, lớp ngữ cảnh, CSDL 16 bảng và 13 màn hình thực nghiệm phân theo 06 nhóm chức năng.", bold_prefix="Chương 5. Thiết kế hệ thống: ")
    add_bullet(doc, "Trình bày tổ chức mã nguồn, dữ liệu mẫu KMA, kết quả 24 ca kiểm thử tự động, đo hiệu năng API và đánh giá thực nghiệm.", bold_prefix="Chương 6. Triển khai, kiểm thử và nghiệm thu hệ thống: ")
    add_bullet(doc, "Đối chiếu 1-1 kết quả đạt được với mục tiêu M1–M5, chỉ rõ hạn chế, hướng phát triển, danh mục tài liệu tham khảo IEEE và phụ lục kỹ thuật.", bold_prefix="Kết luận, Tài liệu tham khảo và Phụ lục: ")


def build_chapter_1(doc):
    add_chapter(doc, "CHƯƠNG 1. GIỚI THIỆU")

    add_h2(doc, "1.1 Mục đích tài liệu")
    add_p(
        doc,
        "Tài liệu này đặc tả súc tích yêu cầu nghiệp vụ, mô hình phân tích – thiết kế hướng đối tượng theo chuẩn UML 2.5 [1], [5] và kết quả chạy thực nghiệm của hệ thống Quản lý hạ tầng mạng Học viện Kỹ thuật Mật mã (KMA-NetInfra), làm cơ sở thống nhất để nhóm triển khai mã nguồn, kiểm thử và bảo vệ đồ án môn học.",
    )

    add_h2(doc, "1.2 Phạm vi tài liệu")
    add_p(
        doc,
        "Phạm vi tài liệu bao quát trọn vẹn vòng đời phát triển phần mềm hướng đối tượng: khảo sát hiện trạng và các hệ thống tương tự (Chương 2), xác định quy trình nghiệp vụ và 14 ca sử dụng (Chương 3), phân tích kiến trúc BCE và mô hình miền (Chương 4), thiết kế chi tiết thành phần, lớp, cơ sở dữ liệu 16 bảng cùng giao diện thực nghiệm (Chương 5), và kiểm thử tự động, đo hiệu năng nghiệm thu ứng dụng thực tế (Chương 6).",
    )

    add_h2(doc, "1.3 Từ điển thuật ngữ")
    add_p(
        doc,
        "Để đảm bảo cách hiểu thống nhất các khái niệm về quản trị mạng máy tính và kỹ thuật phần mềm xuyên suốt báo cáo, Bảng 1.1 tổng hợp 09 thuật ngữ chuyên ngành cốt lõi sử dụng trong hệ thống KMA-NetInfra.",
    )
    add_styled_table(
        doc,
        ["Thuật ngữ", "Định nghĩa và ý nghĩa trong hệ thống KMA-NetInfra"],
        GLOSSARY,
        caption="Bảng 1.1 Từ điển thuật ngữ chuyên ngành sử dụng trong tài liệu",
        col_widths=[4.8, 11.2],
        font_size=13,
        bold_first_col=True,
        cell_pad=(34, 34),
        keep_together=False,
    )

    add_h2(doc, "1.4 Tổng kết chương 1")
    add_p(
        doc,
        "Chương 1 đã xác định rõ mục đích biên soạn, phạm vi triển khai xuyên suốt 06 chương và chuẩn hóa 09 thuật ngữ chuyên ngành nền tảng tại Bảng 1.1. Đây là cơ sở ngôn ngữ thống nhất để Chương 2 đi vào khảo sát hiện trạng mạng tại Học viện Kỹ thuật Mật mã và xác lập kiến trúc tổng thể cho KMA-NetInfra.",
    )


def build_chapter_2(doc):
    add_chapter(doc, "CHƯƠNG 2. TỔNG QUAN VỀ HỆ THỐNG")

    add_h2(doc, "2.1 Khảo sát hiện trạng")
    add_h3(doc, "2.1.1 Thực trạng quản lý hạ tầng mạng tại Học viện Kỹ thuật Mật mã")
    add_p(
        doc,
        "Hạ tầng mạng của Học viện Kỹ thuật Mật mã trải rộng trên nhiều khu vực chức năng gồm Trung tâm Dữ liệu CNTT (Tòa TA1 tầng 3), khối phòng ban Hành chính (TA1), khu Giảng đường (TA2), khu Phòng Lab thực hành ATTT/CNTT (Tòa TB) và khu Ký túc xá – Thư viện. Hệ thống vận hành theo mô hình phân tầng chuẩn gồm Router biên (kết nối hai đường truyền VNPT và Viettel dự phòng), cụm Tường lửa biên HA, cặp Core Switch 10G/40G, các Switch phân phối theo tòa nhà, Switch truy cập, bộ điều khiển Wi-Fi (WLC), các điểm phát Access Point và cụm máy chủ dịch vụ (AD/DNS/DHCP, LMS/RADIUS).",
    )
    add_p(
        doc,
        "Qua khảo sát nhu cầu vận hành thực tế tại các cơ sở đào tạo có quy mô tương đương, công tác quản trị hạ tầng thường đối mặt bốn điểm nghẽn chính: (1) danh mục thiết bị, tủ rack và sơ đồ đấu nối lưu rời rạc trong bảng tính nên nhanh chóng lỗi thời; (2) cấp phát địa chỉ IP và VLAN thủ công dễ gây trùng IP hoặc cạn dải mạng ở phòng Lab; (3) phát hiện sự cố bị động, thiếu số liệu độ sẵn sàng (SLA) và luồng tiếp nhận – phân công phiếu sự cố tập trung; (4) cấu hình thiết bị chưa lưu phiên bản kèm kiểm tra toàn vẹn nên mất nhiều thời gian khôi phục khi cấu hình sai.",
    )

    add_h3(doc, "2.1.2 Khảo sát các hệ thống tương tự trong thực tế")
    add_p(
        doc,
        "Trước khi thiết kế KMA-NetInfra, nhóm đã khảo sát 05 giải pháp quản lý hạ tầng mạng phổ biến gồm Zabbix [9], NetBox [8], SolarWinds NPM, PRTG Monitor và LibreNMS trên đủ 05 khía cạnh: nhu cầu nghiệp vụ, dịch vụ cung cấp, môi trường vận hành, ưu điểm và hạn chế (Bảng 2.1).",
    )
    add_styled_table(
        doc,
        ["Hệ thống", "Nghiệp vụ, Dịch vụ & Môi trường", "Ưu điểm", "Hạn chế"],
        SIMILAR_SYSTEMS,
        caption="Bảng 2.1 So sánh các hệ thống quản lý hạ tầng mạng phổ biến hiện nay",
        col_widths=[3.0, 4.9, 3.8, 4.3],
        font_size=13,
        bold_first_col=True,
        bold_bullet_labels=True,
        cell_pad=(36, 36),
        keep_together=False,
    )
    add_p(
        doc,
        "Nhận xét từ khảo sát: Các phần mềm mã nguồn mở như Zabbix [9] hay NetBox [8] rất mạnh ở từng mảng chuyên biệt (Zabbix mạnh giám sát, NetBox mạnh kiểm kê DCIM/IPAM) nhưng tách rời nhau; trong khi bộ thương mại như SolarWinds có chi phí bản quyền quá cao. Do đó, hướng tiếp cận tối ưu cho Học viện là xây dựng hệ thống hợp nhất gọn nhẹ (All-in-One), gom đủ 06 nhóm nghiệp vụ (Kiểm kê & Topology, IPAM/VLAN, Giám sát & Cảnh báo, Sự cố & Bảo trì, Sao lưu cấu hình SHA-256, Báo cáo SLA & Kiểm toán) trên cùng một nền tảng Web và CSDL thống nhất.",
    )

    add_h2(doc, "2.2 Mục tiêu hệ thống")
    add_p(doc, "Hệ thống KMA-NetInfra hướng tới 05 mục tiêu kỹ thuật trọng tâm sau (bám sát mục tiêu M1–M5 của Lời mở đầu):")
    add_bullet(doc, "Quản lý tập trung 100% danh mục thiết bị mạng, vị trí tòa nhà/tủ rack, cổng giao diện và tự động dựng sơ đồ Topology phân tầng trực quan.", bold_prefix="Chuẩn hóa tài sản và sơ đồ mạng: ")
    add_bullet(doc, "Quy hoạch VLAN và Subnet chặt chẽ, tự động kiểm tra chồng lấn CIDR, chống trùng IP và hiển thị bản đồ lưới IP trực quan.", bold_prefix="Kiểm soát địa chỉ IP không xung đột: ")
    add_bullet(doc, "Giám sát chủ động CPU, RAM, độ trễ, mất gói theo chu kỳ nền, tự động phát sinh/đóng cảnh báo và leo thang nhanh thành phiếu sự cố.", bold_prefix="Giám sát chủ động và rút ngắn MTTR: ")
    add_bullet(doc, "Quản lý vòng đời phiếu sự cố theo máy trạng thái rõ ràng và điều phối lịch bảo trì tự động tạm ngưng cảnh báo giả.", bold_prefix="Minh bạch quy trình vận hành: ")
    add_bullet(doc, "Bảo vệ cấu hình thiết bị bằng mã băm SHA-256, so sánh từng dòng (Diff) và ghi nhật ký kiểm toán đầy đủ gắn với phân quyền 05 vai trò RBAC.", bold_prefix="Đảm bảo an toàn và toàn vẹn: ")

    add_h2(doc, "2.3 Phạm vi hệ thống")
    add_h3(doc, "2.3.1 Người dùng cuối (End Users)")
    add_p(doc, "Theo nguyên tắc phân tách đặc quyền tối thiểu của tiêu chuẩn kiểm soát an toàn thông tin NIST SP 800-53 [7], hệ thống phục vụ 05 nhóm người dùng cuối với phạm vi quyền hạn tách biệt theo mô hình RBAC như trình bày tại Bảng 2.2.")
    add_styled_table(
        doc,
        ["Nhóm người dùng (Vai trò)", "Tài khoản mẫu", "Nhiệm vụ và quyền hạn chính trong KMA-NetInfra"],
        [
            ("Quản trị viên hệ thống (ADMIN)", "admin", "Toàn quyền trên tất cả phân hệ; quản lý tài khoản người dùng, phân quyền, khóa/mở khóa và tra cứu nhật ký kiểm toán."),
            ("Kỹ sư mạng (ENGINEER)", "neteng", "Quản lý thiết bị, cổng, liên kết Topology; quy hoạch VLAN/Subnet/IPAM; cấu hình luật cảnh báo; phân công/đóng phiếu sự cố; lập lịch bảo trì; sao lưu & khôi phục cấu hình."),
            ("Nhân viên vận hành NOC (OPERATOR)", "noc", "Theo dõi bảng giám sát thời gian thực; kích hoạt thu thập telemetry; xác nhận/đóng/leo thang cảnh báo thành phiếu sự cố; cập nhật phiếu được giao; cấp phát/thu hồi IP; chụp sao lưu cấu hình."),
            ("Lãnh đạo Trung tâm CNTT (LEADER)", "leader", "Quyền chỉ đọc (Read-only) toàn hệ thống; xem sơ đồ Topology, Dashboard KPI, báo cáo độ sẵn sàng SLA, xuất CSV và xem nhật ký kiểm toán."),
            ("Cán bộ / Giảng viên / Sinh viên (USER)", "staff", "Xem tình trạng tổng quan mạng Học viện; gửi phiếu báo cáo sự cố mạng (mất Wi-Fi, lỗi phòng Lab...) và theo dõi tiến độ các phiếu do bản thân tạo."),
        ],
        caption="Bảng 2.2 Phân loại nhóm người dùng cuối (End Users) và quyền hạn trong hệ thống",
        col_widths=[4.4, 2.2, 9.4],
        font_size=13,
        center_cols=[1],
        bold_first_col=True,
        cell_pad=(36, 36),
        keep_together=False,
    )

    add_h3(doc, "2.3.2 Các bên liên quan (Stakeholders)")
    add_styled_table(
        doc,
        ["Bên liên quan", "Vai trò và mối quan tâm chính"],
        [
            ("Ban Giám đốc Học viện & Lãnh đạo TT CNTT", "Quan tâm đến độ ổn định mạng (SLA ≥ 99,5% cho thiết bị lõi), hiệu quả đầu tư thiết bị và báo cáo định lượng minh bạch."),
            ("Tổ Hạ tầng mạng & Phòng NOC", "Trực tiếp sử dụng hệ thống hằng ngày; cần giao diện nhanh, cảnh báo chính xác, giảm thao tác thủ công và rút ngắn thời gian xử lý sự cố."),
            ("Khoa ATTT, Khoa CNTT & các phòng ban", "Cần hạ tầng phòng Lab, giảng đường và Wi-Fi ổn định, kênh phản ánh sự cố rõ ràng và được xử lý kịp thời."),
            ("Tổ An toàn thông tin / Kiểm toán nội bộ", "Yêu cầu phân quyền chặt chẽ, bảo vệ mật khẩu an toàn, lưu vết Audit Log đầy đủ và kiểm tra toàn vẹn cấu hình."),
        ],
        caption="Bảng 2.3 Các bên liên quan (Stakeholders) và mối quan tâm chính",
        col_widths=[5.2, 10.8],
        font_size=13,
        bold_first_col=True,
        cell_pad=(36, 36),
        keep_together=True,
    )

    add_h3(doc, "2.3.3 Kiến trúc tổng thể hệ thống (Overall System Architecture)")
    add_p(
        doc,
        "Áp dụng mẫu kiến trúc phân tầng kinh điển trong kỹ thuật phần mềm [3], KMA-NetInfra được tổ chức thành 04 tầng chính (Presentation – Controllers/Security – Services – Repositories/Database) kết hợp một luồng nền giám sát (MonitoringPoller) chạy song song. Cấu trúc này tách bạch hoàn toàn giao diện, kiểm soát bảo mật, nghiệp vụ xử lý và lưu trữ dữ liệu, giúp dễ kiểm thử và mở rộng (Hình 2.1).",
    )
    add_figure(doc, os.path.join(IMG, "fig_2_1_overall_architecture.png"), "Hình 2.1 Kiến trúc tổng thể hệ thống KMA-NetInfra", width_cm=15.4)

    add_h2(doc, "2.4 Tổng kết chương 2")
    add_p(
        doc,
        "Chương 2 đã hoàn thành mục tiêu M1: làm rõ thực trạng quản trị mạng tại Học viện Kỹ thuật Mật mã, đối chiếu 05 giải pháp phổ biến (Zabbix, NetBox, SolarWinds NPM, PRTG, LibreNMS) và xác lập rõ mục tiêu, 05 nhóm người dùng cuối, các bên liên quan cùng kiến trúc tổng thể 04 tầng của KMA-NetInfra. Đây là đầu vào trực tiếp để Chương 3 xác định chi tiết các quy trình nghiệp vụ và mô hình ca sử dụng.",
    )


def build_chapter_3(doc):
    add_chapter(doc, "CHƯƠNG 3. XÁC ĐỊNH YÊU CẦU")

    add_h2(doc, "3.1 Các quy trình nghiệp vụ")
    add_h3(doc, "3.1.1 Mô tả các quy trình nghiệp vụ dưới dạng văn bản")
    add_p(doc, "Hệ thống KMA-NetInfra chuẩn hóa 06 quy trình nghiệp vụ cốt lõi trong hoạt động vận hành hạ tầng mạng tại Học viện:")
    add_bullet(doc, "Khi tiếp nhận thiết bị mới hoặc thay đổi vị trí lắp đặt, Kỹ sư mạng khai báo thông số (hostname, mã tài sản, IP quản lý, loại thiết bị, tủ rack). Hệ thống kiểm tra hợp lệ và chống trùng lặp; sau khi lưu sẽ khai báo cổng giao diện, liên kết lên Topology, chụp bản cấu hình gốc và đưa vào giám sát. Khi hết vòng đời, thiết bị chuyển trạng thái 'retired' (xóa mềm) để bảo toàn lịch sử kiểm toán.", bold_prefix="Quy trình 1 — Quản lý và kiểm kê vòng đời thiết bị mạng: ")
    add_bullet(doc, "Kỹ sư mạng tạo VLAN (1–4094) theo từng đơn vị, sau đó khai báo Subnet (CIDR, gateway) gắn với VLAN đó. Hệ thống tự kiểm tra không chồng lấn dải mạng. Khi cấp IP cho máy chủ hoặc phòng Lab, hệ thống gợi ý IP trống kế tiếp, chặn trùng gateway/network/broadcast và đánh dấu 'allocated'; khi ngừng sử dụng sẽ thu hồi về 'free'.", bold_prefix="Quy trình 2 — Quy hoạch VLAN, Subnet và cấp phát IP (IPAM): ")
    add_bullet(doc, "Luồng nền MonitoringPoller định kỳ 30 giây thu thập CPU, RAM, độ trễ, mất gói và đối chiếu các luật ngưỡng đang bật. Nếu vượt ngưỡng sẽ tự động sinh cảnh báo (không sinh trùng nếu đã mở). Nhân viên NOC xác nhận cảnh báo; nếu cần xử lý sâu sẽ tạo phiếu sự cố và bàn giao Kỹ sư mạng xử lý theo vòng đời open → assigned → in_progress → resolved → closed.", bold_prefix="Quy trình 3 — Giám sát, cảnh báo và xử lý sự cố (Incident Management): ")
    add_bullet(doc, "Trước khi nâng cấp firmware hoặc bảo dưỡng phần cứng, Kỹ sư mạng lập lịch bảo trì có kiểm tra chống trùng khung giờ. Khi bắt đầu bảo trì, thiết bị tự chuyển sang 'maintenance' để tạm ngưng cảnh báo giả; khi hoàn tất, thiết bị tự khôi phục về 'active'.", bold_prefix="Quy trình 4 — Lập lịch và điều phối bảo trì thiết bị: ")
    add_bullet(doc, "Trước và sau khi thay đổi cấu hình, Kỹ sư mạng chụp bản sao lưu (running-config). Hệ thống tính mã băm SHA-256 lưu kèm phiên bản. Khi cần rà soát thay đổi, hệ thống xác minh toàn vẹn SHA-256 và hiển thị bảng so sánh song song (Side-by-Side Diff); nếu lỗi có thể khôi phục bằng cách tạo phiên bản mới đánh dấu restore.", bold_prefix="Quy trình 5 — Sao lưu, đối chiếu và khôi phục cấu hình: ")
    add_bullet(doc, "Lãnh đạo Trung tâm CNTT và Quản trị viên theo dõi Dashboard tổng hợp, báo cáo độ sẵn sàng SLA từng thiết bị, thời gian khắc phục trung bình (MTTR), xuất tệp CSV phục vụ giao ban và tra cứu nhật ký kiểm toán mọi thao tác.", bold_prefix="Quy trình 6 — Thống kê báo cáo SLA và kiểm toán hệ thống: ")

    add_h3(doc, "3.1.2 Mô hình hóa các quy trình nghiệp vụ bằng biểu đồ hoạt động UML")
    add_p(doc, "Bốn quy trình nghiệp vụ trọng tâm có nhiều nhánh quyết định và sự phối hợp giữa nhiều vai trò được mô hình hóa bằng Biểu đồ hoạt động UML phân làn (Swimlane Activity Diagrams) theo chuẩn UML 2.5 [1], [5] (Hình 3.1 đến Hình 3.4).")
    add_figure(doc, os.path.join(IMG, "fig_3_1_act_device_lifecycle.png"), "Hình 3.1 Biểu đồ hoạt động UML: Quy trình quản lý và kiểm kê thiết bị mạng", width_cm=13.8)
    add_figure(doc, os.path.join(IMG, "fig_3_2_act_ipam_allocation.png"), "Hình 3.2 Biểu đồ hoạt động UML: Quy trình quy hoạch VLAN, Subnet và cấp phát IP", width_cm=13.8)
    add_figure(doc, os.path.join(IMG, "fig_3_3_act_monitoring_incident.png"), "Hình 3.3 Biểu đồ hoạt động UML: Quy trình giám sát, cảnh báo và xử lý sự cố", width_cm=14.6)
    add_figure(doc, os.path.join(IMG, "fig_3_4_act_config_backup.png"), "Hình 3.4 Biểu đồ hoạt động UML: Quy trình sao lưu, so sánh và khôi phục cấu hình", width_cm=13.5)

    add_h2(doc, "3.2 Các mô hình ca sử dụng")
    add_h3(doc, "3.2.1 Biểu đồ ca sử dụng mức tổng quát")
    add_p(
        doc,
        "Biểu đồ ca sử dụng mức tổng quát (Hình 3.5) khái quát toàn bộ 14 ca sử dụng (UC01–UC14) của hệ thống KMA-NetInfra cùng mối quan hệ tương tác với 05 tác nhân (Actor) tương ứng 05 vai trò RBAC [5]. Cách bố trí tác nhân hai bên giúp nhìn rõ ngay phạm vi chức năng của từng nhóm người dùng khi bảo vệ đồ án.",
    )
    add_figure(doc, os.path.join(IMG, "fig_3_5_uc_general.png"), "Hình 3.5 Biểu đồ ca sử dụng mức tổng quát của hệ thống KMA-NetInfra", width_cm=12.5)

    add_h3(doc, "3.2.2 Các biểu đồ ca sử dụng mức chi tiết")
    add_p(
        doc,
        "Để làm rõ các quan hệ bao hàm (<<include>>) và mở rộng (<<extend>>) trong từng cụm nghiệp vụ, hệ thống được tách thành 03 biểu đồ ca sử dụng mức chi tiết (Hình 3.6 đến Hình 3.8).",
    )
    add_figure(doc, os.path.join(IMG, "fig_3_6_uc_asset_ipam.png"), "Hình 3.6 Biểu đồ ca sử dụng mức chi tiết: Phân hệ Thiết bị, Topology và IPAM", width_cm=14.8)
    add_figure(doc, os.path.join(IMG, "fig_3_7_uc_monitoring_incident.png"), "Hình 3.7 Biểu đồ ca sử dụng mức chi tiết: Phân hệ Giám sát, Cảnh báo, Sự cố và Bảo trì", width_cm=14.8)
    add_figure(doc, os.path.join(IMG, "fig_3_8_uc_backup_report_admin.png"), "Hình 3.8 Biểu đồ ca sử dụng mức chi tiết: Phân hệ Cấu hình, Báo cáo và Quản trị", width_cm=14.8)

    add_h3(doc, "3.2.3 Đặc tả chi tiết các ca sử dụng")
    add_p(
        doc,
        "Toàn bộ 14 ca sử dụng của hệ thống (UC01 đến UC14) được đặc tả đầy đủ theo đúng mẫu bảng 8 thành phần chuẩn (Use Case, Actor, Brief Description, Pre-Conditions, Basic Flows, Alternative Flows, Post-Conditions, Special Requirements) tại Bảng 3.1 đến Bảng 3.14.",
    )
    for idx, uc in enumerate(USE_CASES, 1):
        add_usecase_table(doc, uc, f"Bảng 3.{idx} Đặc tả ca sử dụng {uc['name']}")

    add_h2(doc, "3.3 Các đặc tả bổ sung")
    add_h3(doc, "3.3.1 Các yêu cầu phi chức năng")
    add_p(
        doc,
        "Dựa trên phân loại thuộc tính chất lượng hệ thống phần mềm [3] và các chuẩn kiểm soát bảo mật OWASP [6], Bảng 3.15 xác định rõ các chỉ tiêu phi chức năng bắt buộc của KMA-NetInfra.",
    )
    add_styled_table(
        doc,
        ["Nhóm yêu cầu", "Chỉ tiêu cụ thể"],
        [
            ("Hiệu năng (Performance)", "Thời gian phản hồi API tra cứu < 300 ms với 20–200 thiết bị và hàng nghìn mẫu telemetry; luồng thu thập nền không khóa giao diện web."),
            ("An toàn & Bảo mật (Security)", "Băm PBKDF2-SHA256 kèm salt 16 byte [6]; cookie HttpOnly & SameSite=Lax; khóa 5 phút sau 5 lần sai; SQL tham số hóa 100%; RBAC mọi API; kiểm tra toàn vẹn cấu hình SHA-256."),
            ("Độ tin cậy (Reliability)", "Bật PRAGMA foreign_keys = ON và chế độ SQLite WAL; xóa mềm thiết bị (retired) bảo toàn lịch sử sự cố và kiểm toán."),
            ("Khả năng sử dụng (Usability)", "Giao diện tiếng Việt, bố cục NOC trực quan theo mã màu trạng thái (xanh/vàng/đỏ), hoạt động 100% offline không phụ thuộc CDN."),
            ("Bảo trì & Mở rộng", "Phân tầng rõ ràng (Controllers – Services – Repositories – Engine), dễ nâng cấp sang PostgreSQL hoặc tích hợp SNMPv3 thật."),
        ],
        caption="Bảng 3.15 Các yêu cầu phi chức năng của hệ thống KMA-NetInfra",
        col_widths=[4.4, 11.6],
        font_size=13,
        bold_first_col=True,
        cell_pad=(22, 22),
        keep_together=False,
    )

    add_h3(doc, "3.3.2 Các yêu cầu hệ thống")
    add_p(
        doc,
        "Bảng 3.16 tóm tắt yêu cầu phần cứng, nền tảng thực thi và công cụ PlantUML [12] phục vụ xây dựng và vận hành hệ thống.",
    )
    add_styled_table(
        doc,
        ["Hạng mục", "Yêu cầu tối thiểu", "Môi trường triển khai thực tế"],
        [
            ("Máy chủ ứng dụng", "CPU 2 nhân, RAM 2 GB, ổ 500 MB", "Windows 10/11 hoặc Linux, RAM ≥ 4 GB"),
            ("Nền tảng thực thi", "Python 3.10 trở lên", "Python 3.14.7, Flask 3.x, Werkzeug, Jinja2"),
            ("Hệ quản trị CSDL", "SQLite 3 (tích hợp sẵn Python)", "SQLite 3 chế độ WAL (data/kma_netinfra.db)"),
            ("Trình duyệt khách", "Chrome/Edge/Firefox hỗ trợ ES6, SVG", "Chrome / Edge (độ phân giải ≥ 1280×720)"),
            ("Công cụ mô hình", "Công cụ hỗ trợ chuẩn UML 2.5", "PlantUML 1.2024.7 + Graphviz 16.1.3 [12]"),
        ],
        caption="Bảng 3.16 Yêu cầu hệ thống về phần cứng, phần mềm và môi trường vận hành",
        col_widths=[4.0, 5.7, 6.3],
        font_size=13,
        bold_first_col=True,
        cell_pad=(20, 20),
        keep_together=False,
    )

    add_h2(doc, "3.4 Tổng kết chương 3")
    add_p(
        doc,
        "Chương 3 đã hoàn thành trọn vẹn mục tiêu M2: mô tả 06 quy trình nghiệp vụ cốt lõi kèm 04 biểu đồ hoạt động UML phân làn, xây dựng hệ thống biểu đồ ca sử dụng từ tổng quát đến chi tiết, đặc tả đầy đủ 14/14 ca sử dụng theo mẫu chuẩn và xác định rõ các yêu cầu phi chức năng cùng yêu cầu hệ thống. Toàn bộ kết quả này là đầu vào trực tiếp cho pha Phân tích hướng đối tượng ở Chương 4.",
    )


def build_chapter_4(doc):
    add_chapter(doc, "CHƯƠNG 4. PHÂN TÍCH HỆ THỐNG")

    add_h2(doc, "4.1 Phân tích kiến trúc")
    add_h3(doc, "4.1.1 Kiến trúc hệ thống theo mô hình Biên – Điều khiển – Thực thể (BCE)")
    add_p(
        doc,
        "Trong pha phân tích hướng đối tượng theo phương pháp luận của Larman [2], hệ thống được cấu trúc theo mô hình BCE (Boundary – Control – Entity) gồm ba nhóm lớp phân tích: (1) Lớp Biên (<<boundary>>) giao tiếp với người dùng qua biểu mẫu và màn hình hiển thị (LoginForm, DeviceForm, TopologyView, IpamForm, MonitoringView, BackupDiffView...); (2) Lớp Điều khiển (<<control>>) điều phối luồng nghiệp vụ và quy tắc kiểm tra (AuthControl, AssetControl, IpamControl, MonitoringControl, IncidentControl, BackupControl, ReportControl); (3) Lớp Thực thể (<<entity>>) biểu diễn dữ liệu bền vững của miền bài toán. Cách phân lớp này cô lập thay đổi giao diện khỏi nghiệp vụ lõi (Hình 4.1).",
    )
    add_figure(doc, os.path.join(IMG, "fig_4_1_layered_architecture.png"), "Hình 4.1 Kiến trúc phân tích theo mô hình Biên – Điều khiển – Thực thể (BCE)", width_cm=15.0)

    add_h3(doc, "4.1.2 Mô hình miền (Domain Model)")
    add_p(
        doc,
        "Mô hình miền [2] (Hình 4.2) biểu diễn các khái niệm nghiệp vụ trọng tâm của bài toán Quản lý hạ tầng mạng Học viện Kỹ thuật Mật mã cùng thuộc tính chính và bản số (multiplicity) giữa chúng. Thực thể trung tâm NetworkDevice kết nối đồng thời tới bốn nhóm nghiệp vụ: không gian vật lý (Location – Rack – Interface – NetworkLink), quy hoạch địa chỉ (VLAN – Subnet – IPAddress), giám sát – sự cố – bảo trì (MetricSample – AlertRule – Alert – IncidentTicket – MaintenanceSchedule) và quản lý cấu hình – kiểm toán (ConfigBackup – User – AuditLog).",
    )
    add_figure(doc, os.path.join(IMG, "fig_4_2_domain_model.png"), "Hình 4.2 Biểu đồ mô hình miền (Domain Model) của hệ thống KMA-NetInfra", width_cm=15.6)

    add_h2(doc, "4.2 Phân tích ca sử dụng")
    add_h3(doc, "4.2.1 Các hiện thực hóa ca sử dụng (Biểu đồ tuần tự pha phân tích)")
    add_p(
        doc,
        "Để kiểm chứng sự phối hợp giữa các lớp Biên, Điều khiển và Thực thể trong các kịch bản nghiệp vụ phức tạp nhất, nhóm xây dựng 03 biểu đồ tuần tự pha phân tích đại diện cho ba nghiệp vụ lõi: Cấp phát địa chỉ IP (Hình 4.3), Giám sát ngưỡng cảnh báo & leo thang phiếu sự cố (Hình 4.4), và Sao lưu – So sánh – Khôi phục cấu hình thiết bị (Hình 4.5).",
    )
    add_figure(doc, os.path.join(IMG, "fig_4_3_seq_analysis_ipam.png"), "Hình 4.3 Biểu đồ tuần tự pha phân tích: Cấp phát địa chỉ IP và gán VLAN", width_cm=14.6)
    add_figure(doc, os.path.join(IMG, "fig_4_4_seq_analysis_incident.png"), "Hình 4.4 Biểu đồ tuần tự pha phân tích: Giám sát ngưỡng cảnh báo và tạo phiếu sự cố", width_cm=15.0)
    add_figure(doc, os.path.join(IMG, "fig_4_5_seq_analysis_backup.png"), "Hình 4.5 Biểu đồ tuần tự pha phân tích: Sao lưu, so sánh và khôi phục cấu hình", width_cm=14.6)

    add_h3(doc, "4.2.2 Các cơ chế phân tích (Analysis Mechanisms)")
    add_p(
        doc,
        "Cơ chế phân tích mô tả các giải pháp kỹ thuật dùng chung ở mức khái niệm nhằm đáp ứng các yêu cầu phi chức năng của Chương 3 mà chưa ràng buộc công nghệ cài đặt cụ thể (Bảng 4.1).",
    )
    add_styled_table(
        doc,
        ["Cơ chế phân tích", "Vai trò trong hệ thống", "Đặc trưng cốt lõi cần đảm bảo"],
        ANALYSIS_MECHANISMS,
        caption="Bảng 4.1 Mô tả các cơ chế phân tích (Analysis Mechanisms)",
        col_widths=[4.4, 5.6, 6.0],
        font_size=13,
        bold_first_col=True,
        cell_pad=(36, 36),
        keep_together=False,
    )

    add_h2(doc, "4.3 Tổng kết chương 4")
    add_p(
        doc,
        "Chương 4 đã hoàn thành mục tiêu M3: chuyển hóa toàn bộ yêu cầu ở Chương 3 thành kiến trúc phân tích BCE, mô hình miền hoàn chỉnh với 17 thực thể cùng bản số, 03 biểu đồ tuần tự pha phân tích cho các luồng nghiệp vụ trọng tâm và 05 cơ chế phân tích dùng chung. Kết quả này tạo tiền đề trực tiếp để Chương 5 triển khai thiết kế chi tiết ở mức thành phần, gói, tiến trình, lớp và cơ sở dữ liệu.",
    )


def build_chapter_5(doc):
    add_chapter(doc, "CHƯƠNG 5. THIẾT KẾ HỆ THỐNG")

    add_h2(doc, "5.1 Các hệ thống con và các giao diện")
    add_p(
        doc,
        "Tuân theo nguyên lý gắn kết cao và liên kết lỏng lẻo (High Cohesion – Low Coupling) [4], hệ thống được phân rã thành 07 hệ thống con giao tiếp qua các giao diện dịch vụ tường minh (IAuthService, IAssetService, IIpamService, IMonitoringService, IIncidentService, IBackupReportService và IRepositoryDAL). Biểu đồ thành phần UML (Hình 5.1) minh họa rõ giao diện cung cấp (provided) và giao diện yêu cầu (required) giữa các phân hệ.",
    )
    add_figure(doc, os.path.join(IMG, "fig_5_1_component_subsystems.png"), "Hình 5.1 Biểu đồ thành phần UML: Các hệ thống con và giao diện", width_cm=14.2, max_height_cm=14.8)

    add_h2(doc, "5.2 Các gói thiết kế và mối quan hệ giữa chúng")
    add_p(
        doc,
        "Các hệ thống con được ánh xạ 1-1 sang cấu trúc gói mã nguồn Python trong thư mục app/ (Hình 5.2, dựng bằng PlantUML [12]). Phụ thuộc giữa các gói tuân thủ chặt quy tắc một chiều từ trên xuống: Presentation (templates/static) → Controllers → Security & Services → Models (Repositories) → Core/Database, loại bỏ hoàn toàn phụ thuộc vòng (circular dependency).",
    )
    add_figure(doc, os.path.join(IMG, "fig_5_2_package_diagram.png"), "Hình 5.2 Biểu đồ gói thiết kế UML và mối quan hệ phụ thuộc", width_cm=14.4)

    add_h2(doc, "5.3 Các cơ chế thiết kế và cơ chế triển khai tương ứng")
    add_p(
        doc,
        "Bảng 5.1 ánh xạ trực tiếp từ các cơ chế phân tích (Chương 4) sang 06 cơ chế thiết kế và công nghệ triển khai cụ thể trên nền Flask/Werkzeug [10], chuẩn bảo mật OWASP [6] và NIST SP 800-53 [7].",
    )
    add_styled_table(
        doc,
        ["Cơ chế phân tích", "Cơ chế thiết kế", "Cơ chế triển khai cụ thể trong KMA-NetInfra"],
        DESIGN_IMPL_MECHANISMS,
        caption="Bảng 5.1 Ánh xạ từ Cơ chế phân tích sang Cơ chế thiết kế và Cơ chế triển khai",
        col_widths=[3.6, 4.7, 7.7],
        font_size=13,
        bold_first_col=True,
        cell_pad=(32, 32),
        keep_together=False,
    )

    add_h2(doc, "5.4 Mô hình tiến trình của hệ thống")
    add_p(
        doc,
        "Mô hình tiến trình và triển khai (Hình 5.3) mô tả cách hệ thống vận hành đồng thời trong thực tế: tiến trình chính Flask WSGI (run.py) lắng nghe cổng 5055 phục vụ đồng thời các yêu cầu HTTP/REST từ trình duyệt; song song đó, luồng nền MonitoringPoller (daemon thread) chạy độc lập theo chu kỳ 30 giây để thu thập telemetry và đánh giá luật cảnh báo. Hai luồng chia sẻ an toàn tệp CSDL SQLite nhờ chế độ ghi đồng thời Write-Ahead Logging (WAL) [11].",
    )
    add_figure(doc, os.path.join(IMG, "fig_5_3_process_deployment.png"), "Hình 5.3 Mô hình tiến trình và triển khai hệ thống KMA-NetInfra", width_cm=14.8)

    add_h2(doc, "5.5 Các biểu đồ tuần tự pha thiết kế")
    add_p(
        doc,
        "Khác với pha phân tích chỉ dừng ở lớp khái niệm BCE, biểu đồ tuần tự pha thiết kế chi tiết hóa chính xác tên lớp, phương thức, mã trạng thái HTTP và câu lệnh SQL thực thi. Hình 5.4 minh họa luồng thêm thiết bị mạng mới có kiểm tra RBAC và chống trùng lặp; Hình 5.5 minh họa chu kỳ thu thập telemetry và tự động mở/đóng cảnh báo của luồng nền MonitoringPoller.",
    )
    add_figure(doc, os.path.join(IMG, "fig_5_4_seq_design_device.png"), "Hình 5.4 Biểu đồ tuần tự pha thiết kế: Thêm thiết bị mạng mới", width_cm=15.0)
    add_figure(doc, os.path.join(IMG, "fig_5_5_seq_design_monitoring.png"), "Hình 5.5 Biểu đồ tuần tự pha thiết kế: Chu kỳ thu thập telemetry và đánh giá cảnh báo", width_cm=15.0)

    add_h2(doc, "5.6 Các biểu đồ lớp ngữ cảnh cho các hệ thống con")
    add_p(
        doc,
        "Biểu đồ lớp ngữ cảnh thiết kế chi tiết hóa thuộc tính, kiểu dữ liệu, phạm vi truy cập (+ public, - private) và chữ ký phương thức của các lớp dịch vụ (Service) cùng lớp truy cập dữ liệu (Repository) cho hai cụm phân hệ chính (Hình 5.6 và Hình 5.7).",
    )
    add_figure(doc, os.path.join(IMG, "fig_5_6_class_asset_ipam.png"), "Hình 5.6 Biểu đồ lớp ngữ cảnh thiết kế: Phân hệ Tài sản mạng, Topology và IPAM", width_cm=14.8)
    add_figure(doc, os.path.join(IMG, "fig_5_7_class_monitoring_incident.png"), "Hình 5.7 Biểu đồ lớp ngữ cảnh thiết kế: Phân hệ Giám sát, Sự cố, Sao lưu và Bảo mật", width_cm=14.8)

    add_h2(doc, "5.7 Thiết kế cơ sở dữ liệu")
    add_p(
        doc,
        "Cơ sở dữ liệu quan hệ của KMA-NetInfra gồm 16 bảng chuẩn hóa ở dạng chuẩn 3NF trên SQLite 3 (kích hoạt PRAGMA foreign_keys = ON và chế độ WAL [11]). Sơ đồ ERD tổng thể được trình bày tại Hình 5.8 và đặc tả tóm tắt 16 bảng tại Bảng 5.2.",
    )
    add_figure(doc, os.path.join(IMG, "fig_5_8_erd_database.png"), "Hình 5.8 Sơ đồ thiết kế cơ sở dữ liệu quan hệ (ERD 16 bảng)", width_cm=15.4)
    add_styled_table(
        doc,
        ["Bảng (Khóa chính)", "Thuộc tính chính & Khóa ngoại", "Chức năng lưu trữ"],
        DB_TABLES_SUMMARY,
        caption="Bảng 5.2 Đặc tả tóm tắt lược đồ cơ sở dữ liệu quan hệ (16 bảng)",
        col_widths=[4.4, 6.6, 5.0],
        font_size=13,
        bold_first_col=True,
        cell_pad=(30, 30),
        keep_together=False,
    )
    add_p(doc, "Các ràng buộc toàn vẹn và chỉ mục (Indexes) trọng tâm được cài đặt trực tiếp trong tệp database/schema.sql gồm:", indent=True, space_after=2)
    add_bullet(doc, "Sử dụng ON DELETE CASCADE cho dữ liệu phụ thuộc chặt (interfaces, network_links, monitoring_metrics, alerts, maintenance_schedules, config_backups khi xóa device; ip_addresses khi xóa subnet) và ON DELETE SET NULL cho tham chiếu lịch sử (incident_tickets.device_id, alerts.rule_id) nhằm không làm mất hồ sơ sự cố.", bold_prefix="Toàn vẹn tham chiếu (Foreign Keys): ")
    add_bullet(doc, "Thực thi ràng buộc duy nhất (devices.hostname, devices.asset_tag, devices.management_ip, vlans.vlan_number, subnets.cidr, ip_addresses.ip_address, incident_tickets.ticket_code) cùng các ràng buộc miền CHECK (vlan_number ∈ [1..4094], source_device_id <> target_device_id, scheduled_end > scheduled_start).", bold_prefix="Ràng buộc nghiệp vụ (UNIQUE & CHECK): ")
    add_bullet(doc, "Khởi tạo 15 chỉ mục B-Tree tối ưu cho các truy vấn tần suất cao nhất của NOC, tiêu biểu gồm idx_metrics_dev_time(device_id, collected_at) cho biểu đồ chuỗi thời gian 24 giờ, idx_alerts_status(status, severity) và idx_alerts_device_rule(device_id, rule_id) cho chống trùng cảnh báo, idx_ip_subnet(subnet_id) cho lưới IPAM và idx_audit_user(username, action) cho tra cứu kiểm toán.", bold_prefix="Chỉ mục tối ưu truy vấn (15 Indexes): ")

    # 5.8: Cấu trúc phân nhóm theo 6 cụm chức năng (chắt lọc từ mục 3.5 của ĐATN_Hong_Ngan.pdf)
    add_h2(doc, "5.8 Giao diện và kết quả thực nghiệm hệ thống")
    add_p(
        doc,
        "Thay vì dừng ở bản phác thảo tĩnh (wireframe), toàn bộ giao diện KMA-NetInfra đã được hiện thực hóa bằng HTML5, CSS3, JavaScript và SVG thuần (vận hành 100% offline). Phần này trình bày 13 màn hình thực nghiệm chụp trực tiếp từ hệ thống đang chạy, phân chia theo 06 nhóm nghiệp vụ trọng tâm (Hình 5.9 đến Hình 5.21).",
    )

    add_h3(doc, "5.8.1 Xác thực, phân quyền RBAC và điều hướng theo vai trò")
    add_p(
        doc,
        "Màn hình đăng nhập (Hình 5.9) xác thực tài khoản bằng thuật toán băm PBKDF2-SHA256 kèm cơ chế tạm khóa 5 phút sau 5 lần sai liên tiếp (HTTP 429) theo khuyến nghị OWASP [6], đồng thời hỗ trợ chọn nhanh 05 vai trò mẫu phục vụ kiểm thử. Sau khi đăng nhập với quyền Quản trị viên (admin), màn hình Tổng quan NOC (Hình 5.10) hiển thị đầy đủ 05 thẻ KPI thời gian thực (thiết bị hoạt động, cảnh báo mở, sự cố mở, tỷ lệ sử dụng IP, độ sẵn sàng SLA 30 ngày), biểu đồ Top 5 thiết bị tải CPU cao nhất và danh sách cảnh báo mới nhất.",
    )
    add_figure(doc, os.path.join(SHOT, "ui_01_login.png"), "Hình 5.9 Giao diện đăng nhập và chọn nhanh tài khoản theo 5 vai trò RBAC", width_cm=14.2, max_height_cm=8.8)
    add_figure(doc, os.path.join(SHOT, "ui_02_dashboard.png"), "Hình 5.10 Giao diện Tổng quan NOC (Dashboard) dưới quyền Quản trị viên", width_cm=14.2, max_height_cm=8.8)
    add_p(
        doc,
        "Để kiểm chứng phân quyền RBAC theo tiêu chuẩn NIST SP 800-53 [7], Hình 5.11 cho thấy khi đăng nhập bằng tài khoản Cán bộ/Giảng viên (staff — vai trò USER), thanh điều hướng tự động ẩn toàn bộ phân hệ kỹ thuật và chỉ hiển thị tình trạng chung cùng danh sách sự cố do chính người dùng tạo. Ngược lại, riêng vai trò ADMIN mới được truy cập màn hình Quản lý người dùng & RBAC (Hình 5.12) để tạo mới, phân vai trò và khóa/mở khóa tài khoản (các vai trò khác gọi API /api/users đều bị chặn với mã lỗi HTTP 403).",
    )
    add_figure(doc, os.path.join(SHOT, "ui_14_staff_view.png"), "Hình 5.11 Giao diện Tổng quan dưới quyền Cán bộ / Giảng viên (minh chứng RBAC)", width_cm=14.2, max_height_cm=8.4)
    add_figure(doc, os.path.join(SHOT, "ui_12_users_rbac.png"), "Hình 5.12 Giao diện Quản lý người dùng và phân quyền RBAC (chỉ vai trò ADMIN)", width_cm=14.2, max_height_cm=8.6)

    add_h3(doc, "5.8.2 Quản lý tài sản thiết bị và sơ đồ Topology phân tầng")
    add_p(
        doc,
        "Phân hệ sơ đồ Topology (Hình 5.13) tự động bố trí 20 thiết bị và 22 liên kết của Học viện thành 05 tầng mạng (Router biên → Firewall HA → Core Switch/WLC → Distribution/Server → Access Switch/AP) bằng SVG thuần không cần CDN ngoài; khung thiết bị và đường nối đổi màu trực tiếp theo trạng thái thực (xanh: hoạt động, vàng: bảo trì/suy hao, đỏ: mất kết nối). Song song đó, màn hình Quản lý thiết bị mạng (Hình 5.14) cho phép tra cứu tức thời theo hostname/IP/model, lọc trạng thái, xem biểu đồ CPU 24 giờ và ngừng sử dụng thiết bị theo cơ chế xóa mềm (retired).",
    )
    add_figure(doc, os.path.join(SHOT, "ui_03_topology.png"), "Hình 5.13 Giao diện Sơ đồ Topology phân tầng 5 lớp mạng Học viện Kỹ thuật Mật mã", width_cm=14.2, max_height_cm=8.6)
    add_figure(doc, os.path.join(SHOT, "ui_04_devices.png"), "Hình 5.14 Giao diện Quản lý và kiểm kê tài sản thiết bị hạ tầng mạng", width_cm=14.2, max_height_cm=8.8)

    add_h3(doc, "5.8.3 Quy hoạch VLAN, Subnet và cấp phát địa chỉ IP (IPAM)")
    add_p(
        doc,
        "Màn hình IPAM & VLAN (Hình 5.15) hợp nhất danh mục 08 VLAN phân đoạn mạng KMA, 08 dải Subnet kèm thanh phần trăm sử dụng và bản đồ lưới địa chỉ IP trực quan theo mã màu (xanh lá: trống, xanh dương: đã cấp phát, vàng: dự phòng). Khi Kỹ sư hoặc nhân viên NOC cấp phát IP, hệ thống tự động gọi /api/ipam/next-free để gợi ý địa chỉ khả dụng đầu tiên, đồng thời chặn trùng lặp IP, chồng lấn CIDR hoặc xâm phạm địa chỉ gateway/broadcast.",
    )
    add_figure(doc, os.path.join(SHOT, "ui_05_ipam.png"), "Hình 5.15 Giao diện Quản lý IPAM, danh mục VLAN, Subnet và bản đồ lưới IP", width_cm=14.2, max_height_cm=9.0)

    add_h3(doc, "5.8.4 Giám sát hiệu năng, cảnh báo và xử lý sự cố")
    add_p(
        doc,
        "Phân hệ Giám sát & Cảnh báo (Hình 5.16) hiển thị kết quả thu thập telemetry (tự động mỗi 30 giây hoặc kích hoạt tức thì) và liệt kê các cảnh báo phân cấp theo mức độ (Nghiêm trọng, Cảnh báo, Thông tin) kèm thao tác Xác nhận, Đóng hoặc Tạo phiếu sự cố trực tiếp. Các phiếu sự cố (mã INC-YYYY-NNNN) được quản lý tập trung tại màn hình Quản lý Sự cố (Hình 5.17), cưỡng chế nghiêm ngặt máy trạng thái 05 bước (open → assigned → in_progress → resolved → closed) và bắt buộc nhập biện pháp khắc phục trước khi đóng.",
    )
    add_figure(doc, os.path.join(SHOT, "ui_06_monitoring_alerts.png"), "Hình 5.16 Giao diện Giám sát hiệu năng, Cảnh báo và Luật ngưỡng", width_cm=14.2, max_height_cm=9.0)
    add_figure(doc, os.path.join(SHOT, "ui_07_incidents_maintenance.png"), "Hình 5.17 Giao diện Quản lý vòng đời phiếu sự cố hạ tầng mạng", width_cm=14.2, max_height_cm=8.6)

    add_h3(doc, "5.8.5 Điều phối bảo trì và sao lưu cấu hình (SHA-256 & Diff)")
    add_p(
        doc,
        "Màn hình Lịch Bảo trì (Hình 5.18) giúp Kỹ sư mạng lập kế hoạch bảo dưỡng có kiểm tra chống trùng khung giờ trên cùng thiết bị (HTTP 409); khi nhấn Bắt đầu, thiết bị tự chuyển sang trạng thái maintenance để luồng giám sát tạm ngưng sinh cảnh báo giả, và tự khôi phục về active khi Hoàn tất. Ở phân hệ Sao lưu Cấu hình (Hình 5.19), mỗi phiên bản running-config đều gắn mã băm SHA-256 kèm nhãn 'Toàn vẹn', hỗ trợ so sánh song song từng dòng (Side-by-Side Diff) tô màu dòng thêm/xóa và khôi phục an toàn theo nguyên tắc bất biến (tạo phiên bản mới đánh dấu restore).",
    )
    add_figure(doc, os.path.join(SHOT, "ui_11_maintenance.png"), "Hình 5.18 Giao diện Lập lịch và điều phối bảo trì thiết bị mạng", width_cm=14.2, max_height_cm=8.6)
    add_figure(doc, os.path.join(SHOT, "ui_08_backups_diff.png"), "Hình 5.19 Giao diện Sao lưu, kiểm tra toàn vẹn SHA-256 và so sánh cấu hình (Diff)", width_cm=14.2, max_height_cm=9.0)

    add_h3(doc, "5.8.6 Báo cáo SLA, xuất dữ liệu CSV và nhật ký kiểm toán")
    add_p(
        doc,
        "Phân hệ Báo cáo & SLA (Hình 5.20) tổng hợp tỷ lệ sẵn sàng 30 ngày cho từng thiết bị, tính chỉ số thời gian khắc phục trung bình (MTTR = 3 giờ) và cung cấp 05 nút xuất tệp CSV chuẩn UTF-8 BOM mở trực tiếp tiếng Việt trên Excel. Cuối cùng, màn hình Nhật ký Kiểm toán (Hình 5.21) hiển thị bản ghi append-only [7] thu nhận thực tế trong quá trình vận hành (LOGIN_SUCCESS, IP_ALLOCATE, IP_RELEASE, MAINTENANCE_STATUS, MONITOR_POLL...) kèm tài khoản, IP nguồn và dấu thời gian phục vụ truy vết an toàn thông tin.",
    )
    add_figure(doc, os.path.join(SHOT, "ui_09_reports_audit.png"), "Hình 5.20 Giao diện Báo cáo SLA, chỉ số MTTR và xuất dữ liệu CSV", width_cm=14.2, max_height_cm=8.8)
    add_figure(doc, os.path.join(SHOT, "ui_13_audit_log.png"), "Hình 5.21 Giao diện Nhật ký Kiểm toán thực tế ghi nhận thao tác người dùng", width_cm=14.2, max_height_cm=8.6)

    add_h2(doc, "5.9 Tổng kết chương 5")
    add_p(
        doc,
        "Chương 5 đã hoàn thành mục tiêu M4 với đầy đủ 08 hạng mục thiết kế hướng đối tượng (thành phần, gói, cơ chế thiết kế – triển khai, tiến trình, tuần tự, lớp ngữ cảnh, CSDL 16 bảng chuẩn 3NF kèm 15 chỉ mục) và trình bày trực quan 13 màn hình thực nghiệm chạy thật phân theo 06 cụm nghiệp vụ. Chương 6 tiếp theo tổng kết cấu trúc mã nguồn, bộ kiểm thử tự động và đo đạc hiệu năng nghiệm thu.",
    )


def build_chapter_6(doc):
    add_chapter(doc, "CHƯƠNG 6. TRIỂN KHAI, KIỂM THỬ VÀ NGHIỆM THU HỆ THỐNG")

    add_h2(doc, "6.1 Tổ chức mã nguồn và môi trường triển khai")
    add_p(
        doc,
        "Hệ thống KMA-NetInfra được xây dựng trên nền Python 3.14, Flask/Werkzeug [10] và SQLite 3 [11] trong thư mục kma-netinfra/ (lưu trữ đầy đủ tại https://github.com/thanhan2710/PTTK-HT), ánh xạ chính xác 100% theo Biểu đồ gói thiết kế ở Hình 5.2:",
    )
    add_code_block(
        doc,
        "kma-netinfra/\n"
        "├── app/\n"
        "│   ├── __init__.py, config.py, database.py, errors.py, utils.py\n"
        "│   ├── controllers/  (web_controller.py, api_controller.py)\n"
        "│   ├── security/     (auth.py — PBKDF2-SHA256, RBAC, Audit Log)\n"
        "│   ├── services/     (auth, asset, ipam, monitoring, incident,\n"
        "│   │                  maintenance, backup, report)\n"
        "│   ├── models/       (repositories.py — 16 lớp Repository)\n"
        "│   ├── engine/       (poller.py — MonitoringPoller luồng nền 30s)\n"
        "│   ├── templates/    (index.html)\n"
        "│   └── static/       (css/style.css, js/app.js)\n"
        "├── database/         (schema.sql, seed_kma.py)\n"
        "├── tests/            (test_kma_netinfra.py — 24 ca kiểm thử tự động)\n"
        "└── run.py, run.bat, requirements.txt, README.md",
        font_size=8.5,
    )

    add_h2(doc, "6.2 Kết quả hiện thực hóa các phân hệ và dữ liệu mẫu KMA")
    add_p(
        doc,
        "Khi khởi chạy bằng lệnh python run.py (hoặc tệp run.bat), hệ thống tự động khởi tạo tệp CSDL và nạp bộ dữ liệu mẫu mô phỏng sát hạ tầng Học viện Kỹ thuật Mật mã gồm: 05 khu vực (DC-KMA, Tòa TA1, Tòa TA2, Phòng Lab TB, Khu KTX–Thư viện), 06 tủ rack, 20 thiết bị mạng phân theo 05 tầng (2 Router biên VNPT/Viettel, 2 Tường lửa FortiGate HA, 2 Core Switch Catalyst 9500, 4 Distribution Switch, 5 Access Switch, 1 WLC, 2 Access Point, 2 Máy chủ AD/DNS & LMS/RADIUS), 50 cổng giao diện, 22 liên kết Topology, 08 VLAN, 08 Subnet với 69 bản ghi IP, 500 mẫu telemetry lịch sử 24 giờ, 10 luật cảnh báo, 10 cảnh báo, 08 phiếu sự cố, 05 lịch bảo trì, 06 bản sao lưu cấu hình kèm mã băm SHA-256, 15 bản ghi kiểm toán khởi tạo và 05 tài khoản đại diện đủ 05 vai trò RBAC.",
    )

    add_h2(doc, "6.3 Kiểm thử tự động và đo hiệu năng đáp ứng API")
    add_p(
        doc,
        "Áp dụng quy trình kiểm thử tích hợp hướng kịch bản [4], nhóm xây dựng bộ 24 ca kiểm thử tự động trong tệp tests/test_kma_netinfra.py sử dụng thư viện chuẩn unittest của Python. Mỗi ca kiểm thử chạy trên một bản sao CSDL độc lập nhằm bảo đảm không phụ thuộc trạng thái. Kết quả chạy thực tế đạt 24/24 ca kiểm thử thành công (100% pass) trong 21,17 giây (Bảng 6.1 và Hình 6.1).",
    )
    add_styled_table(
        doc,
        ["Nhóm ca", "Phân hệ kiểm chứng", "Nội dung kiểm thử chính", "Kết quả"],
        TEST_CASES_TABLE,
        caption="Bảng 6.1 Kết quả kiểm thử tự động các phân hệ của KMA-NetInfra",
        col_widths=[2.7, 3.5, 7.6, 2.2],
        font_size=13,
        center_cols=[0, 3],
        bold_first_col=True,
        cell_pad=(22, 22),
        keep_together=False,
    )
    add_figure(doc, os.path.join(SHOT, "ui_10_test_results.png"), "Hình 6.1 Kết quả thực thi bộ kiểm thử tự động (24/24 ca kiểm thử đạt 100%)", width_cm=14.6, max_height_cm=11.5)

    add_p(
        doc,
        "Song song với kiểm thử chức năng, nhóm tiến hành đo thời gian đáp ứng thực nghiệm của 09 REST API tiêu biểu (30 lượt lặp liên tiếp mỗi endpoint trên CSDL mẫu 16 bảng của KMA) để đối chiếu với yêu cầu phi chức năng (< 300 ms tại Bảng 3.15). Kết quả chi tiết được tổng hợp ở Bảng 6.2.",
    )
    add_styled_table(
        doc,
        ["API Endpoint", "Nghiệp vụ thực thi", "TB (ms)", "P95 (ms)", "Đánh giá"],
        API_BENCHMARK_TABLE,
        caption="Bảng 6.2 Kết quả đo hiệu năng đáp ứng thực nghiệm các REST API chính (< 300 ms)",
        col_widths=[5.4, 5.2, 1.8, 1.9, 1.7],
        font_size=13,
        center_cols=[2, 3, 4],
        bold_first_col=True,
        cell_pad=(24, 24),
        keep_together=True,
    )

    add_h2(doc, "6.4 Đánh giá kết quả thực nghiệm")
    add_p(doc, "Từ kết quả kiểm thử tự động (Bảng 6.1), đo hiệu năng (Bảng 6.2) và vận hành thực tế 13 màn hình giao diện (Mục 5.8), nhóm rút ra ba đánh giá định lượng trọng tâm:")
    add_bullet(doc, "Tất cả 08 API đọc dữ liệu cốt lõi đều phản hồi trung bình chỉ từ 5,10 ms đến 6,75 ms (P95 ≤ 9,31 ms), nhanh hơn trên 30 lần so với ngưỡng yêu cầu 300 ms; ngay cả thao tác ghi nặng nhất là POST /api/monitoring/poll (thu thập 20 thiết bị và đánh giá 10 luật cảnh báo) cũng chỉ mất trung bình 18,17 ms (P95 = 21,17 ms). Kết quả này khẳng định hiệu quả của 15 chỉ mục B-Tree và chế độ SQLite WAL.", bold_prefix="Hiệu năng đáp ứng vượt trội yêu cầu: ")
    add_bullet(doc, "Toàn bộ cơ chế bảo mật thiết kế đều được kiểm chứng bằng mã kiểm thử tự động: băm PBKDF2-SHA256, khóa tài khoản tạm 5 phút sau 5 lần đăng nhập sai (HTTP 429), tách biệt 05 vai trò RBAC (chặn HTTP 403 và tự ghi ACCESS_DENIED), phát hiện tức thời khi nội dung cấu hình sao lưu bị sửa đổi trái phép nhờ SHA-256 và chặn thao tác khôi phục lỗi.", bold_prefix="An toàn, phân quyền và toàn vẹn được kiểm chứng chặt chẽ: ")
    add_bullet(doc, "Ứng dụng không phụ thuộc bất kỳ thư viện CDN hay dịch vụ đám mây ngoài nào, khởi chạy trọn gói chỉ bằng một lệnh duy nhất (python run.py hoặc run.bat), phù hợp triển khai thử nghiệm trong mạng nội bộ cách ly (air-gapped) tại Học viện.", bold_prefix="Khả năng triển khai độc lập và tính sẵn sàng cao: ")

    add_h2(doc, "6.5 Tổng kết chương 6")
    add_p(
        doc,
        "Chương 6 đã hoàn thành mục tiêu M5 khi chứng minh bản thiết kế hướng đối tượng ở các chương trước được chuyển hóa trọn vẹn thành phần mềm KMA-NetInfra chạy ổn định, nạp đủ bộ dữ liệu hạ tầng KMA, đạt 24/24 ca kiểm thử tự động (100% pass) và thời gian đáp ứng API trung bình chỉ từ 5,10 đến 18,17 ms.",
    )


def build_conclusion_refs_appendix(doc):
    # KẾT LUẬN: bố cục 3 phần đánh số rõ ràng theo ĐATN_Hong_Ngan.pdf (1. Kết quả đạt được, 2. Ưu điểm và hạn chế, 3. Hướng phát triển)
    add_chapter(doc, "KẾT LUẬN")
    add_p(
        doc,
        "Đồ án môn học Phân tích Thiết kế Hệ thống Thông tin với Đề tài 27: “Phân tích và thiết kế hệ thống Quản lý hạ tầng mạng của Học viện Kỹ thuật mật mã” đã được nhóm triển khai bài bản từ khảo sát nghiệp vụ, mô hình hóa hướng đối tượng theo chuẩn UML 2.5 đến hiện thực hóa và kiểm thử nghiệm thu hoàn chỉnh hệ thống KMA-NetInfra.",
    )

    add_sub_label(doc, "1. Kết quả đạt được (Đối chiếu mục tiêu M1–M5 ở Lời mở đầu)")
    add_p(
        doc,
        "Toàn bộ 05 mục tiêu cụ thể (M1 đến M5) đề ra trong phần Lời mở đầu đều đã được hoàn thành đầy đủ và có minh chứng kiểm chứng rõ ràng trong báo cáo cũng như sản phẩm phần mềm (Bảng K.1).",
    )
    add_styled_table(
        doc,
        ["Mục tiêu ở Lời mở đầu", "Kết quả đạt được trong đồ án", "Minh chứng đối chiếu"],
        [
            ("M1: Khảo sát hiện trạng & hệ thống tương tự", "Phân tích rõ đặc thù hạ tầng mạng KMA; so sánh 05 hệ thống thực tế (Zabbix, NetBox, SolarWinds, PRTG, LibreNMS); xác định 05 nhóm người dùng cuối, các bên liên quan và kiến trúc 04 tầng.", "Chương 2 (Bảng 2.1–2.3, Hình 2.1)"),
            ("M2: Xác định đầy đủ yêu cầu hệ thống", "Mô tả 06 quy trình nghiệp vụ kèm 04 biểu đồ hoạt động UML; xây dựng biểu đồ Use Case tổng quát và 03 biểu đồ chi tiết; đặc tả đầy đủ 14/14 Use Case theo mẫu 8 dòng; xác định yêu cầu phi chức năng và hệ thống.", "Chương 3 (Hình 3.1–3.8, Bảng 3.1–3.16)"),
            ("M3: Phân tích hướng đối tượng (OOAD)", "Xây dựng kiến trúc phân tích BCE, mô hình miền 17 thực thể cùng bản số, 03 biểu đồ tuần tự pha phân tích và 05 cơ chế phân tích dùng chung.", "Chương 4 (Hình 4.1–4.5, Bảng 4.1)"),
            ("M4: Thiết kế chi tiết hệ thống & giao diện", "Thiết kế 07 hệ thống con, biểu đồ gói, ánh xạ cơ chế thiết kế – triển khai, mô hình tiến trình, tuần tự thiết kế, lớp ngữ cảnh, CSDL 16 bảng chuẩn 3NF kèm 15 chỉ mục và 13 màn hình thực nghiệm.", "Chương 5 (Hình 5.1–5.21, Bảng 5.1–5.2)"),
            ("M5: Hiện thực hóa 100% phần mềm & kiểm thử", "Xây dựng hoàn chỉnh KMA-NetInfra (Flask + SQLite WAL + SPA offline), nạp đủ dữ liệu KMA, đạt 24/24 ca kiểm thử tự động (100% pass) với độ trễ API trung bình 5,1–18,2 ms.", "Chương 6 (Bảng 6.1–6.2, Hình 6.1) & kma-netinfra/"),
        ],
        caption="Bảng K.1 Đối chiếu kết quả đạt được với các mục tiêu đặt ra ở Lời mở đầu",
        col_widths=[3.8, 7.6, 4.6],
        font_size=13,
        bold_first_col=True,
        cell_pad=(32, 32),
        keep_together=False,
    )

    add_sub_label(doc, "2. Ưu điểm và hạn chế của hệ thống")
    add_p(
        doc,
        "Ưu điểm nổi bật của KMA-NetInfra là tính nhất quán cao giữa hồ sơ thiết kế OOAD/UML và mã nguồn cài đặt thực tế, gom gọn 06 nghiệp vụ quản trị mạng thiết yếu trên một giao diện web nhẹ, vận hành 100% offline và bảo đảm tốt các yêu cầu an toàn thông tin (PBKDF2-SHA256, RBAC 5 vai trò, SHA-256 kiểm tra toàn vẹn cấu hình, Audit Log append-only).",
    )
    add_p(
        doc,
        "Bên cạnh đó, trong khuôn khổ một đồ án môn học, hệ thống vẫn tồn tại ba giới hạn: (1) dữ liệu giám sát telemetry hiện dùng bộ mô phỏng dao động thực tế thay vì truy vấn trực tiếp qua SNMPv3/NetFlow tới thiết bị Cisco/Fortinet vật lý; (2) cơ sở dữ liệu SQLite gọn nhẹ cho triển khai thử nghiệm nhưng chưa phù hợp khi mở rộng hàng nghìn thiết bị với nhiều máy chủ ghi đồng thời; (3) cảnh báo mới hiển thị trên giao diện NOC, chưa tích hợp gửi thông báo đẩy qua Telegram hoặc Email ngoài hệ thống.",
    )

    add_sub_label(doc, "3. Hướng phát triển trong tương lai")
    add_p(
        doc,
        "Nhờ kiến trúc phân tầng tách biệt rõ ràng đã thiết kế, hệ thống có thể nâng cấp thuận lợi theo ba hướng: (1) bổ sung trình điều khiển SNMPv3/SSH (PySNMP/Netmiko) để đọc chỉ số và tự động lấy running-config trực tiếp từ thiết bị mạng vật lý tại Học viện; (2) nâng cấp tầng lưu trữ lên PostgreSQL kết hợp TimescaleDB để quản lý chuỗi thời gian quy mô lớn; (3) tích hợp cảnh báo đa kênh (Telegram Bot, Email) cùng mô hình học máy phát hiện sớm bất thường lưu lượng mạng.",
    )

    # TÀI LIỆU THAM KHẢO (chuẩn IEEE có thụt treo và nghiêng nhan đề như ĐATN_Hong_Ngan.pdf)
    add_chapter(doc, "TÀI LIỆU THAM KHẢO", page_break=True)
    for tag, prefix, italic_title, suffix in REFERENCES:
        add_reference_item(doc, tag, prefix, italic_title, suffix)

    # PHỤ LỤC (gọn gàng trong trọn 1 trang cuối, không thừa dòng sang trang kế tiếp)
    add_chapter(doc, "PHỤ LỤC", page_break=True)
    add_sub_label(doc, "Phụ lục A. Trích yếu lược đồ SQL DDL (database/schema.sql)", space_before=2, space_after=2)
    add_code_block(
        doc,
        "CREATE TABLE IF NOT EXISTS devices (\n"
        "  id INTEGER PRIMARY KEY AUTOINCREMENT, hostname TEXT NOT NULL UNIQUE,\n"
        "  asset_tag TEXT NOT NULL UNIQUE, management_ip TEXT NOT NULL UNIQUE,\n"
        "  device_type TEXT NOT NULL CHECK (device_type IN ('CORE_SWITCH','DISTRIBUTION_SWITCH',\n"
        "    'ACCESS_SWITCH','ROUTER','FIREWALL','WIRELESS_CONTROLLER','ACCESS_POINT','SERVER','LOAD_BALANCER')),\n"
        "  rack_id INTEGER REFERENCES racks(id), critical_level TEXT NOT NULL DEFAULT 'MEDIUM',\n"
        "  status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','down','maintenance','retired'))\n"
        ");\n"
        "CREATE TABLE IF NOT EXISTS config_backups (\n"
        "  id INTEGER PRIMARY KEY AUTOINCREMENT, device_id INTEGER NOT NULL REFERENCES devices(id),\n"
        "  version_tag TEXT NOT NULL, config_content TEXT NOT NULL, checksum_sha256 TEXT NOT NULL,\n"
        "  created_by INTEGER NOT NULL REFERENCES users(id), created_at TEXT NOT NULL\n"
        ");",
        font_size=7.6,
    )

    add_sub_label(doc, "Phụ lục B. Danh mục nhóm REST API chính của KMA-NetInfra", space_before=4, space_after=2)
    add_styled_table(
        doc,
        ["Nhóm phân hệ", "Các Endpoint tiêu biểu", "Quyền tối thiểu"],
        [
            ("Xác thực & User", "POST /api/auth/login, /logout, /auth/me, CRUD /api/users", "Công khai / ADMIN"),
            ("Thiết bị & Topo", "CRUD /api/devices, /interfaces, GET /api/topology, /links", "STAFF / ENGINEER"),
            ("IPAM & VLAN", "CRUD /api/vlans, /subnets, /ipam/next-free, /allocate, /release", "STAFF / OPERATOR / ENG"),
            ("Giám sát & Alert", "GET /api/monitoring/overview, POST /poll, /alerts/ack, /resolve", "STAFF / OPERATOR"),
            ("Sự cố & Bảo trì", "GET/POST /api/incidents, /assign, /status; /api/maintenance", "USER / OPERATOR / ENG"),
            ("Sao lưu & SLA", "GET/POST /devices/<id>/backups, /diff, /restore; /reports/sla", "STAFF / ENG / LEADER"),
        ],
        col_widths=[3.6, 8.2, 4.2],
        font_size=13,
        bold_first_col=True,
        cell_pad=(16, 16),
        keep_together=False,
    )

    add_sub_label(doc, "Phụ lục C. Hướng dẫn cài đặt và chạy nghiệm thu", space_before=2, space_after=2)
    add_p(doc, "1. Clone: git clone https://github.com/thanhan2710/PTTK-HT.git và mở thư mục kma-netinfra/.", indent=False, space_after=1)
    add_p(doc, "2. Cài đặt & chạy: pip install -r requirements.txt && python run.py (hoặc chạy run.bat trên Windows).", indent=False, space_after=1)
    add_p(doc, "3. Mở http://127.0.0.1:5055; tài khoản mẫu: admin/Admin@123, neteng/NetEng@123, noc/Noc@123, leader/Leader@123, staff/Staff@123.", indent=False, space_after=1)
    add_p(doc, "4. Chạy 24 ca kiểm thử tự động: python -m unittest discover -s tests -v (21 sơ đồ PlantUML nằm tại diagrams/puml/).", indent=False, space_after=0)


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
