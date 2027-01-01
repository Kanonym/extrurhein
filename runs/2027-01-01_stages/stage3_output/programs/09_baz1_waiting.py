# CNC 1 (BAZ1): was there work waiting while the machine had no job? Uses the FLS bookings of the step before BAZ1.
import csv, datetime as dt, collections
B='/srv/desk/f/Factory_files/'; D=dt.datetime
bk=[dict(t=D.strptime(r['Buchung'],'%d.%m.%Y %H:%M'),fa=r['FA-Nr'],bez=r['Bezeichnung'],pl=r['Platz'],art=r['Art'],term=r['Terminal']) for r in csv.DictReader(open(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',encoding='latin1'),delimiter=';')]
co=collections.defaultdict(dict)
for r in csv.DictReader(open(B+'Factory management/SAP/CO_Rueckmeldungen.csv',encoding='latin1'),delimiter=';'): co['FA-'+r['Auftrag'].lstrip('0')][(r['Vorgang'],r['Arbeitsplatz'])]=D.strptime(r['Buchungsdatum'],'%d.%m.%Y')
coois={'FA-'+r['Auftrag'].lstrip('0'):r for r in csv.DictReader(open(B+'Factory management/SAP/COOIS_FAUF_EXPORT.csv',encoding='latin1'),delimiter=';')}
# BAZ1 occupancy; the log-on of the next job closes a job that was logged off late; T09 is the BAZ3 terminal -> not BAZ1
b1=[b for b in bk if b['pl']=='BAZ1' and b['term']=='T07']
on=[(b['t'],b['fa'],b['bez']) for b in b1 if b['art']=='AN']; off={b['fa']:b['t'] for b in b1 if b['art']=='AB'}
runs=[]
for i,(t,fa,bez) in enumerate(on):
    e=off.get(fa); nxt=on[i+1][0] if i+1<len(on) else None
    if e is None: e=nxt if nxt and (nxt-t).total_seconds()<3600*16 else None
    if e and nxt and nxt<e: e=nxt
    runs.append([t,e,fa,bez,coois[fa]['Zeichnung']])
prev={'Grundrahmen':'ROBSW','Abzugsrahmen':'ROBSW','Kopfflansch':'WE'}
def ready(fa,bez):
    p=prev[bez]; l=[b['t'] for b in bk if b['fa']==fa and b['pl']==p and b['art']=='AB']
    return min(l) if l else None
print('job, ready after step before, on BAZ1, off, waited h (clock)')
R=[]
for t,e,fa,bez,z in runs:
    r=ready(fa,bez); R.append((r,t,e,fa,z)); print('%-8s %-9s ready %s  on %s  off %s  waited %s'%(fa[3:],z,r.strftime('%a %d.%m. %H:%M') if r else '   ?           ',t.strftime('%a %d.%m. %H:%M'),e.strftime('%a %d.%m. %H:%M') if e else '(open)          ',round((t-r).total_seconds()/3600,1) if r else '?'))
# idle spans inside shift time 06-22 Mon-Fri, this week
def shift_minutes(a,b):
    n=0; x=a
    while x<b:
        if x.weekday()<5 and 6<=x.hour<22: n+=1
        x+=dt.timedelta(minutes=1)
    return n
print('\nthis week, minutes without a job and jobs that were ready in that span')
W0=D(2026,11,16,6); W1=D(2026,11,20,14)
prevend=max([e for r,t,e,fa,z in R if e and e<=W0] or [W0]); cur=W0
tot=0
for r,t,e,fa,z in [x for x in R if x[1]>=D(2026,11,13) and (x[2] is None or x[2]>W0)]:   # two log-offs are missing in Oct/early Nov, they do not touch this week
    if t>cur:
        m=shift_minutes(cur,min(t,W1)); tot+=m
        w=[(zz,rr.strftime('%a %H:%M')) for rr,tt,ee,ff,zz in R if rr and rr<t and tt>=t]
        print(cur.strftime('%a %d.%m. %H:%M'),'->',t.strftime('%a %d.%m. %H:%M'),m,'min without a job; ready and waiting at the end of the span:',w)
    cur=e or W1
print('minutes without a job this week',tot,'=',round(tot/60,1),'h; with a job',round(72-tot/60,1),'h')
# late bookings at other places that still wait now
on1={fa for _,fa,_ in on}
print('\nready for BAZ1 but never logged on there:',[(b['fa'],coois[b['fa']]['Zeichnung'],b['t'].strftime('%a %d.%m. %H:%M')) for b in bk if b['art']=='AB' and b['bez'] in prev and b['pl']==prev[b['bez']] and b['fa'] not in on1 and ('0050','BAZ1') not in co[b['fa']] and ('0020','BAZ1') not in co[b['fa']]])
