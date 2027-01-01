# Reads every measuring-room protocol (PDF) into one table: 02_messprotokolle.csv
import glob, os, re, subprocess, csv
src='/srv/desk/f/Factory_files/Measuring room'
rows=[]
for p in sorted(glob.glob(src+'/*.pdf')):
    t=subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout
    def g(rx,d=''):
        m=re.search(rx,t); return m.group(1).strip() if m else d
    def val(label):
        m=re.search(label+r'.*?\s(-?\d+,\d{3})\s+(i\.O\.|n\.i\.O\.)\s*$',t,re.M); return (float(m.group(1).replace(',','.')),m.group(2)) if m else (None,'')
    x=val('Position Aufnahmebohrung X'); y=val('Position Aufnahmebohrung Y'); d=val('Durchmesser Aufnahmebohrung')
    fn=os.path.basename(p)
    suffix='NA2' if '_NA2' in fn else 'NA' if '_NA' in fn else 'first'
    rows.append(dict(file=fn,drawing=g(r'Teil / Zeichnung\s+(\S+)'),part=g(r'Benennung\s+(\S+)'),measured=g(r'Datum\s+(\d\d\.\d\d\.\d{4} \d\d:\d\d)'),
        fa=g(r'FA-Nr\.\s*(FA-\d+)'),room=g(r'Raumtemperatur\s+(\S+)'),x=x[0],x_ok=x[1],y=y[0],y_ok=y[1],dia=d[0],dia_ok=d[1],total=g(r'Gesamtbewertung:\s*(.+)'),round=suffix))
with open('/srv/desk/f/scratch/02_messprotokolle.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows),'protocols')
for r in rows: print('%-28s %-12s %-16s %-10s %5s  X %6.3f %-7s Y %6.3f %-7s D %5.3f %-7s %s %s'%(r['drawing'],r['part'],r['measured'],r['fa'],r['room'],r['x'],r['x_ok'],r['y'],r['y_ok'],r['dia'],r['dia_ok'],r['round'],r['total']))
print('not read:',[r['file'] for r in rows if None in (r['x'],r['y'],r['dia']) or not r['measured']])
