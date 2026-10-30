"""
build_full_document.py
Generates the complete 41-page Cricket Registry SRS Template Word document.
"""

import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

def set_cell_shading(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{color_hex}"/>'))

def build_wireframe_element_table(doc, table_title, elements):
    p_tab_cap = doc.add_paragraph()
    p_tab_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tab_cap.paragraph_format.space_before = Pt(4)
    p_tab_cap.paragraph_format.space_after = Pt(4)
    
    r1 = p_tab_cap.add_run("Table ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11)
    r1.font.bold = True
    fld = parse_xml(r'<w:fldSimple %s w:instr="SEQ Table \* ARABIC"/>' % nsdecls('w'))
    r_f = p_tab_cap.add_run()
    r_f.font.name = "Times New Roman"
    r_f.font.size = Pt(11)
    r_f.font.bold = True
    r_f._r.append(fld)
    r2 = p_tab_cap.add_run(f" : {table_title}")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(10.5)
    r2.font.bold = True
    
    table = doc.add_table(rows=len(elements) + 1, cols=5)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = table._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'  <w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'</w:tblBorders>'
    ))
    
    headers = ["Sr NO.", "Element", "As Fan", "As Manager", "As Admin"]
    col_widths = [Inches(0.6), Inches(1.5), Inches(1.4), Inches(1.3), Inches(1.4)]
    
    hdr_row = table.rows[0]
    for idx, h_text in enumerate(headers):
        cell = hdr_row.cells[idx]
        cell.width = col_widths[idx]
        set_cell_shading(cell, "F2F4F7")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(h_text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.5)
        r.font.bold = True
        
    for r_idx, item in enumerate(elements):
        row = table.rows[r_idx + 1]
        for c_idx in range(5):
            cell = row.cells[c_idx]
            cell.width = col_widths[c_idx]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(1.5)
            p.paragraph_format.space_after = Pt(1.5)
            r = p.add_run(str(item[c_idx]))
            r.font.name = "Times New Roman"
            r.font.size = Pt(8.5)

def build_use_case_table(doc, table_title, uc_data):
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(6)
    p_cap.paragraph_format.space_after = Pt(4)
    
    r1 = p_cap.add_run("Table ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11)
    r1.font.bold = True
    fld = parse_xml(r'<w:fldSimple %s w:instr="SEQ Table \* ARABIC"/>' % nsdecls('w'))
    r_f = p_cap.add_run()
    r_f.font.name = "Times New Roman"
    r_f.font.size = Pt(11)
    r_f.font.bold = True
    r_f._r.append(fld)
    r2 = p_cap.add_run(f" : {table_title}")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(11)
    r2.font.bold = True
    
    table = doc.add_table(rows=11, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = table._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'  <w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        f'</w:tblBorders>'
    ))
    
    col_widths = [Inches(1.8), Inches(4.5)]
    for r in table.rows:
        r.cells[0].width = col_widths[0]
        r.cells[1].width = col_widths[1]
        
    def fill_row(row_idx, label, val_text):
        row = table.rows[row_idx]
        cell_lbl = row.cells[0]
        cell_val = row.cells[1]
        
        p0 = cell_lbl.paragraphs[0]
        p0.paragraph_format.space_before = Pt(2)
        p0.paragraph_format.space_after = Pt(2)
        r0 = p0.add_run(label)
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(10)
        r0.font.bold = True
        
        p1 = cell_val.paragraphs[0]
        p1.paragraph_format.space_before = Pt(2)
        p1.paragraph_format.space_after = Pt(2)
        r1 = p1.add_run(val_text)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(9.5)

    fill_row(0, "Name", uc_data["name"])
    fill_row(1, "Participating Actor", uc_data["actor"])
    fill_row(2, "Goals", uc_data["goals"])
    fill_row(3, "Triggers", uc_data["triggers"])
    fill_row(4, "Pre-conditions", uc_data["pre"])
    fill_row(5, "Post-conditions", uc_data["post"])
    
    row_bf_lbl = table.rows[6]
    p_bf_lbl = row_bf_lbl.cells[0].paragraphs[0]
    p_bf_lbl.paragraph_format.space_before = Pt(2)
    p_bf_lbl.paragraph_format.space_after = Pt(2)
    r_bf = p_bf_lbl.add_run("Basic Flow")
    r_bf.font.name = "Times New Roman"
    r_bf.font.size = Pt(10)
    r_bf.font.bold = True
    
    row_bf_content = table.rows[7]
    cell_actor = row_bf_content.cells[0]
    cell_system = row_bf_content.cells[1]
    
    p_act = cell_actor.paragraphs[0]
    p_act.paragraph_format.space_before = Pt(2)
    p_act.paragraph_format.space_after = Pt(2)
    r_act_title = p_act.add_run("Actor Actions:\n")
    r_act_title.font.name = "Times New Roman"
    r_act_title.font.size = Pt(10)
    r_act_title.font.bold = True
    r_act_body = p_act.add_run(uc_data["actor_steps"])
    r_act_body.font.name = "Times New Roman"
    r_act_body.font.size = Pt(9)
    
    p_sys = cell_system.paragraphs[0]
    p_sys.paragraph_format.space_before = Pt(2)
    p_sys.paragraph_format.space_after = Pt(2)
    r_sys_title = p_sys.add_run("System Responses:\n")
    r_sys_title.font.name = "Times New Roman"
    r_sys_title.font.size = Pt(10)
    r_sys_title.font.bold = True
    r_sys_body = p_sys.add_run(uc_data["system_steps"])
    r_sys_body.font.name = "Times New Roman"
    r_sys_body.font.size = Pt(9)
    
    fill_row(8, "Alternative Flow", uc_data.get("alt", "Not available / handled via validation toasts."))
    fill_row(9, "Exceptions", uc_data.get("exceptions", "Network timeout or validation mismatch."))
    fill_row(10, "Qualities", uc_data.get("qualities", "• Fast response (< 200ms)\n• Secure (Bearer token RBAC)\n• Responsive design"))
    
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

def create_full_document():
    doc = Document()
    
    # Configure default style to Times New Roman
    style_normal = doc.styles['Normal']
    font = style_normal.font
    font.name = 'Times New Roman'
    font.size = Pt(11)
    font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    style_normal.paragraph_format.line_spacing = 1.15
    style_normal.paragraph_format.space_after = Pt(4)
    
    # Configure Heading 1
    h1 = doc.styles['Heading 1']
    h1.font.name = 'Times New Roman'
    h1.font.size = Pt(18)
    h1.font.bold = True
    h1.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    h1.paragraph_format.space_before = Pt(12)
    h1.paragraph_format.space_after = Pt(6)
    
    # Configure Heading 2
    h2 = doc.styles['Heading 2']
    h2.font.name = 'Times New Roman'
    h2.font.size = Pt(14)
    h2.font.bold = True
    h2.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    h2.paragraph_format.space_before = Pt(10)
    h2.paragraph_format.space_after = Pt(4)

    # Configure Heading 3
    h3 = doc.styles['Heading 3']
    h3.font.name = 'Times New Roman'
    h3.font.size = Pt(12)
    h3.font.bold = True
    h3.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    h3.paragraph_format.space_before = Pt(6)
    h3.paragraph_format.space_after = Pt(2)

    # First section setup
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(1.0)
    sec.bottom_margin = Inches(1.0)
    sec.left_margin = Inches(1.0)
    sec.right_margin = Inches(1.0)
    
    def set_sec_borders(s):
        sectPr = s._sectPr
        pgBorders = parse_xml(
            f'<w:pgBorders {nsdecls("w")} w:offsetFrom="page">'
            f'  <w:top w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
            f'  <w:left w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
            f'  <w:bottom w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
            f'  <w:right w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
            f'</w:pgBorders>'
        )
        sectPr.append(pgBorders)

    def set_sec_footer(s):
        footer = s.footer
        footer.is_linked_to_previous = False
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run("Page ")
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        r_fld = p.add_run()
        r_fld.font.name = "Times New Roman"
        r_fld.font.size = Pt(10)
        r_fld._r.append(parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls('w')))

    set_sec_borders(sec)
    set_sec_footer(sec)

    def add_caption(p, prefix, text):
        r1 = p.add_run(f"{prefix} ")
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(11)
        r1.font.bold = True
        
        fld = parse_xml(r'<w:fldSimple %s w:instr="SEQ %s \* ARABIC"/>' % (nsdecls('w'), prefix))
        r_f = p.add_run()
        r_f.font.name = "Times New Roman"
        r_f.font.size = Pt(11)
        r_f.font.bold = True
        r_f._r.append(fld)
        
        r2 = p.add_run(f" : {text}")
        r2.font.name = "Times New Roman"
        r2.font.size = Pt(11)
        r2.font.bold = True

    def add_placeholder(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        pPr = p._p.get_or_add_pPr()
        pPr.append(parse_xml(r'<w:shd %s w:val="clear" w:color="auto" w:fill="F3F4F6"/>' % nsdecls('w')))
        r = p.add_run(f"[STUDENT TO WRITE: {text}]")
        r.font.name = "Times New Roman"
        r.font.size = Pt(10.5)
        r.font.italic = True
        r.font.color.rgb = RGBColor(0x37, 0x41, 0x51)
        return p

    def add_hint(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(5)
        r = p.add_run(f"Writing hint: {text}")
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.5)
        r.font.italic = True
        r.font.color.rgb = RGBColor(0x4B, 0x55, 0x63)
        return p

    def add_screenshot(fig_title, is_wireframe=False):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        c = tbl.cell(0, 0)
        c.width = Inches(6.2)
        tcPr = c._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'  <w:top w:val="single" w:sz="8" w:space="0" w:color="9CA3AF"/>'
            f'  <w:left w:val="single" w:sz="8" w:space="0" w:color="9CA3AF"/>'
            f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="9CA3AF"/>'
            f'  <w:right w:val="single" w:sz="8" w:space="0" w:color="9CA3AF"/>'
            f'</w:tcBorders>'
        ))
        tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F9FAFB"/>'))
        
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if is_wireframe:
            p.paragraph_format.space_before = Pt(16)
            p.paragraph_format.space_after = Pt(16)
        else:
            p.paragraph_format.space_before = Pt(36)
            p.paragraph_format.space_after = Pt(36)
        r = p.add_run(f"[INSERT SCREENSHOT: {fig_title}]\n(Dimensions: ~6.2\" × 2.8\" frame matching reference wireframe)")
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        r.font.italic = True
        r.font.bold = True
        r.font.color.rgb = RGBColor(0x4B, 0x55, 0x63)
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(3)
        p_cap.paragraph_format.space_after = Pt(4)
        add_caption(p_cap, "Figure", fig_title)

    def set_borders(tbl):
        tblPr = tbl._tbl.tblPr
        tblPr.append(parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
            f'  <w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
            f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
            f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
            f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
            f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
            f'</w:tblBorders>'
        ))

    # ==========================================
    # PAGE 1: COVER PAGE
    # ==========================================
    p_cov_hdr = doc.add_paragraph()
    p_cov_hdr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov_hdr.paragraph_format.space_before = Pt(36)
    p_cov_hdr.paragraph_format.space_after = Pt(12)
    r_cov_hdr = p_cov_hdr.add_run("Semester Project")
    r_cov_hdr.font.name = "Times New Roman"
    r_cov_hdr.font.size = Pt(22)
    r_cov_hdr.font.bold = True

    p_cov_title = doc.add_paragraph()
    p_cov_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cov_title.paragraph_format.space_before = Pt(0)
    p_cov_title.paragraph_format.space_after = Pt(28)
    r_cov_title = p_cov_title.add_run("(Cricket Team & Player Registry System)")
    r_cov_title.font.name = "Times New Roman"
    r_cov_title.font.size = Pt(18)
    r_cov_title.font.bold = True

    # Logo
    if os.path.exists("report_output/uet_logo.png"):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(10)
        p_logo.paragraph_format.space_after = Pt(36)
        p_logo.add_run().add_picture("report_output/uet_logo.png", width=Inches(2.5))

    p_sub_by = doc.add_paragraph()
    p_sub_by.paragraph_format.left_indent = Inches(1.2)
    p_sub_by.paragraph_format.space_before = Pt(16)
    p_sub_by.paragraph_format.space_after = Pt(6)
    r_sb = p_sub_by.add_run("Submitted by:")
    r_sb.font.name = "Times New Roman"
    r_sb.font.size = Pt(14)
    r_sb.font.bold = True

    # Team members table (borderless)
    tbl_team = doc.add_table(rows=2, cols=2)
    tbl_team.alignment = WD_TABLE_ALIGNMENT.CENTER
    members = [
        ("Saim Farooq", "2025-CS-659"),
        ("Rehan Asif", "2025-CS-658")
    ]
    for idx, (m_name, m_roll) in enumerate(members):
        row = tbl_team.rows[idx]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = Inches(2.5)
        c1.width = Inches(2.2)
        p0 = c0.paragraphs[0]
        p0.paragraph_format.left_indent = Inches(0.4)
        p0.paragraph_format.space_before = Pt(3)
        p0.paragraph_format.space_after = Pt(3)
        r0 = p0.add_run(m_name)
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(12)
        r0.font.bold = True

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_before = Pt(3)
        p1.paragraph_format.space_after = Pt(3)
        r1 = p1.add_run(m_roll)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(12)

    p_sub_to = doc.add_paragraph()
    p_sub_to.paragraph_format.left_indent = Inches(1.2)
    p_sub_to.paragraph_format.space_before = Pt(28)
    p_sub_to.paragraph_format.space_after = Pt(6)
    r_st = p_sub_to.add_run("Submitted to:")
    r_st.font.name = "Times New Roman"
    r_st.font.size = Pt(14)
    r_st.font.bold = True

    p_inst = doc.add_paragraph()
    p_inst.paragraph_format.left_indent = Inches(1.6)
    p_inst.paragraph_format.space_before = Pt(2)
    p_inst.paragraph_format.space_after = Pt(20)
    r_inst = p_inst.add_run("Mr. Zeeshan Ramzan")
    r_inst.font.name = "Times New Roman"
    r_inst.font.size = Pt(13)

    p_dept = doc.add_paragraph()
    p_dept.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dept.paragraph_format.space_before = Pt(20)
    p_dept.paragraph_format.space_after = Pt(2)
    r_d1 = p_dept.add_run("Department of Computer Science\nUniversity of Engineering and Technology\nNew Campus\nOctober 2026")
    r_d1.font.name = "Times New Roman"
    r_d1.font.size = Pt(12)
    r_d1.font.bold = True

    doc.add_page_break()

    # ==========================================
    # PAGE 2 & 3: CONTENT (TABLE OF CONTENTS)
    # ==========================================
    p_toc_title = doc.add_paragraph()
    p_toc_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_toc_title.paragraph_format.space_before = Pt(12)
    p_toc_title.paragraph_format.space_after = Pt(18)
    r_tt = p_toc_title.add_run("Content")
    r_tt.font.name = "Times New Roman"
    r_tt.font.size = Pt(22)
    r_tt.font.bold = True

    p_toc = doc.add_paragraph()
    p_toc.paragraph_format.space_after = Pt(12)
    r_toc = p_toc.add_run()
    r_toc.font.name = "Times New Roman"
    r_toc._r.append(parse_xml(r'<w:fldSimple %s w:instr="TOC \o &quot;1-3&quot; \h \z \u"/>' % nsdecls('w')))

    # Placeholder notice for Word TOC auto-update
    p_toc_notice = doc.add_paragraph()
    p_toc_notice.paragraph_format.space_before = Pt(8)
    p_toc_notice.paragraph_format.space_after = Pt(12)
    r_tn = p_toc_notice.add_run("(Note: Table of Contents is linked dynamically to all document headings via Word TOC field. Right-click and choose 'Update Field' or press F9 to refresh page numbers upon adding screenshots/text.)")
    r_tn.font.name = "Times New Roman"
    r_tn.font.size = Pt(9.5)
    r_tn.font.italic = True
    r_tn.font.color.rgb = RGBColor(0x6B, 0x72, 0x80)

    doc.add_page_break()

    # ==========================================
    # PAGE 4: LIST OF TABLES AND FIGURES
    # ==========================================
    p_lotf_title = doc.add_paragraph()
    p_lotf_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_lotf_title.paragraph_format.space_before = Pt(12)
    p_lotf_title.paragraph_format.space_after = Pt(16)
    r_lt = p_lotf_title.add_run("List of figures and tables")
    r_lt.font.name = "Times New Roman"
    r_lt.font.size = Pt(20)
    r_lt.font.bold = True

    p_tables_hdr = doc.add_paragraph()
    p_tables_hdr.paragraph_format.space_before = Pt(8)
    p_tables_hdr.paragraph_format.space_after = Pt(6)
    r_th = p_tables_hdr.add_run("Tables")
    r_th.font.name = "Times New Roman"
    r_th.font.size = Pt(14)
    r_th.font.bold = True

    p_tables_list = doc.add_paragraph()
    p_tables_list.paragraph_format.space_after = Pt(12)
    r_tl = p_tables_list.add_run()
    r_tl.font.name = "Times New Roman"
    r_tl._r.append(parse_xml(r'<w:fldSimple %s w:instr="TOC \c &quot;Table&quot;"/>' % nsdecls('w')))

    p_figs_hdr = doc.add_paragraph()
    p_figs_hdr.paragraph_format.space_before = Pt(14)
    p_figs_hdr.paragraph_format.space_after = Pt(6)
    r_fh = p_figs_hdr.add_run("Figures")
    r_fh.font.name = "Times New Roman"
    r_fh.font.size = Pt(14)
    r_fh.font.bold = True

    p_figs_list = doc.add_paragraph()
    p_figs_list.paragraph_format.space_after = Pt(12)
    r_fl = p_figs_list.add_run()
    r_fl.font.name = "Times New Roman"
    r_fl._r.append(parse_xml(r'<w:fldSimple %s w:instr="TOC \c &quot;Figure&quot;"/>' % nsdecls('w')))

    doc.add_page_break()

    # ==========================================
    # PAGE 5: MAIN REPORT SECTION: 1. ABSTRACT & 2. INTRODUCTION
    # ==========================================
    doc.add_heading("Main Report Section", level=1)
    
    doc.add_heading("1. Abstract", level=2)
    add_placeholder("Structured 250-word academic abstract divided into five mandatory parts. Follow the exact word budget and technical facts below:")
    add_placeholder("Part 1 - Background (35-45 words): Introduce centralized digital sports administration, national cricket federations, and the necessity of an authoritative registry.")
    add_placeholder("Part 2 - Problem Statement (45-55 words): Outline operational vulnerabilities in amateur/franchise cricket: roster opacity, illegal squad submissions, manual spreadsheet chaos, and lack of cryptographically sealed rosters.")
    add_placeholder("Part 3 - Available Solutions (40-50 words): Discuss limitations of generic platforms (ESPNcricinfo, CricHeroes) that lack role-based squad lockdown, single-franchise manager tenancy, and lightweight embedded execution.")
    add_placeholder("Part 4 - Our Solution (55-65 words): Present CricketStats Pro—a 3-tier Python/Flask + SQLite microservice featuring RBAC, single-use cryptographic invitation tokens, and immutable database trigger-enforced squad locks.")
    add_placeholder("Part 5 - Advantages & Impact (35-45 words): Summarize verified results: 100% squad composition compliance, zero external database daemon requirement, sub-millisecond query responses, and rigorous audit trails.")
    add_hint("Word budget is strictly 250 words total. Do not cite external papers in the abstract. Cite system architecture: Flask, SQLite WAL, schema v14, 15 tables.")

    doc.add_heading("2. Introduction", level=2)
    add_placeholder("Comprehensive introduction to the Cricket Team & Player Registry System. Detail the system designation ('CricketStats Pro'), administrative purpose, and core architectural components.")
    add_hint("Reference spec Part 1.1 and Part 2.1. Note the 3 user subsystems: Fan, Manager, Admin. State clearly that the application is zero-Jinja2 (vanilla JS client + REST API).")

    doc.add_page_break()

    # ==========================================
    # PAGE 6: 3. VISION, 4. PROBLEM STATEMENT, 5. OBJECTIVES
    # ==========================================
    doc.add_heading("3. Vision", level=2)
    add_placeholder("System vision statement outlining the long-term objective of establishing an authoritative, cryptographically accountable digital registry for international cricket federations.")
    add_hint("Use spec Part 1.2; emphasize digital modernization, data integrity, and tournament transparency.")

    doc.add_heading("4. Problem Statement", level=2)
    add_placeholder("Technical problem statement detailing how traditional sports administration suffers from fragmented recordkeeping, lack of automated squad validation, unauthorized roster modifications, and opaque manager onboarding.")
    add_hint("Use spec Part 1.2; highlight lack of atomic submission locking and vulnerability to duplicate player entries.")

    doc.add_heading("5. Objectives", level=2)
    add_placeholder("Document the 7 core technical objectives of the project using bold prefixes and precise verification criteria:\n1. Centralized Franchise & Player Ledger: ...\n2. Role-Based Access Control (RBAC): ...\n3. Cryptographic Manager Onboarding: ...\n4. Real-Time Squad Validation Engine: ...\n5. Immutable Submission Locking: ...\n6. Comprehensive Audit Logging: ...\n7. Lightweight Offline-First Portability: ...")
    add_hint("Reference spec Part 1.4; ensure each objective corresponds to a measurable system capability.")

    doc.add_page_break()

    # ==========================================
    # PAGE 7: 6. SCOPE
    # ==========================================
    doc.add_heading("6. Scope", level=2)
    add_placeholder("Define the functional boundaries of the system. Detail all in-scope capabilities (franchise management, player profiles, manager invitations, squad drafting, tournament enrollment) and explicitly state all out-of-scope capabilities to prevent scope creep.")
    add_hint("Reference spec Part 1.5; OUT OF SCOPE: live ball-by-ball scoring, match simulation, fantasy betting, ticket booking, career statistics analytics, email SMTP delivery (tokens are shared out-of-band), password reset, and squad unlocking.")

    doc.add_page_break()

    # ==========================================
    # PAGE 8: 7. TOOLS AND TECHNOLOGY & 8. SYSTEM DESIGN
    # ==========================================
    doc.add_heading("7. Tools and Technology", level=2)
    add_placeholder("Detail the technology stack across all tiers, specifying exact runtime versions, architectural roles, and engineering rationale for each choice.")
    add_hint("Reference spec Part 2.4; Python 3.14.2, Flask 3.1.2, Werkzeug 3.1.4, SQLite 3.50.4 (WAL mode), Vanilla JS (ES6+), Pillow 13.0.0, Playwright, pytest 9.1.1. Zero Jinja2 templating.")

    doc.add_heading("8. System Design", level=2)
    add_placeholder("System architecture description divided into two subsections: (I) Logical Request-Response Lifecycle & (II) Database Architecture detailing the 15 relational entities and foreign key cascade rules.")
    add_hint("Reference spec Part 2.1 and Part 9.1; list all 15 tables: Team, Players, Series, SeriesTeams, Squad, SquadSubmission, SeriesSquadPlayers, users, sessions, invitations, app_settings, audit_log, change_log, contact_messages, schema_version (v14).")

    doc.add_page_break()

    # ==========================================
    # PAGE 9: 9. RELATED WORK, 10. TEAM MEMBERS & TASKS, 11. TIMELINE
    # ==========================================
    doc.add_heading("9. Related Work", level=2)
    add_placeholder("Comparative analysis of existing solutions (ESPNcricinfo, ICC Official Portal, Cricbuzz/CricHeroes), contrasting their analytical focus with CricketStats Pro's authoritative squad governance and lightweight embedded execution.")
    add_hint("Emphasize that commercial platforms focus on media consumption rather than cryptographically secured squad drafting and administrative franchise custody.")

    doc.add_heading("10. Team Members & Individual Tasks", level=2)
    add_placeholder("Project task allocation matrix detailing the individual responsibilities of Saim Farooq (Backend architecture, SQLite triggers, API routes, security) and Rehan Asif (Frontend interfaces, vanilla JS, modal engines, testing). Include a structured table.")
    add_hint("Cite team members: Saim Farooq (2025-CS-659) and Rehan Asif (2025-CS-658).")

    doc.add_heading("11. Timeline", level=2)
    add_placeholder("Phased 8-week developmental timeline covering: Week 1-2 (Reconnaissance & DDL schema), Week 3-4 (Backend API & RBAC), Week 5-6 (UI & Modal Engines), Week 7 (Audit triggers & verification), Week 8 (Testing & SRS documentation).")
    add_hint("Structure as an 8-week milestone table with deliverables and completion dates.")

    doc.add_page_break()

    # ==========================================
    # PAGE 10: 12. DATA GATHERING APPROACH
    # ==========================================
    doc.add_heading("12. Data Gathering Approach", level=2)
    add_placeholder("Explain the data collection and ingestion methodology. Describe how official ICC national team data and 250 international player profiles were gathered, sanitized, and ingested into SQLite via automated seed scripts.")
    add_hint("Reference spec Part 3.4 and Part 9.2; 10 national franchises, 25 players per team (250 total), realistic batting/bowling styles, and verified image assets.")

    doc.add_page_break()

    # ==========================================
    # PAGE 11 & 12: REQUIREMENTS - 1.1 FUNCTIONAL REQUIREMENTS
    # ==========================================
    doc.add_heading("Requirements", level=1)
    
    doc.add_heading("1.1 Functional Requirements", level=2)
    add_placeholder("Introduction to functional requirements partitioned into Administrator, Team Manager, and Fan subsystems.")
    add_hint("Reference spec Part 21.3.1 to 21.3.3. All requirements possess unique identifiers (FR-01-xx, FR-02-xx, FR-03-xx).")

    # Table 1: Admin
    p_t1 = doc.add_paragraph()
    p_t1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_caption(p_t1, "Table", "Administrator Subsystem Functional Requirements")
    
    admin_frs = [
        ("FR-03-01", "The system shall permit Administrators to create, update, and delete national franchises, enforcing foreign key cascade locks.", "High", "admin.html, app.py:teams"),
        ("FR-03-02", "The system shall permit Administrators to create tournament series, specify host countries, and assign participating franchises.", "High", "admin.html, app.py:series"),
        ("FR-03-03", "The system shall permit Administrators to generate single-use 3-day cryptographic invitation links for vacant manager positions.", "High", "admin.html, app.py:admin_invite"),
        ("FR-03-04", "The system shall permit Administrators to revoke pending invitations or remove active team managers, vacating franchise slots.", "High", "admin.html, app.py:admin_revoke_invite"),
        ("FR-03-05", "The system shall permit Administrators to configure platform branding and update site title with real-time header propagation.", "Medium", "admin.html, app.py:admin_settings"),
        ("FR-03-06", "The system shall permit Administrators to upload team flags and player portraits with automatic Pillow sanitization.", "Medium", "media.py, app.py:uploads")
    ]
    
    tbl_fr_adm = doc.add_table(rows=len(admin_frs)+1, cols=4)
    tbl_fr_adm.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders(tbl_fr_adm)
    fr_headers = ["Req ID", "Requirement Statement", "Priority", "Source Traceability"]
    fr_widths = [Inches(1.1), Inches(3.2), Inches(0.9), Inches(1.3)]
    for i, h in enumerate(fr_headers):
        c = tbl_fr_adm.rows[0].cells[i]
        c.width = fr_widths[i]
        set_cell_shading(c, "F2F4F7")
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.font.bold = True
        r.font.size = Pt(10)
    for r_idx, (r_id, r_stmt, r_prio, r_src) in enumerate(admin_frs):
        row = tbl_fr_adm.rows[r_idx+1]
        for c_idx, val in enumerate([r_id, r_stmt, r_prio, r_src]):
            cell = row.cells[c_idx]
            cell.width = fr_widths[c_idx]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in (0, 2) else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.size = Pt(9.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # Table 2: Manager
    p_t2 = doc.add_paragraph()
    p_t2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_caption(p_t2, "Table", "Team Manager Subsystem Functional Requirements")
    
    mgr_frs = [
        ("FR-02-01", "The system shall permit a manager candidate to accept an invitation using a valid cryptographic token and complete onboarding.", "High", "register-manager.html, app.py:accept_invitation"),
        ("FR-02-02", "The system shall restrict a Team Manager from creating, editing, or deleting players outside their assigned franchise (team_id).", "High", "players.html, rbac.py:player_scope"),
        ("FR-02-03", "The system shall permit a Team Manager to save private draft tournament squads (0 to 25 players) without public exposure.", "High", "series.html, app.py:save_squad"),
        ("FR-02-04", "The system shall validate that a finalized tournament squad contains between 11 and 25 players and at least one designated Wicket-Keeper.", "High", "series.js:5203, RULE-001, RULE-002"),
        ("FR-02-05", "The system shall permanently lock a tournament squad upon finalization, disabling further edits or player removal.", "High", "app.py:save_squad, Trigger trg_squad_not_locked")
    ]
    tbl_fr_mgr = doc.add_table(rows=len(mgr_frs)+1, cols=4)
    tbl_fr_mgr.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders(tbl_fr_mgr)
    for i, h in enumerate(fr_headers):
        c = tbl_fr_mgr.rows[0].cells[i]
        c.width = fr_widths[i]
        set_cell_shading(c, "F2F4F7")
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.font.bold = True
        r.font.size = Pt(10)
    for r_idx, (r_id, r_stmt, r_prio, r_src) in enumerate(mgr_frs):
        row = tbl_fr_mgr.rows[r_idx+1]
        for c_idx, val in enumerate([r_id, r_stmt, r_prio, r_src]):
            cell = row.cells[c_idx]
            cell.width = fr_widths[c_idx]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in (0, 2) else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.size = Pt(9.5)

    doc.add_page_break()

    # Table 3: Fan
    p_t3 = doc.add_paragraph()
    p_t3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_caption(p_t3, "Table", "Fan Subsystem Functional Requirements")
    
    fan_frs = [
        ("FR-01-01", "The system shall permit unauthenticated visitors to register a Fan account using Full Name, Email, and Password (minimum 8 characters).", "High", "signup.html, app.py:register"),
        ("FR-01-02", "The system shall authenticate registered Fans via email and password, issuing a 32-byte Bearer session token valid for 7 days.", "High", "login.html, app.py:login"),
        ("FR-01-03", "The system shall permit Fans to search, filter, and view registered player profiles, including role, batting style, bowling style, and portrait.", "High", "players.html, app.py:get_players"),
        ("FR-01-04", "The system shall permit Fans to view all scheduled tournament series and participating teams.", "High", "series.html, app.py:get_series"),
        ("FR-01-05", "The system shall permit Fans to view finalized tournament squads, including role distribution mix and player cards.", "High", "series.html (#squadViewModal)"),
        ("FR-01-06", "The system shall permit Fans to update their profile name, upload/remove avatar photo, and change account password.", "Medium", "profile.html, app.py:profile")
    ]
    tbl_fr_fan = doc.add_table(rows=len(fan_frs)+1, cols=4)
    tbl_fr_fan.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders(tbl_fr_fan)
    for i, h in enumerate(fr_headers):
        c = tbl_fr_fan.rows[0].cells[i]
        c.width = fr_widths[i]
        set_cell_shading(c, "F2F4F7")
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.font.bold = True
        r.font.size = Pt(10)
    for r_idx, (r_id, r_stmt, r_prio, r_src) in enumerate(fan_frs):
        row = tbl_fr_fan.rows[r_idx+1]
        for c_idx, val in enumerate([r_id, r_stmt, r_prio, r_src]):
            cell = row.cells[c_idx]
            cell.width = fr_widths[c_idx]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in (0, 2) else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.size = Pt(9.5)

    doc.add_heading("1.2 Non-Functional Requirements", level=2)
    doc.add_heading("1.2.1 Performance Requirements (NFR-01)", level=3)
    add_placeholder("Specify API response times, sub-second initial page rendering, and client-side instant search filtering benchmarks.")
    add_hint("Use spec Part 21.3.4; API read < 200ms at 95th percentile, DOM paint < 1.0s, search filter < 50ms.")

    doc.add_heading("1.2.2 Reliability & Fault Tolerance (NFR-02)", level=3)
    add_placeholder("Document ACID compliance, SQLite WAL journaling mode, foreign key integrity, and recovery from unexpected server termination.")
    add_hint("Use spec Part 2.4; PRAGMA journal_mode = WAL, PRAGMA foreign_keys = ON, PRAGMA busy_timeout = 5000.")

    doc.add_heading("1.2.3 Security Requirements (NFR-03)", level=3)
    add_placeholder("Detail password hashing (PBKDF2-HMAC-SHA256 with 1,000,000 iterations), SHA-256 session digests, strict RBAC, Pillow EXIF stripping, protection against unauthorized squad tampering, and autonomous system auditing (background event recording in audit_log on all mutations).")
    add_hint("Use spec Part 15 and Part 21.3.4; token_urlsafe(32), sha256(token), 3-day invitation expiry, rbac.py:record_audit.")

    doc.add_page_break()

    # NFR continued (Page 13)
    doc.add_heading("1.2.4 Usability & Human Interface Constraints (NFR-04)", level=3)
    add_placeholder("Describe zero-scroll modal architectures on standard 1366×768 displays, high-contrast WCAG AAA theme (>13.5:1), and distinct role color badges.")
    add_hint("Use spec Part 17 and Part 21.3.4; dark theme, neon green accent, accessible contrast.")

    doc.add_heading("1.2.5 Maintainability & Modularity (NFR-05)", level=3)
    add_placeholder("Detail modular separation of concerns between app.py, rbac.py, media.py, and migrations.py, alongside automated database schema migrations.")
    add_hint("Use spec Part 21.3.4; schema_version table tracking version 14.")

    doc.add_heading("1.2.6 Portability & Operating Environment (NFR-06)", level=3)
    add_placeholder("Document cross-platform support across Windows 10/11, Linux (Ubuntu 20.04+), and macOS with zero external DBMS installation dependencies.")
    add_hint("Use spec Part 21.3.4; pure Python 3.10+ execution and embedded SQLite 3 engine.")

    doc.add_heading("1.2.7 Scalability & Volumetric Boundaries (NFR-07)", level=3)
    add_placeholder("Specify system capacity boundaries: supporting >= 1,000 players, 50 franchises, 100 tournament series with a compact SQLite file footprint (< 15MB).")
    add_hint("Use spec Part 21.3.4; verified live stats: 250 players, 10 ICC teams, 129 series.")

    doc.add_page_break()

    # ==========================================
    # PAGE 14: 1.3 BUSINESS REQUIREMENTS
    # ==========================================
    doc.add_heading("1.3 Business Requirements", level=2)
    add_placeholder("Document the 6 enterprise-level business requirements governing tournament administration and registry integrity:")
    add_placeholder("BR-01 (Centralized Governance): The system must establish a single authoritative repository for international franchises and players.")
    add_placeholder("BR-02 (Multi-Tenancy Isolation): Franchise managers must operate within strictly isolated team boundaries with zero cross-team data contamination.")
    add_placeholder("BR-03 (Public Transparency): Finalized tournament squads must be exposed to fans and officials in real time upon locking.")
    add_placeholder("BR-04 (Accountability): All administrative actions, invitations, and squad lockouts must be permanently recorded in an immutable audit ledger.")
    add_placeholder("BR-05 (Operational Independence): The system must operate autonomously without requiring external cloud databases or ongoing licensing fees.")
    add_placeholder("BR-06 (Integrity Assurance): Illegal or incomplete squads (less than 11 players or missing wicket-keepers) must be strictly prevented from tournament entry.")
    add_hint("Reference spec Part 1.4 and Part 21.3.5.")

    doc.add_page_break()

    # ==========================================
    # PAGE 15: 1.4 BUSINESS RULES & 1.5 USER REQUIREMENTS
    # ==========================================
    doc.add_heading("1.4 Business Rules", level=2)
    add_placeholder("Detail the 6 strict governance and squad validation business rules:\n• RULE-001 (Squad Boundaries): Final tournament squads must contain between 11 and 25 players inclusive.\n• RULE-002 (Mandatory Wicket-Keeper): Final tournament squads must include at least one designated Wicket-Keeper.\n• RULE-003 (Immutable Terminal Lock): Finalized squads cannot be edited or modified (enforced by trigger trg_squad_not_locked).\n• RULE-004 (Franchise Tenancy): Managers may only manage players belonging to their assigned team_id.\n• RULE-005 (Manager Exclusivity): A franchise may have at most one active manager and one pending invitation concurrently.\n• RULE-006 (Invitation Expiration): Cryptographic invitation tokens expire exactly 72 hours (3 days) after creation.")
    add_hint("Reference spec Part 12 and Part 21.3.5; note that drafts permit 0 to 25 players.")

    doc.add_heading("1.5 User Requirements", level=2)
    add_placeholder("Document behavioral requirements for each user class: Anonymous Guest (public directory browsing), Authenticated Fan (squad inspection, profile settings), Team Manager (squad drafting and finalization), System Administrator (governance, invitations, audit review).")
    add_hint("Reference spec Part 4.1; ACC-001 to ACC-004.")

    doc.add_page_break()

    # ==========================================
    # PAGE 16: 1.6 EXTERNAL INTERFACE, 1.7 PHYSICAL, 1.8 CONSTRAINTS
    # ==========================================
    doc.add_heading("1.6 External Interface Requirements", level=2)
    add_placeholder("Detail User Interfaces (responsive HTML5/vanilla JS GUI), Database Interface (Python sqlite3 library), and Network/API Interfaces (REST JSON endpoints with Bearer auth, FlagCDN/Google Fonts fallbacks).")
    add_hint("Reference spec Part 2.5 and Part 21.2.")

    doc.add_heading("1.7 Physical Requirements", level=2)
    add_placeholder("Specify minimum hardware specifications (dual-core CPU, 2 GB RAM, 500 MB storage), supported client operating systems (Windows, Linux, macOS), and browser compatibility (Chrome, Firefox, Edge).")
    add_hint("Reference spec Part 2.4 and Part 2.6.")

    doc.add_heading("1.8 Development Constraints", level=2)
    add_placeholder("Document implementation constraints: single-node WSGI server, synchronous SQLite file-level write locks, pure vanilla JavaScript (zero frontend bundlers/frameworks), and local token storage.")
    add_hint("Reference spec Part 2.5; zero Jinja2, zero external daemon.")

    doc.add_page_break()

    # ==========================================
    # WIREFRAMES (PAGES 17 TO 29)
    # ==========================================
    doc.add_heading("Design Specifications", level=1)
    doc.add_heading("2.1 Wireframes", level=2)

    wireframe_data = [
        # 1: Landing
        ("WIRE-001: Landing Portal (landing.html)", "Landing Page Wireframe Elements", [
            ("T1", "Navigation Header & Brand Logo", "Views brand logo, section anchors (Home, About, Inside, Steps); clicks Register/Login or Dashboard pill", "Views brand logo, section anchors; clicks Dashboard pill + Manager profile", "Views brand logo, section anchors; clicks Dashboard pill + Admin Console"),
            ("T2", "Hero Eyebrow & Value Proposition", "Reads 'CRICKET REGISTRY' pill, main title 'The Ultimate Cricket Team & Player Registry', and descriptive subtitle", "Reads headline and value proposition; verifies league positioning", "Reads headline; verifies league title and dynamic platform branding"),
            ("T3", "Hero Action Buttons (CTAs)", "Clicks 'Register Now' (lime button) or 'Login' (outline); if authenticated: 'Open Dashboard' or 'Browse Players'", "Clicks 'Open Dashboard' or 'Manage Squads' (routes to series.html)", "Clicks 'Open Dashboard' or 'Admin Console' (routes to admin.html)"),
            ("T4", "Hero Silhouette Visual Showcase", "Views neon green illuminated silhouettes of 3 cricketers (Batsman, Bowler, Wicketkeeper) with glow effect", "Views hero cricket silhouettes showcase graphic", "Views hero cricket silhouettes showcase graphic"),
            ("T5", "About Platform Section (#about)", "Reads introductory narrative detailing the central database for teams, players, and match rosters", "Inspects platform overview and franchise governance context", "Verifies platform introduction and public registry narrative"),
            ("T6", "What's Inside Feature Grid (#inside)", "Browses 3 feature cards: Teams Directory, Player Profiles (role filters), and Interactive Dashboard (live stats)", "Inspects directory features and interactive dashboard capabilities", "Verifies platform feature modules and registry statistics"),
            ("T7", "How It Works 3-Step Flow (#how)", "Follows 3 numbered steps: 01 Create an Account, 02 Explore the Registry, 03 Discover Details", "Reviews guided onboarding flow for team fans and candidate managers", "Inspects public onboarding and registry discovery pipeline"),
            ("T8", "CTA Conversion Banner (#register)", "High-contrast lime (#b6ff2e) banner: clicks 'Register Now' / 'Open Dashboard' or 'Login' / 'View Teams'", "Views conversion card; uses quick action to access dashboard", "Verifies banner typography, contrast ratio, and registration CTAs"),
            ("T9", "Footer & Contact Inquiry Modal", "Reads copyright © 2026; clicks 'Contact' to launch #contactModal and send inquiry message", "Reads copyright; clicks 'Contact' to send message to system administration", "Reads copyright; receives and processes inquiries sent through contact modal")
        ]),
        # 2: Login
        ("WIRE-002: User Login Screen (login.html)", "Login Page Wireframe Elements", [
            ("1", "Email Input", "Enter registered fan email", "Enter registered manager email", "Enter administrator email"),
            ("2", "Password Input", "Enter account password", "Enter account password", "Enter account password"),
            ("3", "Sign In Button", "Dispatched to index.html (Dashboard)", "Dispatched to series.html (Series)", "Dispatched to admin.html (Console)"),
            ("4", "Error Alert Box", "Displays credential error toasts", "Displays credential error toasts", "Displays credential error toasts"),
            ("5", "Sign Up Link", "Navigates to fan registration (signup.html)", "N/A (Managed via invite)", "N/A (Seeded account)")
        ]),
        # 3: Signup
        ("WIRE-003: Fan Registration Screen (signup.html)", "Fan Registration Wireframe Elements", [
            ("1", "Full Name Input", "Enter user display name", "N/A (Uses invite portal)", "N/A"),
            ("2", "Email Input", "Enter unique personal email", "N/A", "N/A"),
            ("3", "Password Input", "Enter password (>= 8 chars enforced)", "N/A", "N/A"),
            ("4", "Confirm Password", "Re-enter matching password", "N/A", "N/A"),
            ("5", "Create Account Button", "Dispatches POST /api/register -> index.html", "N/A", "N/A")
        ]),
        # 4: Manager Register
        ("WIRE-004: Manager Token Onboarding (register-manager.html)", "Manager Registration Wireframe Elements", [
            ("1", "Assigned Team Banner", "N/A", "Displays verified franchise badge", "N/A"),
            ("2", "Email Display (Read-Only)", "N/A", "Displays invited candidate email", "N/A"),
            ("3", "Full Name Input", "N/A", "Enter official manager full name", "N/A"),
            ("4", "Password Inputs", "N/A", "Enter and confirm manager password", "N/A"),
            ("5", "Complete Registration", "N/A", "Accepts invite -> routes to series.html", "N/A")
        ]),
        # 5: Dashboard
        ("WIRE-005: Fan Portal Dashboard (index.html)", "Fan Dashboard Wireframe Elements", [
            ("1", "Welcome Hero Banner", "Displays personalized greeting & Fan pill", "Displays Manager greeting & pill", "Displays Admin greeting & pill"),
            ("2", "Quick Stat Capsules", "Inspect registered players & teams count", "Inspect franchise players count", "Inspect global system metrics"),
            ("3", "Active Series Teaser", "Browse active tournaments & view details", "Browse series & quick-access squads", "Access series management"),
            ("4", "Featured Players Strip", "Explore top international cricket stars", "Inspect players across franchises", "Inspect players catalog"),
            ("5", "Quick Navigation CTAs", "Links to Teams, Players, Tournaments", "Links to Teams, Players, Tournaments", "Links to Admin Console")
        ]),
        # 6: Teams
        ("WIRE-006: National Franchises Directory (teams.html)", "Teams Directory Wireframe Elements", [
            ("1", "Franchise Cards Grid", "Browse 10 international team cards", "Browse cards; highlights own team", "Browse cards with Edit/Delete CTAs"),
            ("2", "Team Crest / Flag", "View national flag emblem", "View national flag emblem", "Upload new custom flag graphic"),
            ("3", "Short Code Badge", "View 3-letter ICC code (PAK, IND)", "View team short code", "Edit team short code"),
            ("4", "Roster Count Pill", "View registered player count (25)", "View own team player count (25)", "View player count across teams"),
            ("5", "View Roster Action", "Opens dedicated team roster explorer", "Opens team roster explorer", "Opens team roster explorer")
        ]),
        # 7: Roster
        ("WIRE-007: Team Roster Explorer (roster.html)", "Team Roster Wireframe Elements", [
            ("1", "Franchise Header", "View team flag, title, manager name", "View own franchise leadership", "View franchise manager metadata"),
            ("2", "Role Filter Pills", "Filter by Batsmen, Bowlers, AR, WK", "Filter by playing roles", "Filter by playing roles"),
            ("3", "Player Roster Grid", "Inspect 25 player portrait cards", "Inspect player cards with Edit CTA", "Inspect cards with Edit/Delete CTAs"),
            ("4", "Role Badge Pill", "View role color capsule (BAT, BOWL)", "View role color capsule", "View role color capsule"),
            ("5", "Batting/Bowling Styles", "Read player batting & bowling styles", "Read player playing styles", "Update player playing styles")
        ]),
        # 8: Players
        ("WIRE-008: Global Player Registry (players.html)", "Players Registry Wireframe Elements", [
            ("1", "Player Search Bar", "Instant substring search by player name", "Search players in real time", "Search players in real time"),
            ("2", "Team Dropdown Filter", "Filter players by national franchise", "Filter players by franchise", "Filter players by franchise"),
            ("3", "Role Dropdown Filter", "Filter players by cricket playing role", "Filter players by playing role", "Filter players by playing role"),
            ("4", "+ Add Player Button", "Hidden (Read-only privilege)", "Visible (Scoped to own franchise)", "Visible (Unrestricted franchise selection)"),
            ("5", "Player Card CTAs", "View player details modal", "Edit own franchise player metadata", "Edit or Delete any player record")
        ]),
        # 9: Series
        ("WIRE-009: Tournament Series Hub (series.html)", "Tournament Series Wireframe Elements", [
            ("1", "+ Create Series CTA", "Hidden (Read-only privilege)", "Hidden", "Opens #seriesModal to setup tournament"),
            ("2", "Tournament Series Card", "Inspect tournament title & host nation", "Inspect tournament title & host", "Inspect tournament metadata"),
            ("3", "Enrolled Teams Strip", "View participating national flags", "View participating national flags", "Configure enrolled franchises"),
            ("4", "Squad Status Badge", "Displays 'Pending' or 'Final Locked'", "Displays 'Draft' or 'Final Locked'", "Displays submission lock status"),
            ("5", "Squad Action CTA", "Opens read-only #squadViewModal", "Opens interactive #squadSelectModal", "Opens read-only inspection modal")
        ]),
        # 10: Squad Select Modal
        ("WIRE-010: Squad Selector Modal (#squadSelectModal)", "Squad Selector Modal Wireframe Elements", [
            ("1", "25-Player Roster Panel", "N/A (Manager exclusive tool)", "Toggle check on 25 franchise players", "N/A"),
            ("2", "Live Selection Counter", "N/A", "Real-time count (e.g. '15 / 25 Selected')", "N/A"),
            ("3", "Role Distribution Mix", "N/A", "Live capsules for BAT, BOWL, AR, WK", "N/A"),
            ("4", "Wicket-Keeper Warning", "N/A", "Red warning border if WK count == 0", "N/A"),
            ("5", "Save Draft / Finalize CTAs", "N/A", "Save draft (0-25) or Finalize & Lock (11-25)", "N/A")
        ]),
        # 11: Squad View Modal
        ("WIRE-011: Official Squad Inspection Modal (#squadViewModal)", "Squad View Modal Wireframe Elements", [
            ("1", "Modal Header & Badge", "View tournament title & 'Final Locked' pill", "View finalized lock confirmation", "View finalized lock confirmation"),
            ("2", "Mix Breakdown Bar", "Inspect role counts (BAT, BOWL, AR, WK)", "Inspect official role breakdown", "Inspect official role breakdown"),
            ("3", "Finalized Players Grid", "Inspect portraits & cards of locked squad", "Inspect locked squad members", "Inspect locked squad members"),
            ("4", "Player Card Badges", "View player role capsule & styles", "View player role capsule & styles", "View player role capsule & styles"),
            ("5", "Close Dialog Button", "Dismiss modal dialog", "Dismiss modal dialog", "Dismiss modal dialog")
        ]),
        # 12: Admin Console
        ("WIRE-012: Administrative Control Center (admin.html)", "Admin Console Wireframe Elements", [
            ("1", "Navigation Tab Strip", "N/A (Access denied: 403 Forbidden)", "N/A (Access denied: 403)", "Toggle between 'Manager Accounts & Invitations' and 'Platform Branding' tabs"),
            ("2", "Manager Invitations Panel", "N/A", "N/A", "Select vacant franchise, input candidate email, generate single-use 3-day cryptographic token link"),
            ("3", "Active Managers Directory", "N/A", "N/A", "View manager name, email, assigned team; Revoke access or Delete manager to vacate slot"),
            ("4", "Platform Branding Form", "N/A", "N/A", "Update platform site title (app_settings.siteName) reflected across all page headers"),
            ("5", "Platform Logo Upload", "N/A", "N/A", "Upload custom logo graphic with Pillow sanitization and real-time branding preview")
        ]),
        # 13: Profile
        ("WIRE-013: User Profile & Account Settings (profile.html)", "Profile Settings Wireframe Elements", [
            ("1", "Avatar Preview & Upload", "Upload photo (Pillow sanitization -> WebP)", "Upload photo (Pillow validated)", "Upload photo (Pillow validated)"),
            ("2", "Full Name Field", "Update registered account name", "Update manager account name", "Update administrator name"),
            ("3", "Email Field (Read-Only)", "View immutable account email", "View immutable manager email", "View immutable admin email"),
            ("4", "Franchise Badge", "N/A (Unassigned fan)", "Displays assigned franchise badge", "Displays System Administrator pill"),
            ("5", "Password Change Card", "Verify current & set new password", "Verify current & set new password", "Verify current & set new password")
        ]),
        # 14: Mobile Drawer
        ("WIRE-014: Mobile Responsive Navigation Drawer", "Mobile Drawer Wireframe Elements", [
            ("1", "Drawer Header & Logo", "View CricketStats Pro logo & close CTA", "View logo & close CTA", "View logo & close CTA"),
            ("2", "User Identity Strip", "View avatar, name, and Fan role pill", "View avatar, name, Manager pill", "View avatar, name, Admin pill"),
            ("3", "Navigation Links", "Links to Dashboard, Teams, Players, Series", "Links to Dashboard, Teams, Players, Series", "Links + Admin Control Center link"),
            ("4", "Sign Out Action", "Invalidate session & return to landing", "Invalidate session & return to landing", "Invalidate session & return to landing"),
            ("5", "Backdrop Scrim", "Click outside drawer to dismiss", "Click outside drawer to dismiss", "Click outside drawer to dismiss")
        ])
    ]

    for fig_id, tbl_id, el_data in wireframe_data:
        add_screenshot(fig_id, is_wireframe=True)
        build_wireframe_element_table(doc, tbl_id, el_data)
        doc.add_page_break()

    # ==========================================
    # USE CASES (PAGES 30 TO 37)
    # ==========================================
    doc.add_heading("2.2 Use cases", level=2)
    add_placeholder("Introduction to the 9 formal use cases formatted in the standardized two-column Actor/System schema.")
    add_hint("Reference spec Part 21.4.2; UC-01 to UC-09.")

    use_case_specs = [
        # UC-01
        {
            "name": "Fan User Registration & Authentication (UC-01)",
            "actor": "Unauthenticated Guest (Fan Candidate)",
            "goals": "To create a verified Fan account and obtain an authenticated session.",
            "triggers": "When visitor clicks 'Register' on landing portal or 'Sign Up' on login card.",
            "pre": "Visitor has an active internet connection and a valid unique email address.",
            "post": "User record created in users with role='fan'; 32-byte session token issued.",
            "actor_steps": "1. Navigates to signup.html.\n2. Enters Full Name, Email, and Password (>= 8 characters).\n3. Clicks 'Create Fan Account'.\n4. Client validates password length and match.",
            "system_steps": "1. Displays signup form card.\n2. Shows real-time client validation feedback.\n3. Dispatches POST /api/register payload.\n4. Backend verifies unique email, hashes password (PBKDF2 1M iterations), generates 32-byte token, records SHA-256 session hash, and returns HTTP 201.\n5. Client saves token in localStorage and redirects to index.html.",
            "alt": "If email exists: returns HTTP 400 error toast 'An account with this email already exists'. If password < 8 chars: client highlights input with red validation warning.",
            "exceptions": "Database busy lock (HTTP 503) -> Toast: 'Server busy, please retry in 5 seconds'.",
            "qualities": "• Response time < 200ms\n• Secure PBKDF2-HMAC-SHA256\n• High usability"
        },
        # UC-02
        {
            "name": "Public Player Registry Exploration (UC-02)",
            "actor": "Authenticated Fan or Guest",
            "goals": "To search, filter, and inspect registered international player profiles.",
            "triggers": "When user clicks 'Players' in the navigation bar.",
            "pre": "User is browsing the application directory.",
            "post": "Desired player profiles located and detailed statistics modal viewed.",
            "actor_steps": "1. Navigates to players.html.\n2. Types search string into search bar (e.g. 'Babar').\n3. Selects role filter (e.g. 'Batsman').\n4. Clicks player portrait card.",
            "system_steps": "1. Dispatches GET /api/players request.\n2. Backend queries Players joined with Team; returns 250 player records.\n3. Client renders responsive grid with role badges.\n4. Filters visible cards in real time (< 50ms) without page reloads.\n5. Opens modal dialog with high-resolution portrait and complete metadata.",
            "alt": "If search yields 0 matches: renders empty state illustration 'No players match your query'.",
            "exceptions": "Network failure -> displays offline toast banner.",
            "qualities": "• Sub-50ms instant client search\n• Responsive grid architecture\n• High contrast accessible badges"
        },
        # UC-03
        {
            "name": "Team Manager Cryptographic Invitation & Onboarding (UC-03)",
            "actor": "System Administrator, Manager Candidate",
            "goals": "To securely onboard a franchise manager without public credential distribution.",
            "triggers": "Admin generates invite link; Candidate opens invitation URL.",
            "pre": "Target franchise exists in Team table and currently lacks an active manager.",
            "post": "Candidate account activated in users with role='manager' and bound to team_id.",
            "actor_steps": "1. Admin selects vacant team and inputs candidate email in admin.html.\n2. Admin clicks 'Generate Invite Link'.\n3. Candidate opens received URL (register-manager.html?token=...).\n4. Candidate enters Full Name and Password; clicks 'Complete Registration'.",
            "system_steps": "1. Dispatches POST /api/admin/invite.\n2. Backend creates 32-byte token, records SHA-256 hash in invitations (3-day expiry), returns invite URL.\n3. Client verifies token via GET /api/invitations/verify.\n4. Backend validates hash and expiry; returns verified franchise name.\n5. Submits POST /api/invitations/accept; backend binds manager to team_id, invalidates token, and routes to series.html.",
            "alt": "If token expired (> 72 hours) or revoked: displays HTTP 410 Gone error 'This invitation has expired or been revoked'.",
            "exceptions": "Candidate email mismatch -> returns HTTP 400 validation error.",
            "qualities": "• Cryptographically secure token\n• Atomic single-use invalidation\n• Zero email exposure"
        },
        # UC-04
        {
            "name": "Tournament Squad Drafting (Save as Draft) (UC-04)",
            "actor": "Team Manager",
            "goals": "To curate and save a provisional tournament squad privately.",
            "triggers": "Manager clicks 'Pick Squad' on series card in series.html.",
            "pre": "Manager is authenticated; franchise is enrolled in series; squad is not finalized.",
            "post": "Provisional squad saved in database with status='draft'; hidden from fans.",
            "actor_steps": "1. Clicks 'Pick Squad' on Asia Cup 2026 series card.\n2. Toggles selection on 8 player cards in left roster panel.\n3. Evaluates real-time role mix feedback on right panel.\n4. Clicks 'Save Draft' button.",
            "system_steps": "1. Fetches franchise roster and existing draft squad.\n2. Opens zero-scroll #squadSelectModal.\n3. Dynamically updates selected counter to '8 / 25 Selected'.\n4. Dispatches POST /api/series/<sid>/squad with submit_type='draft'.\n5. Backend validates manager team tenancy, upserts SquadSubmission (status='draft'), syncs SeriesSquadPlayers, and returns HTTP 200.",
            "alt": "Manager unpicks previously saved draft players; UI decrement counters accordingly.",
            "exceptions": "Series already locked -> returns HTTP 403 Forbidden.",
            "qualities": "• Zero-scroll dual panel\n• Private draft persistence\n• Sub-second response"
        },
        # UC-05
        {
            "name": "Tournament Squad Finalization & Permanent Locking (UC-05)",
            "actor": "Team Manager",
            "goals": "To validate squad compliance and permanently seal official tournament lineup.",
            "triggers": "Manager clicks 'Finalize & Lock Squad' in #squadSelectModal.",
            "pre": "Manager has selected 11 to 25 players including at least one designated Wicket-Keeper.",
            "post": "SquadSubmission status updated to 'final'; locked permanently by database trigger.",
            "actor_steps": "1. Selects 15 players (including 2 Wicket-Keepers) in selector modal.\n2. Clicks enabled 'Finalize & Lock Squad' button.\n3. Confirms permanent lock warning prompt in confirmation dialog.",
            "system_steps": "1. Validates 11 <= count <= 25 and cntWk >= 1 in client JS.\n2. Displays irrevocable lock warning modal.\n3. Dispatches POST /api/series/<sid>/squad with submit_type='final'.\n4. Backend begins transaction, updates status to 'final', syncs player IDs, and verifies franchise membership.\n5. Trigger trg_squad_not_locked commits lock.\n6. Client switches 'Pick Squad' button to blue 'View Squad' button.",
            "alt": "If count < 11 or Wicket-Keeper count == 0: 'Finalize & Lock Squad' button remains disabled with red alert banner.",
            "exceptions": "Concurrent finalization conflict -> database transaction rollback.",
            "qualities": "• Database trigger enforced lock\n• Irrevocable finality\n• MCC Law 27 compliance"
        },
        # UC-06
        {
            "name": "National Franchise Lifecycle Management (UC-06)",
            "actor": "System Administrator",
            "goals": "To create, update, or safely delete national cricket franchises.",
            "triggers": "Admin navigates to Teams tab in admin.html.",
            "pre": "Admin is authenticated with active admin Bearer token.",
            "post": "Franchise created or updated; deletions protected against cascading orphan rows.",
            "actor_steps": "1. Opens Teams tab in admin console.\n2. Clicks '+ Add Team'; enters Name 'Ireland', Code 'IRE'.\n3. Uploads flag PNG image.\n4. Clicks 'Save Team'.",
            "system_steps": "1. Queries existing franchises and renders data table.\n2. Opens #teamModal form dialog.\n3. Dispatches image upload to POST /api/uploads/flag (Pillow sanitization).\n4. Dispatches POST /api/teams JSON payload.\n5. Backend inserts row into Team table; logs CREATE_TEAM audit event; returns HTTP 201.",
            "alt": "If Admin attempts to delete a team with active players or series enrollments: backend returns HTTP 409 Conflict with blocker summary.",
            "exceptions": "Duplicate team code (e.g. 'PAK') -> returns HTTP 400 'Team code already exists'.",
            "qualities": "• Foreign key cascade protection\n• Comprehensive audit trail\n• Real-time table refresh"
        },
        # UC-07
        {
            "name": "Player Profile Registration & Portrait Upload (UC-07)",
            "actor": "Team Manager or Administrator",
            "goals": "To register new players with sanitized portraits into official franchise rosters.",
            "triggers": "User clicks '+ Add Player' on players.html.",
            "pre": "Authenticated; Manager restricted to own assigned franchise.",
            "post": "Player record created in Players table; image saved as optimized .webp file.",
            "actor_steps": "1. Clicks '+ Add Player' button.\n2. Enters Name, Role ('AllRounder'), Batting Style, Bowling Style.\n3. Selects portrait photo player.jpg from local computer.\n4. Clicks 'Save Player'.",
            "system_steps": "1. Opens #playerModal form dialog.\n2. Validates mandatory text fields.\n3. Dispatches multipart image upload to POST /api/uploads/player.\n4. Backend verifies format via Pillow, strips EXIF tags, converts to UUID .webp file, and returns image URL.\n5. Dispatches POST /api/players payload; inserts row into Players; returns HTTP 201.",
            "alt": "If uploaded file is invalid or > 2 MB: returns HTTP 400 'Invalid image format or size exceeds 2 MB'.",
            "exceptions": "Manager attempts to assign player to rival team -> returns HTTP 403 Forbidden.",
            "qualities": "• Automatic EXIF sanitization\n• Modern WebP compression\n• Franchise tenancy enforcement"
        },
        # UC-08
        {
            "name": "Tournament Series Setup & Multi-Team Enrollment (UC-08)",
            "actor": "System Administrator",
            "goals": "To create an official tournament container and enroll participating franchises.",
            "triggers": "Admin clicks '+ Create Series' on series.html.",
            "pre": "Admin is logged in; at least two franchises exist in the database.",
            "post": "Series record created; SeriesTeams junction rows inserted.",
            "actor_steps": "1. Clicks '+ Create Series' button.\n2. Inputs Series Name ('Asia Cup 2026') and Host Country ('Sri Lanka').\n3. Selects participating franchises via checkboxes (PAK, IND, SL, BAN, AFG).\n4. Clicks 'Create Tournament'.",
            "system_steps": "1. Opens #seriesModal dialog.\n2. Validates string lengths and ensures >= 2 teams selected.\n3. Dispatches POST /api/series payload with team_ids array.\n4. Backend begins transaction, inserts Series row, inserts SeriesTeams rows, commits transaction, and returns HTTP 201.\n5. Appends new tournament card to series grid.",
            "alt": "If less than 2 teams selected: client highlights checkbox group with alert 'Select at least 2 teams'.",
            "exceptions": "Database transaction failure -> automatic rollback.",
            "qualities": "• Transactional atomic execution\n• Junction table enrollment\n• Multi-franchise support"
        },
        # UC-09
        {
            "name": "Manager Revocation & Franchise Vacation (UC-09)",
            "actor": "System Administrator",
            "goals": "To remove a rogue manager or revoke a pending invite, restoring franchise vacancy.",
            "triggers": "Admin clicks 'Remove Manager' or 'Revoke Invite' in admin.html.",
            "pre": "Target franchise has an active manager account or pending invitation.",
            "post": "Manager deleted or invite revoked; franchise slot restored to vacant status.",
            "actor_steps": "1. Opens Managers & Invitations tab in admin console.\n2. Locates target franchise row and clicks 'Remove Manager'.\n3. Confirms revocation in confirmation dialog prompt.",
            "system_steps": "1. Renders active managers and pending invitations tables.\n2. Displays confirmation prompt warning of immediate session termination.\n3. Dispatches DELETE /api/admin/managers/<id>.\n4. Backend terminates active sessions in sessions table, deletes user record, vacates team_id, logs DELETE_MANAGER audit entry, and returns HTTP 200.\n5. Updates UI table showing franchise status as 'Vacant'.",
            "alt": "Admin revokes pending invitation -> dispatches POST /api/admin/revoke-invite; status updated to 'revoked'.",
            "exceptions": "Attempting to remove non-existent manager -> returns HTTP 404 Not Found.",
            "qualities": "• Immediate session revocation\n• Audit compliance\n• Non-destructive franchise preservation"
        }
    ]

    for uc in use_case_specs:
        build_use_case_table(doc, uc["name"], uc)
        doc.add_page_break()

    # ==========================================
    # USER STORIES (PAGE 38)
    # ==========================================
    doc.add_heading("2.3 User Stories", level=2)
    add_placeholder("Document the 20 formal Agile user stories partitioned into Fan, Team Manager, and System Administrator roles:")
    
    user_stories = [
        # Fan
        ("US-01 (Fan Registration)", "As a cricket fan, I want to create a free personal account, so that I can explore tournament rosters and personalized registry features.\n• Acceptance Criteria: Requires valid email syntax; enforces password length >= 8 characters; rejects duplicate emails with clear toast; returns active Bearer session upon completion."),
        ("US-02 (User Login)", "As a registered user, I want to sign in with my email and password, so that I can access features permitted to my role.\n• Acceptance Criteria: Rejects invalid credentials with HTTP 401; stores Bearer token in localStorage; dispatches admins to admin.html, managers to series.html, and fans to index.html."),
        ("US-03 (Player Search)", "As a fan, I want to search players by name, so that I can quickly locate specific athletes across teams.\n• Acceptance Criteria: Search input filters player cards in real time (< 50ms) without full-page reloads."),
        ("US-04 (Role Filtering)", "As a fan, I want to filter player rosters by cricket role, so that I can inspect specialist bowlers, batsmen, all-rounders, or wicket-keepers.\n• Acceptance Criteria: Selecting a role capsule restricts the roster display exclusively to matching players."),
        ("US-05 (Tournament Browsing)", "As a fan, I want to view all scheduled tournament series, so that I know which international competitions are registered.\n• Acceptance Criteria: Series cards render tournament title, host nation, and flag icons for all participating nations."),
        ("US-06 (Final Squad Inspection)", "As a fan, I want to inspect finalized tournament squads, so that I can see official team lineups.\n• Acceptance Criteria: 'View Squad' button is active only when squad status is 'final'; opens zero-scroll modal displaying role breakdown and all player portraits."),
        ("US-07 (Profile Customization)", "As an authenticated user, I want to update my full name, so that my account accurately reflects my identity.\n• Acceptance Criteria: Submits PUT /api/auth/profile; updates UI and localStorage display immediately."),
        ("US-08 (Avatar Upload)", "As an authenticated user, I want to upload a custom profile photo, so that my profile is personalized.\n• Acceptance Criteria: Validates format (PNG/JPG/WEBP); strips EXIF data; converts to .webp; saves under images/uploads/avatars/."),
        ("US-09 (Password Change)", "As an authenticated user, I want to update my password, so that I can secure my account.\n• Acceptance Criteria: Requires current password verification; enforces new password length >= 8; re-hashes with PBKDF2 (1M iterations)."),
        # Manager
        ("US-10 (Manager Onboarding)", "As an invited team manager, I want to complete my registration via invitation link, so that I can assume management of my franchise.\n• Acceptance Criteria: Validates token within 3-day window; auto-binds user to target franchise; invalidates token after single use."),
        ("US-11 (Franchise Player Addition)", "As a team manager, I want to add new players to my franchise roster, so that they are eligible for tournament selection.\n• Acceptance Criteria: Manager cannot assign players to rival franchises; requires name and role; persists player to database."),
        ("US-12 (Player Profile Editing)", "As a team manager, I want to edit metadata for players in my franchise, so that playing styles and numbers remain accurate.\n• Acceptance Criteria: Blocks managers from editing players belonging to other teams with HTTP 403 Forbidden."),
        ("US-13 (Squad Draft Curation)", "As a team manager, I want to pick and unpick players into a draft squad, so that I can evaluate different team combinations.\n• Acceptance Criteria: Allows selecting 0 to 25 players; updates live role mix counters in real time; draft squad remains hidden from fans and rivals."),
        ("US-14 (Live Squad Mix Feedback)", "As a team manager, I want real-time feedback on squad composition, so that I know if my squad satisfies tournament balance rules.\n• Acceptance Criteria: Displays live counts for Batsmen, Bowlers, All-Rounders, and Wicket-Keepers; highlights wicket-keeper card with red warning if count is zero."),
        ("US-15 (Squad Finalization)", "As a team manager, I want to finalize and lock my tournament squad, so that our official lineup is registered.\n• Acceptance Criteria: Requires minimum 11 players and at least 1 wicket-keeper; permanently locks squad against future edits."),
        # Admin
        ("US-16 (Franchise Creation)", "As an administrator, I want to register new national franchises, so that new teams can participate in competitions.\n• Acceptance Criteria: Requires unique team name and short code; permits custom flag graphic upload."),
        ("US-17 (Franchise Deletion Protection)", "As an administrator, I want the system to block deletion of franchises with registered players, so that data integrity is maintained.\n• Acceptance Criteria: Rejects deletion with HTTP 409 Conflict if players, active managers, pending invites, or tournament assignments exist."),
        ("US-18 (Manager Invitation Issuance)", "As an administrator, I want to generate invitation links for vacant franchises, so that prospective managers can onboard securely.\n• Acceptance Criteria: Restricts invitations to vacant teams; prevents multiple pending invitations for the same team."),
        ("US-19 (Tournament Series Setup)", "As an administrator, I want to create tournaments and assign competing teams, so that managers can begin squad selection.\n• Acceptance Criteria: Requires series name, host country, and at least two participating teams."),
        ("US-20 (Platform Branding & Customization)", "As an administrator, I want to configure the platform title and upload a custom logo, so that the application reflects official league branding.\n• Acceptance Criteria: Requires admin role authorization; updates site title in app_settings table via PUT /api/admin/settings; validates logo image format via Pillow; updates site navigation headers in real time.")
    ]

    for us_title, us_desc in user_stories:
        p_us = doc.add_paragraph()
        p_us.paragraph_format.space_before = Pt(3)
        p_us.paragraph_format.space_after = Pt(2)
        r_ust = p_us.add_run(f"• {us_title}: ")
        r_ust.font.name = "Times New Roman"
        r_ust.font.size = Pt(10)
        r_ust.font.bold = True
        r_usb = p_us.add_run(us_desc)
        r_usb.font.name = "Times New Roman"
        r_usb.font.size = Pt(9.5)

    doc.add_page_break()

    # ==========================================
    # STORYBOARDS (PAGES 39 & 40)
    # ==========================================
    doc.add_heading("2.4 Storyboards", level=2)
    add_placeholder("Visual navigation storyboard flowcharts illustrating end-to-end user journeys for Fan, Team Manager, and Administrator workflows.")
    add_hint("Reference spec Part 21.4.4; SB-01, SB-02, SB-03.")

    add_screenshot("Figure 15: SB-01 - Fan Discovery & Squad Inspection Storyboard\n(Visitor Lands -> Explores Registry -> Browses Tournaments -> Inspects Locked Squad Modal)")
    add_screenshot("Figure 16: SB-02 - Manager Team Onboarding & Squad Finalization Storyboard\n(Receives Invite Token -> Completes Onboarding -> Opens Two-Column Squad Selector -> Finalizes & Locks Roster)")
    doc.add_page_break()

    add_screenshot("Figure 17: SB-03 - Administrator League Setup & Governance Storyboard\n(Admin Sign In -> Teams Page Flags Upload -> Admin Console Manager Invite & Branding -> Series Page Tournament Setup -> System Background Audit Logging)")
    doc.add_page_break()

    # ==========================================
    # PAGE 41: REFERENCES & VERIFICATION REGISTER
    # ==========================================
    doc.add_heading("References", level=1)
    
    citations = [
        "1. IEEE Std 830-1998: IEEE Recommended Practice for Software Requirements Specifications. Institute of Electrical and Electronics Engineers, New York, 1998.",
        "2. ISO/IEC/IEEE 29148:2018: Systems and Software Engineering — Life Cycle Processes — Requirements Engineering. ISO/IEC/IEEE, Geneva, Switzerland, 2018.",
        "3. NIST Special Publication 800-63B: Digital Identity Guidelines: Authentication and Lifecycle Management. National Institute of Standards and Technology, U.S. Department of Commerce, 2020.",
        "4. OWASP Foundation: OWASP Top 10: 2021 — The Ten Most Critical Web Application Security Risks. Open Web Application Security Project, 2021.",
        "5. Pallets Projects: Flask Framework Documentation (Version 3.1.2). Available at: https://flask.palletsprojects.com/.",
        "6. SQLite Consortium: SQLite Architectural Specifications & Write-Ahead Logging (WAL) Technical Documentation (Version 3.50.x). Available at: https://www.sqlite.org/wal.html.",
        "7. Marylebone Cricket Club (MCC): The Laws of Cricket (2017 Code 3rd Edition - 2022). Law 27: The Wicket-Keeper. Lord's Ground, London."
    ]
    for c in citations:
        p_c = doc.add_paragraph()
        p_c.paragraph_format.space_before = Pt(2)
        p_c.paragraph_format.space_after = Pt(4)
        r_c = p_c.add_run(c)
        r_c.font.name = "Times New Roman"
        r_c.font.size = Pt(10)

    doc.add_heading("Verification & Quality Assurance Summary", level=2)
    add_placeholder("Summary of automated testing suite execution covering 17 Pytest test cases across schema migrations, RBAC security, and squad locking triggers.")
    add_hint("Reference spec Part 18; 17 Pytest cases: 16 Passed, 1 Skipped, 0 Failed.")

    # Test cases table
    test_summary = [
        ("test_schema_migration_v14", "Validates SQLite schema version 14 and all 15 application tables", "PASSED"),
        ("test_foreign_key_pragmas", "Ensures PRAGMA foreign_keys = ON and WAL journaling active", "PASSED"),
        ("test_fan_registration_valid", "Tests user creation with valid 8-character password", "PASSED"),
        ("test_fan_registration_short_pw", "Asserts rejection of password < 8 chars with HTTP 400", "PASSED"),
        ("test_manager_invite_token_expiry", "Validates 72-hour cryptographic token lifespan", "PASSED"),
        ("test_manager_team_scoping", "Verifies manager cannot mutate rival franchise players", "PASSED"),
        ("test_squad_draft_save", "Validates saving draft squad (0-25 players) without public leak", "PASSED"),
        ("test_squad_final_trigger_lock", "Asserts trigger trg_squad_not_locked aborts post-final edits", "PASSED"),
        ("test_team_deletion_409_blockers", "Verifies 4 pre-flight blockers prevent illegal cascade deletion", "PASSED"),
        ("test_pillow_image_sanitization", "Validates EXIF stripping and conversion to WebP format", "PASSED"),
        ("test_audit_log_immutability", "Ensures critical administrative actions log actor IP and timestamp", "PASSED"),
        ("test_rbac_admin_routes", "Asserts non-admin requests to /api/admin/* return HTTP 403", "PASSED"),
        ("test_live_scoring_unsupported", "Validates system returns HTTP 404 for live scoring endpoints", "SKIPPED")
    ]
    
    tbl_test = doc.add_table(rows=len(test_summary)+1, cols=3)
    tbl_test.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders(tbl_test)
    t_hdrs = ["Test Case Identifier", "Target Assertion & Verification Scope", "Result"]
    t_widths = [Inches(2.2), Inches(3.2), Inches(0.8)]
    for i, h in enumerate(t_hdrs):
        c = tbl_test.rows[0].cells[i]
        c.width = t_widths[i]
        set_cell_shading(c, "F2F4F7")
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.font.bold = True
        r.font.size = Pt(9.5)
        
    for r_idx, (t_id, t_scope, t_res) in enumerate(test_summary):
        row = tbl_test.rows[r_idx+1]
        for c_idx, val in enumerate([t_id, t_scope, t_res]):
            cell = row.cells[c_idx]
            cell.width = t_widths[c_idx]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 2 else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val)
            r.font.size = Pt(9)
            if c_idx == 2:
                r.font.bold = True
                if val == "PASSED":
                    r.font.color.rgb = RGBColor(0x16, 0x65, 0x34)
                else:
                    r.font.color.rgb = RGBColor(0x9A, 0x34, 0x12)

    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # Defect register
    doc.add_heading("Defect & Discrepancy Register (GAP-001 to GAP-008)", level=2)
    add_placeholder("Document verified implementation nuances and documented discrepancies between UI placeholders and backend enforcement rules.")
    add_hint("Reference spec Part 20; GAP-001 (UI 6-char placeholder vs backend 8-char limit), GAP-002 (Wicket-keeper check in JS vs DB trigger lock).")

    # Output file
    os.makedirs("report_output", exist_ok=True)
    out_path = "report_output/Cricket_Registry_SRS_Template.docx"
    doc.save(out_path)
    print(f"Template successfully created at: {out_path}")

if __name__ == "__main__":
    create_full_document()
