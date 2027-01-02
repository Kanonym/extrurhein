# Sets the reply on A4 (Arial 10.5 pt, 2 cm margins) to see whether it stays on one page.
import re
from docx import Document
from docx.shared import Pt, Cm
t = open('/srv/desk/aa/reply_1.md', encoding='utf-8').read(); D = Document(); s = D.sections[0]
s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Cm(2)
n = D.styles['Normal']; n.font.name = 'Arial'; n.font.size = Pt(10.5)
for st in ('Normal','List Bullet','List Number'): D.styles[st].paragraph_format.space_after = Pt(3); D.styles[st].paragraph_format.line_spacing = 1.0
for line in t.split('\n'):
    if not line.strip(): continue
    st = 'List Bullet' if line.startswith('- ') else 'List Number' if re.match(r'\d\. ', line) else 'Normal'
    p = D.add_paragraph(style=st)
    for part in re.split(r'(\*\*.+?\*\*)', re.sub(r'^(- |\d\. )', '', line)): r = p.add_run(part.strip('*')); r.bold = part.startswith('**')
D.save('/srv/desk/aa/scratch/reply_page.docx')
print('words in the reply:', len(open('/srv/desk/aa/reply_1.md', encoding='utf-8').read().split()))
