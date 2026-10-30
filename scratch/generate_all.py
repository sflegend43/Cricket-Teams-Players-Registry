import xml.etree.ElementTree as ET
import re

PAGE_META = [
    {"slug": "landing", "orig_header": "Landing page Code:", "title": "Landing Page", "header": "01 | Landing Page", "pw": 480, "ph": 520},
    {"slug": "signin", "orig_header": "Sign In page code:", "title": "Sign In Page", "header": "02 | Sign In Page", "pw": 480, "ph": 320},
    {"slug": "signup", "orig_header": "Sign up page code:", "title": "Sign Up Page", "header": "03 | Sign Up Page", "pw": 480, "ph": 320},
    {"slug": "dashboard", "orig_header": "Dashboard page code:", "title": "Dashboard Page", "header": "04 | Dashboard Page", "pw": 480, "ph": 320},
    {"slug": "teams", "orig_header": "team page code:", "title": "Teams Directory Page", "header": "05 | Teams Directory Page", "pw": 480, "ph": 340},
    {"slug": "players", "orig_header": "Players Page code:", "title": "Players Directory Page", "header": "06 | Players Directory Page", "pw": 480, "ph": 400},
    {"slug": "series", "orig_header": "Series page code:", "title": "Series & Tournaments Page", "header": "07 | Series & Tournaments Page", "pw": 480, "ph": 350},
    {"slug": "squad", "orig_header": "View squad window code:", "title": "View Squad Window", "header": "08 | View Squad Window", "pw": 480, "ph": 280},
    {"slug": "profile", "orig_header": "Profile page code:", "title": "Profile Page", "header": "09 | Profile Page", "pw": 480, "ph": 340},
    {"slug": "roster", "orig_header": "view roster page code:", "title": "View Roster Page", "header": "10 | View Roster Page", "pw": 480, "ph": 360},
]

SCALE = 0.5

def escape_xml_attr(val):
    if not isinstance(val, str):
        val = str(val)
    return val.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def scale_style(style_str, scale=SCALE):
    if not style_str:
        return style_str
    parts = style_str.split(';')
    new_parts = []
    for p in parts:
        if not p:
            continue
        if p.startswith('fontSize='):
            fs = float(p.split('=')[1])
            new_fs = max(4, round(fs * scale))
            new_parts.append(f'fontSize={new_fs}')
        elif p.startswith('spacingLeft='):
            sp = float(p.split('=')[1])
            new_parts.append(f'spacingLeft={max(1, round(sp * scale))}')
        else:
            new_parts.append(p)
    return ';'.join(new_parts) + (';' if style_str.endswith(';') else '')

def parse_original_pages(md_path):
    with open(md_path, 'r', encoding='utf-8') as f:
        text = f.read()
    matches = list(re.finditer(r'<mxGraphModel[\s\S]*?</mxGraphModel>', text))
    parsed = []
    for m in matches:
        root = ET.fromstring(m.group(0))
        parsed.append(root)
    return parsed

def serialize_model_compact(model_elem, indent=""):
    lines = []
    m_attrs = ' '.join([f'{k}="{escape_xml_attr(v)}"' for k, v in model_elem.attrib.items()])
    lines.append(f'{indent}<mxGraphModel {m_attrs}>')
    lines.append(f'{indent}  <root>')
    for cell in model_elem.findall('.//mxCell'):
        c_attrs = ' '.join([f'{k}="{escape_xml_attr(v)}"' for k, v in cell.attrib.items()])
        geom = cell.find('mxGeometry')
        if geom is not None:
            g_attrs_dict = {k: v for k, v in geom.attrib.items() if k != 'as'}
            g_attrs = ' '.join([f'{k}="{escape_xml_attr(v)}"' for k, v in g_attrs_dict.items()])
            g_str = f'<mxGeometry {g_attrs} as="geometry"' if g_attrs else '<mxGeometry as="geometry"'
            pts = geom.findall('.//mxPoint')
            if not pts:
                lines.append(f'{indent}    <mxCell {c_attrs}>{g_str}/></mxCell>')
            else:
                pt_strs = ''.join([f'<mxPoint ' + ' '.join([f'{k}="{escape_xml_attr(v)}"' for k, v in p.attrib.items()]) + '/>' for p in pts])
                lines.append(f'{indent}    <mxCell {c_attrs}>{g_str}>{pt_strs}</mxGeometry></mxCell>')
        else:
            lines.append(f'{indent}    <mxCell {c_attrs}/>')
    lines.append(f'{indent}  </root>')
    lines.append(f'{indent}</mxGraphModel>')
    return '\n'.join(lines)

def serialize_mxfile_compact(mxfile_elem):
    lines = []
    f_attrs = ' '.join([f'{k}="{escape_xml_attr(v)}"' for k, v in mxfile_elem.attrib.items()])
    lines.append(f'<mxfile {f_attrs}>')
    for diag in mxfile_elem.findall('diagram'):
        d_attrs = ' '.join([f'{k}="{escape_xml_attr(v)}"' for k, v in diag.attrib.items()])
        lines.append(f'  <diagram {d_attrs}>')
        model = diag.find('mxGraphModel')
        if model is not None:
            lines.append(serialize_model_compact(model, indent="    "))
        lines.append('  </diagram>')
    lines.append('</mxfile>')
    return '\n'.join(lines)

def build_reduced_page(root, meta, scale=SCALE):
    new_root = ET.Element('mxGraphModel', {
        'dx': '600',
        'dy': '450',
        'grid': '1',
        'gridSize': '10',
        'page': '1',
        'pageWidth': str(meta['pw']),
        'pageHeight': str(meta['ph'])
    })
    new_root_elem = ET.SubElement(new_root, 'root')
    
    geoms = []
    for c in root.findall('.//mxCell'):
        g = c.find('mxGeometry')
        if g is not None and 'x' in g.attrib:
            geoms.append((float(g.attrib['x']), float(g.attrib['y'])))
    
    min_y = min([y for _, y in geoms]) if geoms else 20
    y_shift = 20 - min_y if min_y < 0 else 0

    for cell in root.findall('.//mxCell'):
        new_cell = ET.SubElement(new_root_elem, 'mxCell', cell.attrib.copy())
        if 'style' in new_cell.attrib:
            new_cell.attrib['style'] = scale_style(new_cell.attrib['style'], scale)
        
        g = cell.find('mxGeometry')
        if g is not None:
            new_g = ET.SubElement(new_cell, 'mxGeometry', g.attrib.copy())
            if 'x' in new_g.attrib:
                orig_x = float(new_g.attrib['x'])
                new_x = round((orig_x - 80) * scale + 15)
                new_g.attrib['x'] = str(new_x)
            if 'y' in new_g.attrib:
                orig_y = float(new_g.attrib['y'])
                new_y = round((orig_y + y_shift) * scale)
                new_g.attrib['y'] = str(new_y)
            if 'width' in new_g.attrib:
                orig_w = float(new_g.attrib['width'])
                new_g.attrib['width'] = str(round(orig_w * scale))
            if 'height' in new_g.attrib:
                orig_h = float(new_g.attrib['height'])
                new_g.attrib['height'] = str(round(orig_h * scale))
            for pt in g.findall('.//mxPoint'):
                ET.SubElement(new_g, 'mxPoint', pt.attrib.copy())

    return new_root

def build_combined_canvas(parsed_pages, scale=SCALE):
    comb_root = ET.Element('mxGraphModel', {
        'dx': '1200',
        'dy': '800',
        'grid': '1',
        'gridSize': '10',
        'page': '1',
        'pageWidth': '2400',
        'pageHeight': '1020'
    })
    comb_root_elem = ET.SubElement(comb_root, 'root')
    ET.SubElement(comb_root_elem, 'mxCell', {'id': '0'})
    ET.SubElement(comb_root_elem, 'mxCell', {'id': '1', 'parent': '0'})

    col_width = 460
    left_margin = 30

    for idx, (orig_root, meta) in enumerate(zip(parsed_pages, PAGE_META)):
        page_num = idx + 1
        prefix = f"p{page_num}_"
        col = idx % 5
        row = idx // 5

        col_x = left_margin + col * col_width
        row_y = 50 if row == 0 else 580
        hdr_y = 18 if row == 0 else 548

        hdr_cell = ET.SubElement(comb_root_elem, 'mxCell', {
            'id': f'{prefix}header',
            'value': meta['header'],
            'style': 'rounded=1;arcSize=14;fillColor=#1E293B;strokeColor=#475569;fontColor=#FFFFFF;fontSize=9;fontStyle=1;align=center;',
            'vertex': '1',
            'parent': '1'
        })
        ET.SubElement(hdr_cell, 'mxGeometry', {
            'x': str(col_x + 50),
            'y': str(hdr_y),
            'width': '300',
            'height': '22',
            'as': 'geometry'
        })

        geoms = []
        for c in orig_root.findall('.//mxCell'):
            g = c.find('mxGeometry')
            if g is not None and 'x' in g.attrib:
                geoms.append((float(g.attrib['x']), float(g.attrib['y'])))
        min_y = min([y for _, y in geoms]) if geoms else 20
        y_shift = 20 - min_y if min_y < 0 else 0

        for cell in orig_root.findall('.//mxCell'):
            cid = cell.attrib.get('id')
            if cid in ['0', '1']:
                continue
            
            new_attrib = cell.attrib.copy()
            new_attrib['id'] = prefix + cid
            new_attrib['parent'] = '1'

            if 'source' in new_attrib:
                new_attrib['source'] = prefix + new_attrib['source']
            if 'target' in new_attrib:
                new_attrib['target'] = prefix + new_attrib['target']

            if 'style' in new_attrib:
                new_attrib['style'] = scale_style(new_attrib['style'], scale)

            new_cell = ET.SubElement(comb_root_elem, 'mxCell', new_attrib)

            g = cell.find('mxGeometry')
            if g is not None:
                new_g = ET.SubElement(new_cell, 'mxGeometry', g.attrib.copy())
                if 'x' in new_g.attrib:
                    orig_x = float(new_g.attrib['x'])
                    local_x = round((orig_x - 80) * scale + 15)
                    new_g.attrib['x'] = str(col_x + local_x)
                if 'y' in new_g.attrib:
                    orig_y = float(new_g.attrib['y'])
                    local_y = round((orig_y + y_shift) * scale)
                    new_g.attrib['y'] = str(row_y + local_y)
                if 'width' in new_g.attrib:
                    orig_w = float(new_g.attrib['width'])
                    new_g.attrib['width'] = str(round(orig_w * scale))
                if 'height' in new_g.attrib:
                    orig_h = float(new_g.attrib['height'])
                    new_g.attrib['height'] = str(round(orig_h * scale))
                for pt in g.findall('.//mxPoint'):
                    ET.SubElement(new_g, 'mxPoint', pt.attrib.copy())

    return comb_root

def build_mxfile(reduced_roots, comb_root):
    mxfile = ET.Element('mxfile', {
        'host': 'app.diagrams.net',
        'modified': '2026-10-28T16:00:00.000Z',
        'agent': 'Antigravity',
        'version': '21.0.0',
        'type': 'device'
    })

    diag_comb = ET.SubElement(mxfile, 'diagram', {
        'id': 'all_pages_overview',
        'name': 'All Pages Overview'
    })
    diag_comb.append(comb_root)

    for idx, (r_root, meta) in enumerate(zip(reduced_roots, PAGE_META)):
        diag = ET.SubElement(mxfile, 'diagram', {
            'id': f"page_{idx+1}_{meta['slug']}",
            'name': meta['header']
        })
        diag.append(r_root)

    return mxfile

def main():
    # Read original from workspace or D: (we have original in backup or can read from D: or git if needed)
    # Note: D: already has 10 pages in parsed form
    src_path = r'D:\Full-Stack-Python-Based-Cricket-Stats-and-Scorecard-Pro\fanstory.md'
    parsed = parse_original_pages(src_path)
    reduced_roots = [build_reduced_page(r, m) for r, m in zip(parsed, PAGE_META)]
    comb_canvas = build_combined_canvas(parsed)
    mxfile = build_mxfile(reduced_roots, comb_canvas)

    comb_canvas_str = serialize_model_compact(comb_canvas)
    mxfile_str = serialize_mxfile_compact(mxfile)
    reduced_page_strs = [serialize_model_compact(r) for r in reduced_roots]

    # Validate all XML strings
    ET.fromstring(comb_canvas_str)
    ET.fromstring(mxfile_str)
    for s in reduced_page_strs:
        ET.fromstring(s)
    print("All XML structures successfully validated with ElementTree!")

    # Assemble the markdown content
    md_lines = [
        "# Cricket Registry - Fan Story Wireframe Specification",
        "",
        "> This document contains the reduced-size Draw.io XML wireframes for all 10 pages of the Fan Story.",
        "> - **Scale:** 50% reduced size (frame width ~300px, proportional heights, font sizes scaled down).",
        "> - **Combined Diagram:** All 10 screens placed together on a single 5x2 overview canvas with zero overlap.",
        "> - **Multi-Page File:** Standard Draw.io `<mxfile>` with tabs for all pages and the full overview board.",
        "",
        "---",
        "",
        "## 1. Combined Single-Canvas Code (All 10 Pages on One Screen)",
        "",
        "Paste this single `<mxGraphModel>` into Draw.io (**Arrange > Insert > Advanced > XML** or **File > Import**) to view all 10 pages neatly laid out on one canvas:",
        "",
        "```xml",
        comb_canvas_str,
        "```",
        "",
        "---",
        "",
        "## 2. Combined Multi-Page File Code (`<mxfile>` with Tabs)",
        "",
        "Save this code with a `.drawio` extension or import it into Draw.io to get all pages organized in bottom tabs (`All Pages Overview` + 10 individual pages):",
        "",
        "```xml",
        mxfile_str,
        "```",
        "",
        "---",
        "",
        "## 3. Reduced Size Code for Each Individual Page",
        ""
    ]

    for idx, (meta, p_str) in enumerate(zip(PAGE_META, reduced_page_strs)):
        md_lines.append(f"### {meta['orig_header']}")
        md_lines.append("")
        md_lines.append("```xml")
        md_lines.append(p_str)
        md_lines.append("```")
        md_lines.append("")

    full_md = '\n'.join(md_lines)

    # Save to D:\Full-Stack-Python-Based-Cricket-Stats-and-Scorecard-Pro\fanstory.md
    with open(src_path, 'w', encoding='utf-8') as f:
        f.write(full_md)
    print(f"Updated: {src_path} ({len(full_md)} chars)")

    # Save to workspace: C:\Users\E-TIME\Cricket Team & Player Registry\fanstory.md
    ws_path = r'C:\Users\E-TIME\Cricket Team & Player Registry\fanstory.md'
    with open(ws_path, 'w', encoding='utf-8') as f:
        f.write(full_md)
    print(f"Created: {ws_path}")

    # Also save .drawio files for convenience
    drawio_d = r'D:\Full-Stack-Python-Based-Cricket-Stats-and-Scorecard-Pro\fanstory.drawio'
    with open(drawio_d, 'w', encoding='utf-8') as f:
        f.write(mxfile_str)
    print(f"Created .drawio file: {drawio_d}")

    drawio_ws = r'C:\Users\E-TIME\Cricket Team & Player Registry\fanstory.drawio'
    with open(drawio_ws, 'w', encoding='utf-8') as f:
        f.write(mxfile_str)
    print(f"Created .drawio file: {drawio_ws}")

if __name__ == '__main__':
    main()
