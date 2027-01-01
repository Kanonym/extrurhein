# How long earlier lines took from the start of pre-assembly (VORM) to the trial run (PROBE) and to shipping (VERS), in working days
import csv, datetime as dt, collections, numpy as np
B='/srv/desk/f/Factory_files/'; D=dt.datetime
bk=[r for r in csv.DictReader(open(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',encoding='latin1'),delimiter=';') if r['FA-Nr'].startswith('FA-2089')]
e=collections.defaultdict(dict)
for r in bk: e[r['FA-Nr']][(r['Platz'],r['Art'])]=D.strptime(r['Buchung'],'%d.%m.%Y %H:%M')
def wd(a,b): return int(np.busday_count(a.date(),b.date()))
name=lambda fa:'26-1'+fa[-2:]
print('line: pre-assembly start, trial start, shipped | working days start->trial, start->shipped')
res=[]
for fa in sorted(e):
    x=e[fa]; a=x.get(('VORM','AN')); p=x.get(('PROBE','AN')); v=x.get(('VERS','AB'))
    f=lambda t:t.strftime('%a %d.%m.') if t else '-'
    print(name(fa),f(a),f(p),f(v),'|',wd(a,p) if a and p else '-',wd(a,v) if a and v else '-','| pre-assembly',f(a),'to',f(x.get(('VORM','AB'))),' final assembly',f(x.get(('ENDM','AN'))),'to',f(x.get(('ENDM','AB'))))
    if a and p: res.append((name(fa),wd(a,p),wd(a,v) if v else None))
print(res)
mn,mx=min(r[1] for r in res),max(r[1] for r in res); s=[r[2] for r in res if r[2]]
mon=dt.date(2026,11,23)
print('start->trial min..max',mn,mx,' start->shipped min..max',min(s),max(s))
print('from Mon 23 Nov: trial',np.busday_offset(mon,mn),'..',np.busday_offset(mon,mx),' shipped',np.busday_offset(mon,min(s)),'..',np.busday_offset(mon,max(s)))
print('working days 23 Nov -> 3 Dec (26-111 trial):',np.busday_count(mon,dt.date(2026,12,3)),' -> 10 Dec (promised shipping):',np.busday_count(mon,dt.date(2026,12,10)))
print('working days 23 Nov -> 9 Dec (26-112 trial):',np.busday_count(mon,dt.date(2026,12,9)),' -> 16 Dec (promised shipping):',np.busday_count(mon,dt.date(2026,12,16)))
print('plan 26-111: assembly start 12 Nov -> trial 3 Dec =',np.busday_count(dt.date(2026,11,12),dt.date(2026,12,3)),'working days; plan 26-112: 18 Nov -> 9 Dec =',np.busday_count(dt.date(2026,11,18),dt.date(2026,12,9)))
last=max(t for x in e.values() for k,t in x.items() if k==('VORM','AB')); print('pre-assembly place empty since',last,'=',wd(last,D(2026,11,20)),'working days')
