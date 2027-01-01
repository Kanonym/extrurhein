# Searches every file in the folder for a price, an hourly rate, a cost or a penalty.
import glob, re, email, openpyxl, subprocess
from email import policy
B='/srv/desk/e/Factory_files/'; pat=re.compile(r'EUR|€|Euro\b|Stundensatz|Maschinenstundensatz|Kostensatz|Kosten|Preis|Wert\b|Tarif|Ausschuss|P(ö|oe)nale|Vertragsstrafe|Verzug',re.I)
for f in sorted(glob.glob(B+'**/*',recursive=True)):
    import os
    if os.path.isdir(f) or '/results/' in f: continue
    if f.endswith('.xlsx'): txt='\n'.join(f'{ws.title}!{c.coordinate}: {c.value}' for ws in openpyxl.load_workbook(f,data_only=True) for r in ws.iter_rows() for c in r if c.value is not None)
    elif f.endswith('.pdf'): txt=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout
    elif f.endswith('.eml'): txt=email.message_from_bytes(open(f,'rb').read(),policy=policy.default).get_content()
    else: txt=open(f,encoding='latin1').read()
    h=[l for l in txt.splitlines() if pat.search(l)]
    print(f.replace(B,''), '->', len(h), h[:4])
