import xml.etree.ElementTree as ET
import re

PAGE_META = [
    {"slug": "landing", "orig_header": "Landing page Code:", "header": "01 | Landing Page", "pw": 480, "ph": 520},
    {"slug": "signin", "orig_header": "Sign In page code:", "header": "02 | Sign In Page", "pw": 480, "ph": 320},
    {"slug": "signup", "orig_header": "Sign up page code:", "header": "03 | Sign Up Page", "pw": 480, "ph": 320},
    {"slug": "dashboard", "orig_header": "Dashboard page code:", "header": "04 | Dashboard Page", "pw": 480, "ph": 320},
    {"slug": "teams", "orig_header": "team page code:", "header": "05 | Teams Directory Page", "pw": 480, "ph": 340},
    {"slug": "players", "orig_header": "Players Page code:", "header": "06 | Players Directory Page", "pw": 480, "ph": 400},
    {"slug": "series", "orig_header": "Series page code:", "header": "07 | Series & Tournaments Page", "pw": 480, "ph": 350},
    {"slug": "squad", "orig_header": "View squad window code:", "header": "08 | View Squad Window", "pw": 480, "ph": 280},
    {"slug": "profile", "orig_header": "Profile page code:", "header": "09 | Profile Page", "pw": 480, "ph": 340},
    {"slug": "roster", "orig_header": "view roster page code:", "header": "10 | View Roster Page", "pw": 480, "ph": 360},
]

def escape_xml_attr(val):
    if not isinstance(val, str):
        val = str(val)
    return val.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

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

def build_combined_canvas(reduced_roots):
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

    for idx, (r_root, meta) in enumerate(zip(reduced_roots, PAGE_META)):
        page_num = idx + 1
        prefix = f"p{page_num}_"
        col = idx % 5
        row = idx // 5

        col_x = left_margin + col * col_width
        row_y = 50 if row == 0 else 580
        hdr_y = 18 if row == 0 else 548

        # Header banner cell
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

        for cell in r_root.findall('.//mxCell'):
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

            new_cell = ET.SubElement(comb_root_elem, 'mxCell', new_attrib)

            g = cell.find('mxGeometry')
            if g is not None:
                new_g = ET.SubElement(new_cell, 'mxGeometry', g.attrib.copy())
                if 'x' in new_g.attrib:
                    local_x = float(new_g.attrib['x'])
                    new_g.attrib['x'] = str(round(col_x + local_x))
                if 'y' in new_g.attrib:
                    local_y = float(new_g.attrib['y'])
                    new_g.attrib['y'] = str(round(row_y + local_y))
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
    # Load 10 reduced pages from fanstory.md
    with open(r'c:\Users\E-TIME\Cricket Team & Player Registry\fanstory.md', 'r', encoding='utf-8') as f:
        text = f.read()

    pattern = r'### ([^\n]+)\n\n```xml\n(<mxGraphModel[\s\S]*?</mxGraphModel>)\n```'
    blocks = re.findall(pattern, text)
    if len(blocks) != 10:
        raise ValueError(f"Expected 10 blocks, found {len(blocks)}")

    reduced_roots = [ET.fromstring(b[1]) for b in blocks]
    comb_canvas = build_combined_canvas(reduced_roots)
    mxfile = build_mxfile(reduced_roots, comb_canvas)

    comb_canvas_str = serialize_model_compact(comb_canvas)
    mxfile_str = serialize_mxfile_compact(mxfile)
    reduced_page_strs = [serialize_model_compact(r) for r in reduced_roots]

    # Validate
    ET.fromstring(comb_canvas_str)
    ET.fromstring(mxfile_str)
    for s in reduced_page_strs:
        ET.fromstring(s)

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

    for meta, p_str in zip(PAGE_META, reduced_page_strs):
        md_lines.append(f"### {meta['orig_header']}")
        md_lines.append("")
        md_lines.append("```xml")
        md_lines.append(p_str)
        md_lines.append("```")
        md_lines.append("")

    full_md = '\n'.join(md_lines)

    paths = [
        r'D:\Full-Stack-Python-Based-Cricket-Stats-and-Scorecard-Pro\fanstory.md',
        r'C:\Users\E-TIME\Cricket Team & Player Registry\fanstory.md'
    ]
    for p in paths:
        with open(p, 'w', encoding='utf-8') as f:
            f.write(full_md)
        print(f"Written: {p} ({len(full_md)} chars, {len(full_md.splitlines())} lines)")

    drawio_paths = [
        r'D:\Full-Stack-Python-Based-Cricket-Stats-and-Scorecard-Pro\fanstory.drawio',
        r'C:\Users\E-TIME\Cricket Team & Player Registry\fanstory.drawio'
    ]
    for dp in drawio_paths:
        with open(dp, 'w', encoding='utf-8') as f:
            f.write(mxfile_str)
        print(f"Written: {dp}")

    # Also save the combined canvas directly as a .xml file for easy copy/paste
    with open(r'C:\Users\E-TIME\Cricket Team & Player Registry\combined_fanstory_canvas.xml', 'w', encoding='utf-8') as f:
        f.write(comb_canvas_str)
    print("Saved combined_fanstory_canvas.xml")

if __name__ == '__main__':
    main()
