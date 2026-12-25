import docx
import sys
sys.stdout.reconfigure(encoding='utf-8')

ref_path = r'MCA_Academic_Report_Toolkit\02_Benchmarks_And_Templates\RESEARCH PROJECT  SOFTWARE PROJECT PART 1  24MCAR295 MCA 2025-27 Report Format (1).docx'
doc = docx.Document(ref_path)

print("=== TABLE 11 (Database Table Example) ===")
tbl11 = doc.tables[11]
print(f"Rows: {len(tbl11.rows)}, Cols: {len(tbl11.columns)}")
for r in tbl11.rows:
    print([c.text.replace('\n', ' ').strip() for c in r.cells])

print("\n=== TABLE 26 (Test Case 1 Example) ===")
tbl26 = doc.tables[26]
print(f"Rows: {len(tbl26.rows)}, Cols: {len(tbl26.columns)}")
for r in tbl26.rows:
    print([c.text.replace('\n', ' ').strip() for c in r.cells])
