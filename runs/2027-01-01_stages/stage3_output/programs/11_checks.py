# Smaller checks: yield list against protocols, QM list and SAP; messages per week; stops against the control's archive; cooling speed; clock
import csv, glob, re, datetime as dt, collections, openpyxl, statistics as st, math
B='/srv/desk/f/Factory_files/'; D=dt.datetime
coois={'FA-'+r['Auftrag'].lstrip('0'):r for r in csv.DictReader(open(B+'Factory management/SAP/COOIS_FAUF_EXPORT.csv',encoding='latin1'),delimiter=';')}
co=list(csv.DictReader(open(B+'Factory management/SAP/CO_Rueckmeldungen.csv',encoding='latin1'),delimiter=';'))
wk=lambda d:d.isocalendar()[1]
print('1) BAZ3 first checks per week from the protocols (WK and DH, first measurement)')
m=[r for r in csv.DictReader(open('/srv/desk/f/scratch/02_messprotokolle.csv')) if r['round']=='first' and r['drawing'][:2] in ('WK','DH')]
c=collections.defaultdict(lambda:[0,0]); k=collections.defaultdict(lambda:[0,0])
for r in m:
    w=wk(D.strptime(r['measured'],'%d.%m.%Y %H:%M')); c[w][0]+=1; c[w][1]+= r['y_ok']=='i.O.' and r['x_ok']=='i.O.' and r['dia_ok']=='i.O.'
    k[(w,r['drawing'][:2])][0]+=1; k[(w,r['drawing'][:2])][1]+= r['y_ok']=='i.O.'
ws=openpyxl.load_workbook(B+'Factory management/Ausbeute_Mechanik_2026.xlsx')['Wochen']
y={(int(r[0].split()[1]),r[1]):r for r in list(ws.iter_rows(values_only=True))[1:]}
for w in range(41,48): print(w,'protocols',c[w],' plant list',y[(w,'BAZ3')][2:5],' WK',k[(w,'WK')],' DH',k[(w,'DH')])
print('\n2) QM messages since KW 41 by part type, error and machine step')
qm=openpyxl.load_workbook(B+'Quality/QM-Meldungen_2026.xlsx')['QM-Meldungen']
for r in list(qm.iter_rows(values_only=True))[1:]:
    d=D.strptime(r[1],'%d.%m.%Y') if isinstance(r[1],str) else r[1]
    if wk(d)>=41 and r[3][:2] in ('GR','AZ','KF','ZY','SN'): print(r[0],r[1],'KW',wk(d),r[3],r[4],'|',r[7])
print('\n3) SAP measuring-room confirmations for CNC 1 and CNC 2 parts this week')
for r in co:
    d=D.strptime(r['Buchungsdatum'],'%d.%m.%Y'); z=coois['FA-'+r['Auftrag'].lstrip('0')]['Zeichnung']
    if wk(d)==47 and r['Arbeitsplatz']=='MESSR' and z[:2] in ('GR','AZ','KF','ZY','SN'): print(r['Buchungsdatum'],z,r['Vorgang'],'good',r['Gutmenge'],'rework',r['Nacharbeit'])
print('\n4) BAZ1 control: fault 4417, all events, minutes inside shift time 06-22 Mon-Fri')
ev=[]; cur=None
for l in open(B+'IT/Machine data/MELDUNGEN_BAZ1_EXPORT.txt',encoding='latin1'):
    g=re.match(r'(\d{8}) (\d{6})\s+(\d+)\s+(.*)',l)
    if not g: continue
    t=D.strptime(g[1]+g[2],'%Y%m%d%H%M%S')
    if g[3]=='4417':
        if 'KOMMT' in g[4]: cur=t
        else: ev.append((cur,t)); cur=None
def inshift(a,b):
    s=0; x=a
    while x<b:
        if x.weekday()<5 and 6<=x.hour<22: s+=1
        x+=dt.timedelta(seconds=1)
    return s/60
lst=[(r[0],r[1],r[2],r[3],r[4],r[5]) for r in list(openpyxl.load_workbook(B+'Factory management/Stillstaende_Mechanik_2026.xlsx').active.iter_rows(values_only=True))[1:]]
for a,b in ev:
    onlist=[x for x in lst if x[1]=='BAZ1' and x[5]=='Störung' and x[0]==a.strftime('%d.%m.%Y')]
    print('KW',wk(a),a.strftime('%a %d.%m. %H:%M:%S'),'->',b.strftime('%a %d.%m. %H:%M:%S'),'clock %.1f min, in shift %.1f min'%((b-a).total_seconds()/60,inshift(a,b)),'on the stop list: '+str(onlist[0][2:5]) if onlist else 'not on the stop list')
print('open fault at the end of the export:',cur)
print('\n5) BAZ3 message 7041 per week and per day this week (machine PC clock minus 67 min)')
ms=[]
for l in open(B+'IT/Machine data/MELDUNGEN_BAZ3_EXPORT.txt',encoding='latin1'):
    g=re.match(r'(\d{8}) (\d{6})\s+(\d+)\s+(.*)',l)
    if g: t=D.strptime(g[1]+g[2],'%Y%m%d%H%M%S'); ms.append((t-dt.timedelta(minutes=7 if t<D(2026,10,25) else 67),g[3]))
w=collections.Counter(wk(t) for t,n in ms if n=='7041'); print('per week',dict(w)); print('first',min(t for t,n in ms if n=='7041')); print('7042 (machine stop) messages:',sum(n=='7042' for t,n in ms))
print('\n6) BAZ3 clock: program start in the log minus log-on in FLS, minutes')
runs=[r for r in csv.DictReader(open('/srv/desk/f/scratch/03_fls_runs.csv')) if r['place']=='BAZ3' and r['on']]
rows=[]
for p in sorted(glob.glob(B+'IT/Machine data/BAZ3_LOG_2026_KW*.csv')):
    for r in csv.DictReader(open(p,encoding='latin1'),delimiter=';'): rows.append((D.strptime(r['ZEIT'],'%d.%m.%Y %H:%M:%S'),r['PRG'],r['ST'],float(r['AI_018'].replace(',','.')),float(r['AI_022'].replace(',','.'))))
first={}
for t,p,s,h,f in rows:
    if s=='2': first.setdefault(p,t)
a=[];b=[]
for r in runs:
    p=r['drawing'].replace('-','')+'_OP20'; t=D.strptime(r['on'],'%Y-%m-%d %H:%M')
    if p in first and abs((first[p]-t).total_seconds())<3*3600:
        d=(first[p]-t).total_seconds()/60; (a if t<D(2026,10,25) else b).append(d)
print('until 23 Oct: n=%d median %.0f min; from 26 Oct: n=%d median %.0f min'%(len(a),st.median(a),len(b),st.median(b)))
print('\n7) BAZ3 standstill between programs since 9 Nov: how fast the head cools (degC, minutes)')
sp=[];cur=None
for t,p,s,h,f in rows:
    if s=='1' and t>D(2026,11,9):
        if cur and (t-cur[1]).total_seconds()<=60: cur[1]=t; cur[3]=h
        else: cur=[t,t,h,h]; sp.append(cur)
tau=[]
for x in sp:
    n=(x[1]-x[0]).total_seconds()/60
    if n>=14 and x[2]>27: tau.append(n/math.log((x[2]-20.5)/(x[3]-20.5))); print(x[0].strftime('%d.%m. %H:%M'),'%3.0f min  %.1f -> %.1f'%(n,x[2],x[3]),' tau %.0f min'%tau[-1])
T=st.median(tau); print('median time constant %.0f min; from 33 to 28.5 degC: %.0f min; from 32 to 28.5: %.0f min'%(T,T*math.log((33-20.5)/(28.5-20.5)),T*math.log((32-20.5)/(28.5-20.5))))
print('\n8) Longest standstills between programs on BAZ3 this week'); 
for x in sorted([x for x in sp if x[0]>D(2026,11,16)],key=lambda x:x[0]-x[1])[:4]: print(x[0].strftime('%a %d.%m. %H:%M'),'->',x[1].strftime('%H:%M'),int((x[1]-x[0]).total_seconds()/60)+1,'min (machine PC clock)')
print('\n9) Tool heads, first operation: minutes of running program')
mn=collections.Counter(p for t,p,s,h,f in rows if s=='2'); l=sorted((v,p) for p,v in mn.items() if p.startswith('WK') and p.endswith('_OP20') and p not in ('WK4470_OP20','WK4639_OP20')); v=[x[0] for x in l]
q=st.quantiles(v,n=4); print('n',len(v),'median',st.median(v),'quartiles',q,'min',l[0],'two longest',l[-2:])
print('WK-4639 started',first['WK4639_OP20']-dt.timedelta(minutes=67),' expected end at the median',first['WK4639_OP20']-dt.timedelta(minutes=67)+dt.timedelta(minutes=st.median(v)),' quartiles',[str(first['WK4639_OP20']-dt.timedelta(minutes=67)+dt.timedelta(minutes=z))[11:16] for z in (q[0],q[2])],' head now',rows[-1][3],' flow now',rows[-1][4])
