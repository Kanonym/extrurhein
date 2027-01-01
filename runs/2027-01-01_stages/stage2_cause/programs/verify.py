"""Second, independent computation of the headline figures: plain csv module, no code shared with the other programs. Joins by drawing number, never by time."""
import csv, glob, statistics as st
from datetime import datetime as DT, timedelta as TD
B='/srv/desk/b/Factory_files/'
num=lambda s: float(s.replace(',','.'))
log=[]
for f in sorted(glob.glob(B+'IT/Machine data/BAZ3_LOG_*.csv')):
    with open(f,encoding='latin1',newline='') as h:
        for r in csv.DictReader(h,delimiter=';'):
            t=DT.strptime(r['ZEIT'],'%d.%m.%Y %H:%M:%S'); log.append((t,r['PRG'],int(r['ST']),num(r['AI_018']),num(r['AI_022']),num(r['AI_021'])))
runs=[];prev=None
for x in log:
    if x[1]!=prev: cur=[]; runs.append((x[1],cur)); prev=x[1]
    cur.append(x)
runs=[r for r in runs if r[0]]
dr={}
with open(B+'Factory management/SAP/COOIS_FAUF_EXPORT.csv',encoding='latin1',newline='') as h:
    for r in csv.DictReader(h,delimiter=';'): dr[r['Auftrag']]=r['Zeichnung'].replace('-','')
res={}
with open(B+'Factory management/SAP/CO_Rueckmeldungen.csv',encoding='latin1',newline='') as h:
    for r in csv.DictReader(h,delimiter=';'):
        if r['Arbeitsplatz']=='MESSR' and r['Auftrag'] in dr: res[(dr[r['Auftrag']],r['Vorgang'])]='ok' if num(r['Gutmenge'])>0 else 'bad'
seen={}; out=[]
for p,rows in runs:
    z,op=p.split('_'); seen[p]=seen.get(p,0)+1
    k='0030' if op=='OP20' else '003%d'%seen[p]
    out.append((p,seen[p],rows[0][0],rows[-1][0],st.mean(r[3] for r in rows[-30:]),res.get((z,k),'open')))
d=[o for o in out if o[5]!='open']
hot=[o for o in d if o[4]>=30]; cool=[o for o in d if o[4]<30]
print('runs',len(out),'with result',len(d),' hot bad/all',sum(o[5]=='bad' for o in hot),len(hot),' cool bad/all',sum(o[5]=='bad' for o in cool),len(cool))
svc=[x for x in log if x[2]==9]; a,b=svc[0][0],svc[-1][0]; print('service in raw log time',a,b,len(svc),'min')
bef=[x[4] for x in log if a-TD(hours=4)<=x[0]<a and x[0].date()==a.date()]; aft=[x[4] for x in log if b<x[0]<=b+TD(hours=3,minutes=40)]
print('flow before %.2f after %.2f, last day median %.2f'%(st.mean(bef),st.mean(aft),st.median(x[4] for x in log if x[0].date()==log[-1][0].date())))
print('highest run before the service %.2f'%max(o[4] for o in d if o[3]<a), ' highest since %.2f'%max(o[4] for o in out if o[2]>b))
print('exceptions (hot and passed):',[(o[0],round(o[4],1)) for o in hot if o[5]=='ok'])
print('above 31.5:',sum(o[5]=='bad' for o in d if o[4]>=31.5),'bad of',sum(1 for o in d if o[4]>=31.5))
