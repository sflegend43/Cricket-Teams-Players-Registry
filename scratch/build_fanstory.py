import xml.etree.ElementTree as ET
import re

PAGE_META = [
    {"slug": "landing", "title": "Landing Page", "header": "01 | Landing Page", "pw": 480, "ph": 520},
    {"slug": "signin", "title": "Sign In Page", "header": "02 | Sign In Page", "pw": 480, "ph": 320},
    {"slug": "signup", "title": "Sign Up Page", "header": "03 | Sign Up Page", "pw": 480, "ph": 320},
    {"slug": "dashboard", "title": "Dashboard Page", "header": "04 | Dashboard Page", "pw": 480, "ph": 320},
    {"slug": "teams", "title": "Teams Page", "header": "05 | Teams Directory Page", "pw": 480, "ph": 340},
    {"slug": "players", "title": "Players Page", "header": "06 | Players Directory Page", "pw": 480, "ph": 400},
    {"slug": "series", "title": "Series Page", "header": "07 | Series & Tournaments Page", "pw": 480, "ph": 350},
    {"slug": "squad", "title": "View Squad Window", "header": "08 | View Squad Window", "pw": 480, "ph": 280},
    {"slug": "profile", "title": "Profile Page", "header": "09 | Profile Page", "pw": 480, "ph": 340},
    {"slug": "roster", "title": "View Roster Page", "header": "10 | View Roster Page", "pw": 480, "ph": 360},
]

SCALE = 0.5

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
    for i, m in enumerate(matches):
        xml_str = m.group(0)
        root = ET.fromstring(xml_str)
        parsed.append(root)
    return parsed

def build_reduced_page_root(root, meta, scale=SCALE):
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

def build_combined_single_canvas(parsed_pages, scale=SCALE):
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

def build_drawio_mxfile(reduced_roots, combined_root):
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
    diag_comb.append(combined_root)

    for idx, (r_root, meta) in enumerate(zip(reduced_roots, PAGE_META)):
        diag = ET.SubElement(mxfile, 'diagram', {
            'id': f"page_{idx+1}_{meta['slug']}",
            'name': meta['header']
        })
        diag.append(r_root)

    return mxfile

if __name__ == '__main__':
    parsed = parse_original_pages(r'D:\Full-Stack-Python-Based-Cricket-Stats-and-Scorecard-Pro\fanstory.md')
    reduced_roots = [build_reduced_page_root(r, m) for r, m in zip(parsed, PAGE_META)]
    comb_canvas = build_combined_single_canvas(parsed)
    mxfile = build_drawio_mxfile(reduced_roots, comb_canvas)

    cell_ids = {c.attrib.get('id') for c in comb_canvas.findall('.//mxCell')}
    errors = []
    for cell in comb_canvas.findall('.//mxCell'):
        if cell.attrib.get('edge') == '1':
            src = cell.attrib.get('source')
            tgt = cell.attrib.get('target')
            if src not in cell_ids:
                errors.append(f"Missing source: {src} in edge {cell.attrib.get('id')}")
            if tgt not in cell_ids:
                errors.append(f"Missing target: {tgt} in edge {cell.attrib.get('id')}")

    print("Edge errors in comb_canvas:", len(errors))
    all_ids = [c.attrib.get('id') for c in comb_canvas.findall('.//mxCell')]
    print("Total cells:", len(all_ids), "Unique cells:", len(set(all_ids)))
