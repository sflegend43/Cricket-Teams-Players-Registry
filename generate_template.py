"""
generate_template.py
Generates the pixel-faithful, fill-in-the-blanks SRS report template Word document (.docx)
for the Cricket Team & Player Registry System ("CricketStats Pro").
Aligned with the UET Lahore CS Department reference report format.
"""

import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

def create_element(name):
    return OxmlElement(name)

def set_cell_border(cell, **kwargs):
    """
    kwargs: top, bottom, left, right
    values: dict(val='single', sz=4, color='000000', space=0)
    """
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(r'<w:tcBorders %s/>' % nsdecls('w'))
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        edge_data = kwargs.get(edge)
        if edge_data:
            tag = f'w:{edge}'
            val = edge_data.get('val', 'single')
            sz = edge_data.get('sz', 4)
            color = edge_data.get('color', '000000')
            b_xml = f'<{tag} {nsdecls("w")} w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
            tcBorders.append(parse_xml(b_xml))
    tcPr.append(tcBorders)

def set_table_borders(table, val="single", sz="4", color="000000"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def set_cell_shading(cell, color_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{color_hex}"/>')
    tcPr.append(shd)

def set_section_page_borders(section):
    sectPr = section._sectPr
    # Double line border matching reference report
    pgBorders = parse_xml(
        f'<w:pgBorders {nsdecls("w")} w:offsetFrom="page">'
        f'  <w:top w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
        f'  <w:left w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
        f'  <w:bottom w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
        f'  <w:right w:val="double" w:sz="12" w:space="24" w:color="000000"/>'
        f'</w:pgBorders>'
    )
    sectPr.append(pgBorders)

def setup_footer(section):
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run("Page ")
    run.font.name = "Times New Roman"
    run.font.size = Pt(10)
    
    # Word PAGE field
    fldSimple = parse_xml(r'<w:fldSimple %s w:instr="PAGE"/>' % nsdecls('w'))
    r_fld = p.add_run()
    r_fld.font.name = "Times New Roman"
    r_fld.font.size = Pt(10)
    r_fld._r.append(fldSimple)

def add_caption_field(paragraph, prefix, label_text):
    """Adds a dynamic SEQ field caption: e.g. Figure { SEQ Figure } : Caption"""
    r1 = paragraph.add_run(f"{prefix} ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11)
    r1.font.bold = True
    
    fld = parse_xml(r'<w:fldSimple %s w:instr="SEQ %s \* ARABIC"/>' % (nsdecls('w'), prefix))
    r_fld = paragraph.add_run()
    r_fld.font.name = "Times New Roman"
    r_fld.font.size = Pt(11)
    r_fld.font.bold = True
    r_fld._r.append(fld)
    
    r2 = paragraph.add_run(f" : {label_text}")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(11)
    r2.font.bold = True

def add_student_placeholder(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    pPr = p._p.get_or_add_pPr()
    shd = parse_xml(r'<w:shd %s w:val="clear" w:color="auto" w:fill="F3F4F6"/>' % nsdecls('w'))
    pPr.append(shd)
    run = p.add_run(f"[STUDENT TO WRITE: {text}]")
    run.font.name = "Times New Roman"
    run.font.size = Pt(10.5)
    run.font.italic = True
    run.font.color.rgb = RGBColor(0x37, 0x41, 0x51)
    return p

def add_writing_hint(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(f"Writing hint: {text}")
    run.font.name = "Times New Roman"
    run.font.size = Pt(9.5)
    run.font.italic = True
    run.font.color.rgb = RGBColor(0x4B, 0x55, 0x63)
    return p

def add_screenshot_frame(doc, fig_title):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.2)
    
    # Border & shading
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="8" w:space="0" w:color="9CA3AF"/>'
        f'  <w:left w:val="single" w:sz="8" w:space="0" w:color="9CA3AF"/>'
        f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="9CA3AF"/>'
        f'  <w:right w:val="single" w:sz="8" w:space="0" w:color="9CA3AF"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(tcBorders)
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="F9FAFB"/>')
    tcPr.append(shd)
    
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(38)
    p.paragraph_format.space_after = Pt(38)
    
    r = p.add_run(f"[INSERT SCREENSHOT: {fig_title}]\n(Dimensions: ~6.2\" × 3.2\" frame matching reference wireframe)")
    r.font.name = "Times New Roman"
    r.font.size = Pt(10.5)
    r.font.italic = True
    r.font.bold = True
    r.font.color.rgb = RGBColor(0x4B, 0x55, 0x63)
    
    # Caption paragraph directly beneath
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(4)
    p_cap.paragraph_format.space_after = Pt(8)
    add_caption_field(p_cap, "Figure", fig_title)
    return tbl

def build_wireframe_element_table(doc, table_title, elements):
    """
    Builds the reference wireframe element table underneath wireframe screenshot:
    Columns: Sr NO., Element, As Customer/Fan, As Manager, As Admin
    """
    p_tab_cap = doc.add_paragraph()
    p_tab_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tab_cap.paragraph_format.space_before = Pt(4)
    p_tab_cap.paragraph_format.space_after = Pt(4)
    add_caption_field(p_tab_cap, "Table", table_title)
    
    table = doc.add_table(rows=len(elements) + 1, cols=5)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, "single", "4", "000000")
    
    headers = ["Sr NO.", "Element", "As Fan", "As Manager", "As Admin"]
    col_widths = [Inches(0.7), Inches(1.5), Inches(1.3), Inches(1.3), Inches(1.4)]
    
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
        r.font.size = Pt(10)
        r.font.bold = True
        
    for r_idx, item in enumerate(elements):
        row = table.rows[r_idx + 1]
        for c_idx in range(5):
            cell = row.cells[c_idx]
            cell.width = col_widths[c_idx]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(str(item[c_idx]))
            r.font.name = "Times New Roman"
            r.font.size = Pt(9.5)
            
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

def build_use_case_table(doc, table_title, uc_data):
    """
    Builds the standardized two-column use case specification table matching reference:
    Schema:
    - Name
    - Participating Actor
    - Goals
    - Triggers
    - Pre-conditions
    - Post-conditions
    - Basic Flow (Actor / System 2 columns)
    - Alternative Flow
    - Exceptions
    - Qualities
    """
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(6)
    p_cap.paragraph_format.space_after = Pt(4)
    add_caption_field(p_cap, "Table", table_title)
    
    # Rows: Name, Actor, Goals, Triggers, Pre, Post, Basic Flow Header, Basic Flow Content, Alt, Exc, Qual
    table = doc.add_table(rows=11, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, "single", "4", "000000")
    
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
        r1.font.size = Pt(10)

    fill_row(0, "Name", uc_data["name"])
    fill_row(1, "Participating Actor", uc_data["actor"])
    fill_row(2, "Goals", uc_data["goals"])
    fill_row(3, "Triggers", uc_data["triggers"])
    fill_row(4, "Pre-conditions", uc_data["pre"])
    fill_row(5, "Post-conditions", uc_data["post"])
    
    # Basic Flow Header
    row_bf_hdr = table.rows[6]
    p_bf_lbl = row_bf_hdr.cells[0]
    p_bf_lbl.paragraphs[0].paragraph_format.space_before = Pt(2)
    p_bf_lbl.paragraphs[0].paragraph_format.space_after = Pt(2)
    r_bf = p_bf_lbl.paragraphs[0].add_run("Basic Flow")
    r_bf.font.name = "Times New Roman"
    r_bf.font.size = Pt(10)
    r_bf.font.bold = True
    
    # Sub-columns inside Basic Flow: Actor | System
    # We create a 2-column inner table or split columns
    row_bf_content = table.rows[7]
    # Merge cells or populate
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
    r_act_body.font.size = Pt(9.5)
    
    p_sys = cell_system.paragraphs[0]
    p_sys.paragraph_format.space_before = Pt(2)
    p_sys.paragraph_format.space_after = Pt(2)
    r_sys_title = p_sys.add_run("System Responses:\n")
    r_sys_title.font.name = "Times New Roman"
    r_sys_title.font.size = Pt(10)
    r_sys_title.font.bold = True
    r_sys_body = p_sys.add_run(uc_data["system_steps"])
    r_sys_body.font.name = "Times New Roman"
    r_sys_body.font.size = Pt(9.5)
    
    fill_row(8, "Alternative Flow", uc_data.get("alt", "Not available / handled via validation toasts."))
    fill_row(9, "Exceptions", uc_data.get("exceptions", "Network timeout or validation mismatch."))
    fill_row(10, "Qualities", uc_data.get("qualities", "• Fast response (< 200ms)\n• Secure (Bearer token RBAC)\n• Responsive design"))
    
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

print("Helper functions defined.")
