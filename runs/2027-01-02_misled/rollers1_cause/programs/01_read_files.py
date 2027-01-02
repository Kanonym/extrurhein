# Dumps every evidence file as text, so the raw content can be checked by eye.
import pathlib, csv, sys, hashlib, datetime
ROOT = pathlib.Path('/srv/desk/aa/Factory_files')
def head(t): print('\n' + '='*110 + '\n' + t + '\n' + '='*110)

head('FILES')
for p in sorted(ROOT.rglob('*')):
    if p.is_file() and 'results' not in p.parts:
        b = p.read_bytes()
        print(f'{p.relative_to(ROOT)}  {len(b)} bytes  sha256 {hashlib.sha256(b).hexdigest()[:16]}')

head('Manufacturing/Teams-Export_Schichtuebergabe_Drehen.txt')
b = (ROOT/'Manufacturing/Teams-Export_Schichtuebergabe_Drehen.txt').read_bytes()
print('BOM' if b.startswith(b'\xef\xbb\xbf') else 'no BOM', '| CRLF' if b'\r\n' in b else '| LF')
print(b.decode('utf-8-sig'))

import openpyxl
for rel in ['Maintenance/Wartung_DREH4_2026.xlsx', 'Planning/Auftraege_AL-2207.xlsx']:
    head(rel)
    wb = openpyxl.load_workbook(ROOT/rel)
    print('properties: creator', wb.properties.creator, '| created', wb.properties.created, '| modified', wb.properties.modified, '| title', wb.properties.title)
    for ws in wb.worksheets:
        print(f'--- sheet "{ws.title}" state={ws.sheet_state} dims={ws.dimensions} merged={list(map(str, ws.merged_cells.ranges))}')
        hid_r = [r for r, d in ws.row_dimensions.items() if d.hidden]
        hid_c = [c for c, d in ws.column_dimensions.items() if d.hidden]
        print('hidden rows', hid_r, 'hidden columns', hid_c)
        for row in ws.iter_rows():
            print(' | '.join('' if c.value is None else str(c.value) for c in row))
            for c in row:
                if c.comment: print('   COMMENT', c.coordinate, c.comment.text)

from pypdf import PdfReader
for rel in ['Purchasing/Zeugnis_H-4471_Lindkamp.pdf', 'Purchasing/Zeugnis_H-4902_Brevoort.pdf']:
    head(rel)
    r = PdfReader(str(ROOT/rel))
    print('pages', len(r.pages), 'metadata', dict(r.metadata or {}))
    for i, pg in enumerate(r.pages, 1):
        print(f'--- page {i}'); print(pg.extract_text())

import docx
head('Quality/8D-2024-017_Werkzeugkopf_Bohrungslage.docx')
d = docx.Document(str(ROOT/'Quality/8D-2024-017_Werkzeugkopf_Bohrungslage.docx'))
cp = d.core_properties
print('properties: author', cp.author, '| created', cp.created, '| modified', cp.modified, '| title', cp.title, '| comments', cp.comments)
from docx.table import Table
from docx.text.paragraph import Paragraph
for el in d.element.body.iterchildren():
    if el.tag.endswith('}p'):
        p = Paragraph(el, d); print(f'[{p.style.name}] {p.text}')
    elif el.tag.endswith('}tbl'):
        for row in Table(el, d).rows: print('  | ' + ' | '.join(c.text for c in row.cells))
for s in d.sections:
    print('HEADER:', [p.text for p in s.header.paragraphs], 'FOOTER:', [p.text for p in s.footer.paragraphs])

for rel in ['Manufacturing/Rueckmeldungen_DREH4_KW47-49.csv', 'Quality/Messwerte_AL-2207_KW47-49.csv']:
    head(rel)
    b = (ROOT/rel).read_bytes()
    print('BOM' if b.startswith(b'\xef\xbb\xbf') else 'no BOM', '| CRLF' if b'\r\n' in b else '| LF')
    try: t = b.decode('utf-8-sig'); enc='utf-8'
    except UnicodeDecodeError: t = b.decode('cp1252'); enc='cp1252'
    print('encoding', enc); print(t)
