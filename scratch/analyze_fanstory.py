import xml.etree.ElementTree as ET
import re

with open(r'D:\Full-Stack-Python-Based-Cricket-Stats-and-Scorecard-Pro\fanstory.md', 'r', encoding='utf-8') as f:
    text = f.read()

chunks = re.split(r'(?m)^(?=[A-Za-z0-9 ]+(?:page|window) code:?)', text)
pages = []
for c in chunks:
    c = c.strip()
    if not c:
        continue
    lines = c.splitlines()
    header = lines[0].strip().rstrip(':')
    xml_start = c.find('<mxGraphModel')
    xml_end = c.rfind('</mxGraphModel>')
    if xml_start != -1 and xml_end != -1:
        xml_content = c[xml_start:xml_end+15]
        root = ET.fromstring(xml_content)
        cells = root.findall('.//mxCell')
        f_cell = None
        for cell in cells:
            if cell.attrib.get('id') == 'f':
                f_cell = cell
                break
        f_geom = f_cell.find('mxGeometry') if f_cell is not None else None
        fw = f_geom.attrib.get('width', '?') if f_geom is not None else '?'
        fh = f_geom.attrib.get('height', '?') if f_geom is not None else '?'
        pw = root.attrib.get('pageWidth', '?')
        ph = root.attrib.get('pageHeight', '?')
        pages.append({
            'header': header,
            'cells_count': len(cells),
            'frame': (fw, fh),
            'page_size': (pw, ph),
            'xml_length': len(xml_content)
        })
        print(f"{header:26} | cells: {len(cells):3} | frame: {fw:>4} x {fh:<4} | page: {pw:>4} x {ph:<4} | xml: {len(xml_content):5} chars")
