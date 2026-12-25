import zipfile
import xml.etree.ElementTree as ET

ref_path = r'MCA_Academic_Report_Toolkit\02_Benchmarks_And_Templates\RESEARCH PROJECT  SOFTWARE PROJECT PART 1  24MCAR295 MCA 2025-27 Report Format (1).docx'

with zipfile.ZipFile(ref_path, 'r') as z:
    rels_xml = z.read('word/_rels/document.xml.rels')
    root = ET.fromstring(rels_xml)
    rel_map = {}
    for child in root:
        rid = child.attrib.get('Id')
        target = child.attrib.get('Target')
        rel_map[rid] = target

# Print image mappings
for rid, target in sorted(rel_map.items()):
    if 'media/' in target:
        print(f"{rid} -> {target}")
