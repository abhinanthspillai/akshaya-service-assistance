import docx
import sys
sys.stdout.reconfigure(encoding='utf-8')

ref_path = r'MCA_Academic_Report_Toolkit\02_Benchmarks_And_Templates\RESEARCH PROJECT  SOFTWARE PROJECT PART 1  24MCAR295 MCA 2025-27 Report Format (1).docx'
abh_path = r'MCA_Academic_Report_Toolkit\02_Benchmarks_And_Templates\Abhinanth.docx'

doc_ref = docx.Document(ref_path)
doc_abh = docx.Document(abh_path)

print("=== Comparing Front Matter Paragraphs ===")
print(f"Abh paras before Abstract: {next(i for i, p in enumerate(doc_abh.paragraphs) if 'ABSTRACT' in p.text.upper())}")
print(f"Ref paras before Abstract: {next(i for i, p in enumerate(doc_ref.paragraphs) if 'ABSTRACT' in p.text.upper())}")

for i in range(90):
    t_abh = doc_abh.paragraphs[i].text
    # find corresponding in ref if possible or print abh
    if t_abh.strip():
        print(f"P[{i:02d}]: {repr(t_abh)}")
