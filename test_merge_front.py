import docx
import sys
sys.stdout.reconfigure(encoding='utf-8')

ref_path = r'MCA_Academic_Report_Toolkit\02_Benchmarks_And_Templates\RESEARCH PROJECT  SOFTWARE PROJECT PART 1  24MCAR295 MCA 2025-27 Report Format (1).docx'
abh_path = r'MCA_Academic_Report_Toolkit\02_Benchmarks_And_Templates\Abhinanth.docx'

doc_ref = docx.Document(ref_path)
doc_abh = docx.Document(abh_path)

# Let's inspect the body XML elements of doc_ref and doc_abh
body_ref = doc_ref._element.body
body_abh = doc_abh._element.body

# In doc_abh, the element index of ABSTRACT is 90
# In doc_ref, the element index of ABSTRACT is 88

# Check:
print("Abh element 90 text:", ''.join(body_abh[90].itertext()))
print("Ref element 88 text:", ''.join(body_ref[88].itertext()))

# Let's see: elements 0 to 89 from body_abh should replace elements 0 to 87 in body_ref
# Let's test removing elements 0 to 87 from body_ref and inserting elements 0 to 89 from body_abh
import copy

new_body_elements = []
for i in range(90):
    new_body_elements.append(copy.deepcopy(body_abh[i]))

# Remove first 88 elements from body_ref
for _ in range(88):
    body_ref.remove(body_ref[0])

# Insert new elements at the beginning
for idx, el in enumerate(new_body_elements):
    body_ref.insert(idx, el)

test_out = r"scratch\test_merged_front.docx"
doc_ref.save(test_out)
print(f"Saved test merged docx to {test_out}")

# Verify it loads back
doc_test = docx.Document(test_out)
print("Loaded back successfully!")
print("Total paragraphs in test doc:", len(doc_test.paragraphs))
print("P[90] text:", repr(doc_test.paragraphs[90].text))
print("P[01] text:", repr(doc_test.paragraphs[1].text))
