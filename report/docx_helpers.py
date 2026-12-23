"""Các hàm hỗ trợ tạo tài liệu Word (.docx) chuẩn mẫu báo cáo Học viện Kỹ thuật Mật mã."""
import os
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

FONT_NAME = "Times New Roman"
BLACK = RGBColor(0x00, 0x00, 0x00)
DARK = BLACK


def _set_style_font(style, name=FONT_NAME, size=13, bold=None, italic=None, color=BLACK):
    style.font.name = name
    if size is not None:
        style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if italic is not None:
        style.font.italic = italic
    if color is not None:
        style.font.color.rgb = color
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("asciiTheme", "hAnsiTheme", "csTheme", "eastAsiaTheme"):
        qattr = qn(f"w:{attr}")
        if qattr in rFonts.attrib:
            del rFonts.attrib[qattr]
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rFonts.set(qn(f"w:{attr}"), name)


def _get_or_add_para_style(doc, name):
    try:
        return doc.styles[name]
    except KeyError:
        return doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)


def init_document():
    doc = Document()

    # Kiểu Normal chuẩn Times New Roman 13pt, đen thuần, giãn dòng 1.25
    normal = doc.styles["Normal"]
    _set_style_font(normal, FONT_NAME, size=13, bold=False, italic=False, color=BLACK)
    pf = normal.paragraph_format
    pf.line_spacing = 1.25
    pf.space_before = Pt(0)
    pf.space_after = Pt(4)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # Heading 1 (căn giữa, 16pt đậm, IN HOA), Heading 2 (trái, 13.5pt đậm), Heading 3 (trái, 13pt đậm nghiêng)
    h_specs = [
        ("Heading 1", 16, True, False, 4, 10, WD_ALIGN_PARAGRAPH.CENTER),
        ("Heading 2", 13.5, True, False, 10, 4, WD_ALIGN_PARAGRAPH.LEFT),
        ("Heading 3", 13, True, True, 6, 3, WD_ALIGN_PARAGRAPH.LEFT),
    ]
    for sname, sz, bold, italic, sb, sa, align in h_specs:
        st = doc.styles[sname]
        _set_style_font(st, FONT_NAME, size=sz, bold=bold, italic=italic, color=BLACK)
        st.paragraph_format.alignment = align
        st.paragraph_format.first_line_indent = Cm(0)
        st.paragraph_format.space_before = Pt(sb)
        st.paragraph_format.space_after = Pt(sa)
        st.paragraph_format.keep_with_next = True

    # Style cho chú thích Hình và Bảng (giống mẫu ĐATN_Hong_Ngan: đậm, căn giữa)
    cap_fig = _get_or_add_para_style(doc, "CaptionFigure")
    _set_style_font(cap_fig, FONT_NAME, size=12, bold=True, italic=False, color=BLACK)
    cap_fig.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_fig.paragraph_format.first_line_indent = Cm(0)
    cap_fig.paragraph_format.space_before = Pt(3)
    cap_fig.paragraph_format.space_after = Pt(8)

    cap_tbl = _get_or_add_para_style(doc, "CaptionTable")
    _set_style_font(cap_tbl, FONT_NAME, size=12, bold=True, italic=False, color=BLACK)
    cap_tbl.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_tbl.paragraph_format.first_line_indent = Cm(0)
    cap_tbl.paragraph_format.space_before = Pt(8)
    cap_tbl.paragraph_format.space_after = Pt(4)
    cap_tbl.paragraph_format.keep_with_next = True

    # Cấu hình các style tích hợp toc 1..4 (tên chữ thường đúng chuẩn OOXML Word)
    toc_specs = (
        ("toc 1", 0.0, True, 12.5, 3, 1.5, 1.15),
        ("toc 2", 0.6, False, 12.0, 0, 1.0, 1.15),
        ("toc 3", 1.2, False, 12.0, 0, 1.0, 1.15),
        ("toc 4", 0.0, False, 12.0, 0, 1.0, 1.12),
    )
    for toc_name, indent_cm, bold_flag, sz, sb, sa, ls in toc_specs:
        tst = _get_or_add_para_style(doc, toc_name)
        _set_style_font(tst, FONT_NAME, size=sz, bold=bold_flag, italic=False, color=BLACK)
        tst.paragraph_format.first_line_indent = Cm(0)
        tst.paragraph_format.left_indent = Cm(indent_cm)
        tst.paragraph_format.line_spacing = ls
        tst.paragraph_format.space_before = Pt(sb)
        tst.paragraph_format.space_after = Pt(sa)

    # Section 1 mặc định: Trang bìa chính & bìa phụ (có khung viền đen theo vùng văn bản, không đánh số trang)
    configure_section(doc.sections[0], border=True)
    return doc


def configure_section(sec, border=False):
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    # Xóa khung viền cũ nếu có
    for el in list(sec._sectPr):
        if el.tag.endswith("pgBorders"):
            sec._sectPr.remove(el)

    if border:
        # Lề bìa & khung viền đôi (double border) giống ĐATN_Hong_Ngan.pdf
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.8)
        sec.right_margin = Cm(2.0)
        pgBorders = parse_xml(
            f'<w:pgBorders {nsdecls("w")} w:offsetFrom="text">'
            '<w:top w:val="double" w:sz="12" w:space="18" w:color="000000"/>'
            '<w:left w:val="double" w:sz="12" w:space="18" w:color="000000"/>'
            '<w:bottom w:val="double" w:sz="12" w:space="18" w:color="000000"/>'
            '<w:right w:val="double" w:sz="12" w:space="18" w:color="000000"/>'
            "</w:pgBorders>"
        )
        sec._sectPr.append(pgBorders)
    else:
        # Lề chuẩn A4 Học viện: trái 3.0cm (đóng gáy), phải 2.0cm, trên 2.5cm, dưới 2.5cm
        sec.top_margin = Cm(2.5)
        sec.bottom_margin = Cm(2.5)
        sec.left_margin = Cm(3.0)
        sec.right_margin = Cm(2.0)


def _clear_header_footer(hf):
    for p in list(hf.paragraphs):
        p.text = ""
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)


def add_new_section(doc, border=False, page_num_fmt=None, page_num_start=None):
    """Tạo section mới sang trang mới, tùy chọn khung viền và định dạng đánh số trang (None / lowerRoman / decimal)."""
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section(sec, border=border)
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False
    _clear_header_footer(sec.header)
    _clear_header_footer(sec.footer)

    # Xóa pgNumType cũ nếu thừa kế
    for el in list(sec._sectPr):
        if el.tag.endswith("pgNumType"):
            sec._sectPr.remove(el)

    if page_num_fmt:
        start_attr = f' w:start="{page_num_start}"' if page_num_start is not None else ""
        pg_num_type = parse_xml(f'<w:pgNumType {nsdecls("w")} w:fmt="{page_num_fmt}"{start_attr}/>')
        sec._sectPr.append(pg_num_type)

        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run()
        run.font.name = FONT_NAME
        run.font.size = Pt(12)
        run.font.color.rgb = BLACK
        fld1 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>')
        instr = parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> PAGE </w:instrText>')
        fld2 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>')
        fld3 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')
        for el in (fld1, instr, fld2, fld3):
            run._r.append(el)

    return sec


def start_body_section(doc):
    """Tương thích ngược: tạo section nội dung đánh số trang Ả Rập từ 1."""
    return add_new_section(doc, border=False, page_num_fmt="decimal", page_num_start=1)


def add_toc_field(doc, instr_text=' TOC \\o "1-3" \\h \\z \\u '):
    """Chèn trường Mục lục / Danh mục hình / Danh mục bảng tự động của Word."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run()
    run.font.name = FONT_NAME
    run.font.size = Pt(12.5)
    run.font.color.rgb = BLACK
    fld1 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>')
    instr = parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve">{instr_text}</w:instrText>')
    fld2 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>')
    placeholder = parse_xml(f'<w:t {nsdecls("w")}>Nhấn chuột phải chọn Update Field để cập nhật danh mục.</w:t>')
    fld3 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')
    for el in (fld1, instr, fld2, placeholder, fld3):
        run._r.append(el)
    return p


def add_centered_rule(doc, width_cm=4.8, sz="8", space_after=6):
    """Vẽ đường kẻ ngang ngắn căn giữa (dùng dưới tên Học viện trên trang bìa)."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = tbl._tbl.tblPr
    tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="000000"/>'
            '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            "</w:tblBorders>"
        )
    )
    cell = tbl.rows[0].cells[0]
    cell.width = Cm(width_cm)
    _set_cell_margins(cell, top=0, bottom=0, left=0, right=0)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run("")
    r.font.size = Pt(2)

    if space_after > 0:
        sp = doc.add_paragraph()
        sp.paragraph_format.first_line_indent = Cm(0)
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(space_after)
        sp.paragraph_format.line_spacing = 1.0
    return tbl


def add_signature_block(doc, title_line, bold_title=False, space_before=16):
    """Chèn khối ngày tháng và chữ ký căn giữa ở nửa phải trang giống mẫu KMA."""
    if space_before > 0:
        sp = doc.add_paragraph()
        sp.paragraph_format.first_line_indent = Cm(0)
        sp.paragraph_format.space_before = Pt(space_before)
        sp.paragraph_format.space_after = Pt(0)
        sp.paragraph_format.line_spacing = 1.0

    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl._tbl.tblPr.append(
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
    c0, c1 = tbl.rows[0].cells[0], tbl.rows[0].cells[1]
    c0.width = Cm(6.8)
    c1.width = Cm(9.2)
    _set_cell_margins(c0, top=0, bottom=0, left=0, right=0)
    _set_cell_margins(c1, top=0, bottom=0, left=0, right=0)

    p0 = c0.paragraphs[0]
    p0.paragraph_format.space_after = Pt(0)

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.first_line_indent = Cm(0)
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(6)
    r1 = p1.add_run("Hà Nội, ngày ...... tháng ...... năm 2026")
    r1.font.name = FONT_NAME
    r1.font.size = Pt(13)
    r1.font.italic = True
    r1.font.color.rgb = BLACK

    p2 = c1.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.first_line_indent = Cm(0)
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(0)
    r2 = p2.add_run(title_line)
    r2.font.name = FONT_NAME
    r2.font.size = Pt(13)
    r2.font.bold = bold_title
    r2.font.color.rgb = BLACK
    return tbl


def add_center_title(doc, text, size=15, bold=True, space_before=6, space_after=12, page_break=False):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.font.name = FONT_NAME
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = BLACK
    return p


def add_chapter(doc, text, page_break=True):
    p = doc.add_heading(text, level=1)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    if page_break:
        p.paragraph_format.page_break_before = True
    return p


def add_h2(doc, text):
    p = doc.add_heading(text, level=2)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    return p


def add_h3(doc, text):
    p = doc.add_heading(text, level=3)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    return p


def add_sub_label(doc, text, space_before=8, space_after=4):
    """Tiêu đề mục nhỏ đậm thụt đầu dòng (dùng trong Lời mở đầu / Kết luận, không đưa vào Mục lục)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(1.0)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = FONT_NAME
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = BLACK
    return p


def add_p(doc, text, bold_prefix=None, indent=True, space_after=4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(1.0) if indent else Cm(0)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(space_after)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = FONT_NAME
        rb.font.size = Pt(13)
        rb.font.bold = True
        rb.font.color.rgb = BLACK
    r = p.add_run(text)
    r.font.name = FONT_NAME
    r.font.size = Pt(13)
    r.font.color.rgb = BLACK
    return p


def add_bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(2)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = FONT_NAME
        rb.font.size = Pt(13)
        rb.font.bold = True
        rb.font.color.rgb = BLACK
    r = p.add_run(text)
    r.font.name = FONT_NAME
    r.font.size = Pt(13)
    r.font.color.rgb = BLACK
    return p


def add_reference_item(doc, tag, prefix, italic_title, suffix=""):
    """Chèn 1 mục Tài liệu tham khảo chuẩn IEEE có thụt treo (hanging indent) và nghiêng nhan đề."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(1.1)
    p.paragraph_format.first_line_indent = Cm(-1.1)
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(1.1))

    for txt, is_italic in ((f"{tag}\t{prefix}", False), (italic_title, True), (suffix, False)):
        if not txt:
            continue
        r = p.add_run(txt)
        r.font.name = FONT_NAME
        r.font.size = Pt(13)
        r.font.italic = is_italic
        r.font.color.rgb = BLACK
    return p


def add_code_block(doc, code_text, font_size=8.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.left_indent = Cm(0.2)
    p.paragraph_format.right_indent = Cm(0.2)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.05
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F4F6F9"/>'))
    r = p.add_run(code_text)
    r.font.name = "Consolas"
    r.font.size = Pt(font_size)
    r.font.color.rgb = BLACK
    return p


def _set_cell_margins(cell, top=70, bottom=70, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        "</w:tcMar>"
    )
    tcPr.append(tcMar)


def _set_table_black_borders(table, sz="4"):
    tblPr = table._tbl.tblPr
    for el in list(tblPr):
        if el.tag.endswith("tblBorders"):
            tblPr.remove(el)
    tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="000000"/>'
            f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="000000"/>'
            f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="000000"/>'
            f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="000000"/>'
            f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="000000"/>'
            f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="000000"/>'
            "</w:tblBorders>"
        )
    )


def _set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))


def _append_tc_field(paragraph, text, flag):
    """Chèn trường TC ẩn vào đoạn caption (mức 4 dùng style toc 4 thường, tách biệt toc 1 đậm của Mục lục)."""
    from xml.sax.saxutils import escape
    safe_text = escape(text.replace('"', '\\"'))
    run = paragraph.add_run()
    fld1 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>')
    instr = parse_xml(
        f'<w:instrText {nsdecls("w")} xml:space="preserve"> TC "{safe_text}" \\f {flag} \\l "4" </w:instrText>'
    )
    fld2 = parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>')
    for el in (fld1, instr, fld2):
        run._r.append(el)


def add_booktabs_table(doc, headers, rows, col_widths=None, font_size=13):
    """Bảng phong cách booktabs (chỉ có đường kẻ ngang, không kẻ dọc) giống Danh mục từ viết tắt trong ĐATN_Hong_Ngan.pdf."""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = table._tbl.tblPr
    for el in list(tblPr):
        if el.tag.endswith("tblBorders"):
            tblPr.remove(el)
    tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
            '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
            "</w:tblBorders>"
        )
    )

    hdr_row = table.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    for j, h in enumerate(headers):
        cell = hdr_row.cells[j]
        _set_cell_margins(cell, top=55, bottom=65, left=80, right=80)
        tcPr = cell._tc.get_or_add_tcPr()
        tcPr.append(
            parse_xml(
                f'<w:tcBorders {nsdecls("w")}>'
                '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
                "</w:tcBorders>"
            )
        )
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(str(h))
        r.font.name = FONT_NAME
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = BLACK

    for i, row in enumerate(rows):
        tr = table.rows[i + 1]
        _set_row_cant_split(tr)
        for j, val in enumerate(row):
            cell = tr.cells[j]
            _set_cell_margins(cell, top=40, bottom=40, left=80, right=80)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(val))
            r.font.name = FONT_NAME
            r.font.size = Pt(font_size)
            r.font.color.rgb = BLACK

    if col_widths:
        for row in table.rows:
            for j, w in enumerate(col_widths):
                row.cells[j].width = Cm(w)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)
    return table


def _write_rich_cell_lines(cell, text, font_size=13, align=WD_ALIGN_PARAGRAPH.LEFT, bold_first_line=False, bold_bullet_labels=False, keep_next=False):
    """Ghi văn bản nhiều dòng vào ô bảng, hỗ trợ tô đậm nhãn đầu dòng dạng '• Nhãn: nội dung'."""
    lines = str(text).split("\n")
    for idx, line in enumerate(lines):
        p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
        p.alignment = align
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2 if idx < len(lines) - 1 else 0)
        p.paragraph_format.line_spacing = 1.12
        if keep_next:
            p.paragraph_format.keep_with_next = True

        if bold_bullet_labels and line.startswith("• ") and ":" in line:
            prefix, rest = line.split(":", 1)
            r_pre = p.add_run(prefix + ":")
            r_pre.font.name = FONT_NAME
            r_pre.font.size = Pt(font_size)
            r_pre.font.bold = True
            r_pre.font.color.rgb = BLACK
            r_rest = p.add_run(rest)
            r_rest.font.name = FONT_NAME
            r_rest.font.size = Pt(font_size)
            r_rest.font.color.rgb = BLACK
        else:
            r = p.add_run(line)
            r.font.name = FONT_NAME
            r.font.size = Pt(font_size)
            r.font.bold = (bold_first_line and idx == 0)
            r.font.color.rgb = BLACK


def add_styled_table(
    doc,
    headers,
    rows,
    caption=None,
    col_widths=None,
    font_size=13,
    center_cols=None,
    bold_first_col=False,
    bold_bullet_labels=False,
    cell_pad=(44, 44),
    keep_together=False,
):
    """Bảng học thuật đen-trắng chuẩn mẫu KMA (Times New Roman 13pt, viền đen mảnh, lặp tiêu đề khi ngắt trang)."""
    if caption:
        cp = doc.add_paragraph(caption, style="CaptionTable")
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _append_tc_field(cp, caption, "T")

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    _set_table_black_borders(table, sz="4")

    center_set = set(center_cols or [])

    # Hàng tiêu đề (lặp lại khi ngắt trang)
    hdr_row = table.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    for j, h in enumerate(headers):
        cell = hdr_row.cells[j]
        _set_cell_margins(cell, top=cell_pad[0], bottom=cell_pad[1], left=90, right=90)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(str(h))
        r.font.name = FONT_NAME
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = BLACK
        p.paragraph_format.keep_with_next = True

    last_idx = len(rows) - 1
    for i, row in enumerate(rows):
        tr = table.rows[i + 1]
        _set_row_cant_split(tr)
        for j, val in enumerate(row):
            cell = tr.cells[j]
            _set_cell_margins(cell, top=cell_pad[0], bottom=cell_pad[1], left=90, right=90)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            align = WD_ALIGN_PARAGRAPH.CENTER if j in center_set else WD_ALIGN_PARAGRAPH.LEFT
            _write_rich_cell_lines(
                cell,
                val,
                font_size=font_size,
                align=align,
                bold_first_line=(bold_first_col and j == 0),
                bold_bullet_labels=bold_bullet_labels,
                keep_next=(keep_together and i < last_idx),
            )

    if col_widths:
        for row in table.rows:
            for j, w in enumerate(col_widths):
                row.cells[j].width = Cm(w)

    sp = doc.add_paragraph()
    sp.paragraph_format.first_line_indent = Cm(0)
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return table


def add_usecase_table(doc, uc_dict, caption):
    """Bảng đặc tả Use Case đúng mẫu 8 dòng (Times New Roman 13pt, định dạng đa dòng rõ ràng)."""
    rows = [
        ("Use Case", uc_dict["name"]),
        ("Actor", uc_dict["actor"]),
        ("Brief Description", uc_dict["brief"]),
        ("Pre-Conditions", uc_dict["pre"]),
        ("Basic Flows", uc_dict["basic"]),
        ("Alternative Flows", uc_dict["alt"]),
        ("Post-Conditions", uc_dict["post"]),
        ("Special Requirements", uc_dict["special"]),
    ]
    cp = doc.add_paragraph(caption, style="CaptionTable")
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _append_tc_field(cp, caption, "T")

    table = doc.add_table(rows=len(rows), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    _set_table_black_borders(table, sz="4")

    for i, (k, v) in enumerate(rows):
        tr = table.rows[i]
        _set_row_cant_split(tr)
        c0, c1 = tr.cells[0], tr.cells[1]
        c0.width = Cm(4.2)
        c1.width = Cm(11.8)
        _set_cell_margins(c0, top=42, bottom=42, left=85, right=85)
        _set_cell_margins(c1, top=42, bottom=42, left=85, right=85)
        c0.vertical_alignment = WD_ALIGN_VERTICAL.TOP
        c1.vertical_alignment = WD_ALIGN_VERTICAL.TOP

        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p0.paragraph_format.first_line_indent = Cm(0)
        p0.paragraph_format.space_before = Pt(0)
        p0.paragraph_format.space_after = Pt(0)
        p0.paragraph_format.line_spacing = 1.15
        if i < len(rows) - 1:
            p0.paragraph_format.keep_with_next = True
        r0 = p0.add_run(k)
        r0.font.name = FONT_NAME
        r0.font.size = Pt(13)
        r0.font.bold = True
        r0.font.color.rgb = BLACK

        lines = str(v).split("\n")
        for idx, line in enumerate(lines):
            p1 = c1.paragraphs[0] if idx == 0 else c1.add_paragraph()
            p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p1.paragraph_format.first_line_indent = Cm(0)
            p1.paragraph_format.space_before = Pt(0)
            p1.paragraph_format.space_after = Pt(2 if idx < len(lines) - 1 else 0)
            p1.paragraph_format.line_spacing = 1.14
            if i < len(rows) - 1:
                p1.paragraph_format.keep_with_next = True
            r1 = p1.add_run(line)
            r1.font.name = FONT_NAME
            r1.font.size = Pt(13)
            r1.font.color.rgb = BLACK
            if i == 0:
                r1.font.bold = True

    sp = doc.add_paragraph()
    sp.paragraph_format.first_line_indent = Cm(0)
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_figure(doc, img_path, caption, width_cm=15.2, max_height_cm=19.2):
    if not os.path.exists(img_path):
        add_p(doc, f"[Thiếu hình ảnh: {img_path}]", indent=False)
        return
    from PIL import Image
    with Image.open(img_path) as im:
        iw, ih = im.size
    eff_w = width_cm
    eff_h = eff_w * (ih / iw)
    if eff_h > max_height_cm:
        eff_w = max_height_cm * (iw / ih)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(img_path, width=Cm(eff_w))

    cp = doc.add_paragraph(caption, style="CaptionFigure")
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _append_tc_field(cp, caption, "F")
