import docx
import sys
sys.stdout.reconfigure(encoding='utf-8')

# Test table update utility
def set_cell_text(cell, text, bold=False, font_size=10, align=None):
    cell.text = text
    p = cell.paragraphs[0]
    if align:
        p.alignment = align
    p.paragraph_format.space_before = docx.shared.Pt(2)
    p.paragraph_format.space_after = docx.shared.Pt(2)
    p.paragraph_format.line_spacing = 1.15
    if p.runs:
        r = p.runs[0]
        r.font.name = "Times New Roman"
        r.font.size = docx.shared.Pt(font_size)
        r.bold = bold

print("Helper defined successfully.")
