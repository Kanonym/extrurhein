# Checks the plant's daily report (Tagesbericht) against the sources behind it:
#   BAZ3 from the machine log (program end, clock corrected), BAZ1/DZ2 from FLS, all three also against SAP.
import csv, glob, datetime as dt, collections, openpyxl
B='/srv/desk/f/Factory_files/'
D=dt.datetime
def wk(d): return d.isocalendar()[1]
# ---- daily report
wb=openpyxl.load_workbook(B+'Factory management/Tagesbericht_Mechanik_2026.xlsx')
day=[]
for r in list(wb['Tage'].iter_rows(values_only=True))[1:]:
    f=lambda v: 0.0 if v in (None,'') else float(str(v).replace(',','.'))
    dd=r[0] if isinstance(r[0],(D,dt.date)) else D.strptime(r[0],'%d.%m.%Y'); dd=dd.date() if isinstance(dd,D) else dd
    day.append(dict(date=dd,week=int(str(r[1]).split()[1]),m=r[2],new=int(f(r[3])),nacha=int(f(r[4])),run=f(r[5]),stop=f(r[6]),note=r[7] or ''))
print('daily report rows',len(day),'types',set(type(x) for x in [r[5] for r in list(wb['Tage'].iter_rows(values_only=True))[1:]]))
wks={}
for r in list(wb['Wochen'].iter_rows(values_only=True))[1:]: wks[(int(r[0].split()[1]),r[1])]=r
print('\nweek machine | sum of days: new rework run | weekly sheet: new rework run hours')
for (w,m),r in wks.items():
    l=[x for x in day if x['week']==w and x['m']==m]
    print(w,m,'|',sum(x['new'] for x in l),sum(x['nacha'] for x in l),round(sum(x['run'] for x in l),1),'|',r[3],r[4],r[5],r[6])
# ---- BAZ3 from the log
rows=[]
for p in sorted(glob.glob(B+'IT/Machine data/BAZ3_LOG_2026_KW*.csv')):
    for r in csv.DictReader(open(p,encoding='latin1'),delimiter=';'): rows.append((D.strptime(r['ZEIT'],'%d.%m.%Y %H:%M:%S'),r['PRG'],r['ST']))
def real(t): return t-dt.timedelta(minutes=7 if t<D(2026,10,25) else 67)
ends={}; starts={}; passes=collections.defaultdict(list)
for t,p,s in rows:
    if s=='2':
        rt=real(t); starts.setdefault(p,rt); ends[p]=rt
        if not passes[p] or (rt-passes[p][-1][1]).total_seconds()>60*20 and p.endswith('_NA') and passes[p][-1][1].time()<dt.time(21,58): passes[p].append([rt,rt])
        else: passes[p][-1][1]=rt
last=real(rows[-1][0]); print('\nlast log row, real time',last)
new=collections.Counter(); na=collections.Counter(); lst=collections.defaultdict(list)
for p,l in passes.items():
    for a,b in l:
        running = (b==last)
        if running: print('still running:',p,'since',a); continue
        k=b.date(); (na if p.endswith('_NA') else new)[k]+=1; lst[k].append(p+' '+b.strftime('%H:%M'))
print('\nBAZ3 by day: daily report new/rework vs log new/rework')
bad=0
for x in day:
    if x['m']!='BAZ3': continue
    a=(x['new'],x['nacha']); b=(new[x['date']],na[x['date']])
    flag='' if a==b else '  <<<'; bad+= a!=b
    print(x['date'].strftime('%a %d.%m.'),a,b,lst[x['date']],flag)
print('days that differ:',bad)
# ---- SAP confirmations by posting week
co=[r for r in csv.DictReader(open(B+'Factory management/SAP/CO_Rueckmeldungen.csv',encoding='latin1'),delimiter=';')]
c=collections.Counter()
for r in co:
    if r['Arbeitsplatz'] in ('BAZ1','DZ2','BAZ3'):
        w=wk(D.strptime(r['Buchungsdatum'],'%d.%m.%Y')); c[(w,r['Arbeitsplatz'],'good' if r['Gutmenge']=='1,000' else 'rework')]+=1
print('\nSAP confirmations by posting week: machine new | rework   vs daily report new | rework')
for w in range(41,48):
    for m in ('BAZ1','DZ2','BAZ3'): print(w,m,c[(w,m,'good')],c[(w,m,'rework')],' vs ',wks[(w,m)][3],wks[(w,m)][4])
