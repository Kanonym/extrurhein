# Takes every number in the visible text of the report (and of the reply, if there is one) and looks for it among the computed figures.
# What is not found there is listed with its words around it, to be checked by eye (dates, times, part numbers, limits from the files).
import re, json, html, sys, os
S='/srv/desk/f/scratch/'; J=json.load(open(S+'20_figures.json')); F=J['figures']
ok=set()
for v in F.values():
    x=v['value']
    if isinstance(x,(int,float)):
        for d in range(0,5): ok|={f'{abs(x):,.{d}f}',f'{abs(x):.{d}f}'}
    else: ok|=set(re.findall(r'\d[\d.,:]*',str(x)))
def strip(t):
    t=re.sub(r'(?s)<style>.*?</style>','',t); t=re.sub(r'(?s)<details class="panel"><summary>Figures block.*?</details>','',t); t=re.sub(r'(?s)<title>.*?</title>','',t); t=re.sub(r'(?s)<svg.*?</svg>',' ',t); return html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',t)))
def check(name,t):
    t=re.sub(r'\b(?:WK|DH|KF|GR|ZY|SN|AZ|SV|E|S|FA|P)-?\d{3,6}(?:_\w+)?\b|26-1\d\d|\b0{6}\d{6}\b|26-9\d\d','PART',t)
    t=re.sub(r'\b\d{1,2}(?: to \d{1,2})? (?:Jan|Feb|Oct|Nov|Dec|Sept)\w*(?: 2026)?|\b(?:Mon|Tue|Wed|Thu|Fri)\w* \d{1,2} \w+|\b\d\d\.\d\d\.(?:2026)?|2026-\d\d-\d\d|\b\d{1,2}:\d\d\b|\bCNC \d|\bBAZ\d|\bDZ2\b|[Ww]eeks? \d\d(?: (?:to|and) \d\d)?|\bKW \d\d|\bT14\b|\b(?:4417|7041|7042)\b|20/21 October|\b2026\b','DATE',t)
    miss=[]
    for m in re.finditer(r'\d[\d,]*(?:\.\d+)?',t):
        n=m.group(0).rstrip(',')
        if n not in ok: miss.append((n,t[max(0,m.start()-45):m.end()+35]))
    print('\n==',name,':',len(re.findall(r'\d[\d,]*(?:\.\d+)?',t)),'numbers left after dates and part numbers;',len(miss),'not among the figures')
    for n,c in miss: print('  %-8s ...%s...'%(n,c))
check('report',strip(open('/srv/desk/f/Factory_files/results/CNC_week47_report.html',encoding='utf-8').read()))
if os.path.exists('/srv/desk/f/reply_1.md'): check('reply',open('/srv/desk/f/reply_1.md',encoding='utf-8').read())
