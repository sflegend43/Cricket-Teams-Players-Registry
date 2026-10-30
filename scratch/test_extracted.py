import xml.etree.ElementTree as ET
import re

with open(r'c:\Users\E-TIME\Cricket Team & Player Registry\fanstory.md', 'r', encoding='utf-8') as f:
    text = f.read()

pattern = r'### ([^\n]+)\n\n```xml\n(<mxGraphModel[\s\S]*?</mxGraphModel>)\n```'
blocks = re.findall(pattern, text)
print(f"Extracted {len(blocks)} pages from section 3:")
for h, xml_str in blocks:
    root = ET.fromstring(xml_str)
    cells = root.findall('.//mxCell')
    pw = root.attrib.get("pageWidth")
    ph = root.attrib.get("pageHeight")
    print(f" - {h:30}: {len(cells):2} cells | pw={pw} ph={ph}")
