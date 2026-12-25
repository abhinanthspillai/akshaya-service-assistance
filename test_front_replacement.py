import docx
import copy
import sys
sys.stdout.reconfigure(encoding='utf-8')

ref_path = r'MCA_Academic_Report_Toolkit\02_Benchmarks_And_Templates\RESEARCH PROJECT  SOFTWARE PROJECT PART 1  24MCAR295 MCA 2025-27 Report Format (1).docx'
abh_path = r'MCA_Academic_Report_Toolkit\02_Benchmarks_And_Templates\Abhinanth.docx'

doc_ref = docx.Document(ref_path)
doc_abh = docx.Document(abh_path)

# Let's see: in doc_abh, paragraphs 0 to 89
print("Abh paragraphs count:", len(doc_abh.paragraphs))
print("Abh body children:", len(doc_abh._element.body))
print("Ref body children:", len(doc_ref._element.body))

# Check element 90 in doc_abh (ABSTRACT)
print("Abh element 90 tag:", doc_abh._element.body[90].tag)
print("Abh element 90 text:", ''.join(doc_abh._element.body[90].itertext()))

# Check element 88 in doc_ref (ABSTRACT)
print("Ref element 88 tag:", doc_ref._element.body[88].tag)
print("Ref element 88 text:", ''.join(doc_ref._element.body[88].itertext()))
