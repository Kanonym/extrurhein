# All figures for the week-47 report, computed once from the files in Factory_files. Writes 20_figures.json and 20_figures.csv.
# Needs 02_messprotokolle.csv (made by 02_messprotokolle.py). Nothing in the plant's folders is changed.
import csv, glob, re, json, math, datetime as dt, collections, statistics as st, openpyxl, numpy as np
B='/srv/desk/f/Factory_files/'; S='/srv/desk/f/scratch/'; D=dt.datetime
NOW=D(2026,11,20,14,0); W0=D(2026,11,16,6,0); WEEK=47; WEEKS=list(range(41,48)); M=['BAZ1','DZ2','BAZ3']; CNC={'BAZ1':'CNC 1','DZ2':'CNC 2','BAZ3':'CNC 3'}
F=collections.OrderedDict()
def add(i,label,v,unit='',period='week 47 to Fri 14:00',src='',filt=''):
    assert i not in F, i
    if isinstance(v,(float,np.floating)): v=round(float(v),4)
    if isinstance(v,np.integer): v=int(v)
    F[i]=dict(figure=label,value=v,unit=unit,period=period,source=src,filter=filt); return v
def xl(p,sheet=None):
    wb=openpyxl.load_workbook(B+p,data_only=True); ws=wb[sheet] if sheet else wb.active; return list(ws.iter_rows(values_only=True))
num=lambda v:0.0 if v in (None,'') else float(str(v).replace(',','.'))
wk=lambda d:d.isocalendar()[1]
pd=lambda s:D.strptime(s,'%d.%m.%Y')
TB='Factory management/Tagesbericht_Mechanik_2026.xlsx'; AU='Factory management/Ausbeute_Mechanik_2026.xlsx'; SL='Factory management/Stillstaende_Mechanik_2026.xlsx'
# ------------------------------------------------------------------ window
add('hours_elapsed','Shift hours of the week so far',72,'h',src=TB+' [Regeln]',filt='16 h a day, Mon-Thu 4 x 16 + Fri 06:00-14:00')
add('hours_week','Shift hours of a full week',80,'h','full week',TB+' [Regeln]','5 days x 16 h')
share=72/80; add('share','Share of the week done',share*100,'%',src='computed',filt='72 / 80'); add('shifts_done','Shifts done',9,'of 10',src=TB+' [Regeln]',filt='two shifts a day, Friday late shift still to come')
# ------------------------------------------------------------------ daily and weekly report
days=[dict(d=pd(r[0]),w=int(r[1].split()[1]),m=r[2],new=int(num(r[3])),na=int(num(r[4])),run=num(r[5]),stop=num(r[6]),note=r[7] or '') for r in xl(TB,'Tage')[1:]]
weekly={(int(r[0].split()[1]),r[1]):dict(plan=int(num(r[2])),new=int(num(r[3])),na=int(num(r[4])),run=num(r[5]),hours=num(r[6])) for r in xl(TB,'Wochen')[1:]}
for (w,m),r in weekly.items():
    l=[x for x in days if x['w']==w and x['m']==m]; assert sum(x['new'] for x in l)==r['new'] and sum(x['na'] for x in l)==r['na'] and abs(sum(x['run'] for x in l)-r['run'])<0.15,(w,m)
plan={m:weekly[(47,m)]['plan'] for m in M}
# ------------------------------------------------------------------ machine log CNC 3
log=[]
for p in sorted(glob.glob(B+'IT/Machine data/BAZ3_LOG_2026_KW*.csv')):
    for r in csv.DictReader(open(p,encoding='latin1'),delimiter=';'): log.append((D.strptime(r['ZEIT'],'%d.%m.%Y %H:%M:%S'),r['PRG'],r['ST'],float(r['AI_018'].replace(',','.')),float(r['AI_022'].replace(',','.'))))
CH=D(2026,10,25); real=lambda t:t-dt.timedelta(minutes=7 if t<CH else 67)
log=[(real(t),p,s,h,f) for t,p,s,h,f in log]
prog=collections.defaultdict(list)       # program -> passes -> rows
for r in log:
    if r[2]!='2': continue
    l=prog[r[1]]
    if not l or (r[1].endswith('_NA') and (r[0]-l[-1][-1][0]).total_seconds()>1200 and l[-1][-1][0].time()<dt.time(21,58)): l.append([])
    l[-1].append(r)
last=log[-1]
done=[]                                    # finished passes: part, kind, end
for p,l in prog.items():
    for x in l:
        if x[-1][0]==last[0]: running=(p,x); continue
        done.append(dict(part=p[:2]+'-'+p[2:6],na=p.endswith('_NA'),start=x[0][0],end=x[-1][0],n=len(x)))
# ------------------------------------------------------------------ FLS runs CNC 1 and CNC 2 (the next log-on ends a job that was logged off late)
bk=[dict(t=D.strptime(r['Buchung'],'%d.%m.%Y %H:%M'),fa=r['FA-Nr'],bez=r['Bezeichnung'],pl=r['Platz'],art=r['Art'],term=r['Terminal']) for r in csv.DictReader(open(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',encoding='latin1'),delimiter=';')]
coois={'FA-'+r['Auftrag'].lstrip('0'):r for r in csv.DictReader(open(B+'Factory management/SAP/COOIS_FAUF_EXPORT.csv',encoding='latin1'),delimiter=';')}
def fruns(pl,term):
    l=[b for b in bk if b['pl']==pl and b['term']==term]; on=[b for b in l if b['art']=='AN']; off={b['fa']:b['t'] for b in l if b['art']=='AB'}; out=[]
    for fa in off:
        if fa not in [b['fa'] for b in on]: out.append(dict(part=coois[fa]['Zeichnung'],start=None,end=min(off[fa],on[0]['t']),fa=fa))
    for i,b in enumerate(on):
        nxt=on[i+1]['t'] if i+1<len(on) else None; e=off.get(b['fa'])
        late=e is None or (nxt and nxt<e)
        e=min([x for x in (e,nxt) if x],default=None)
        out.append(dict(part=coois[b['fa']]['Zeichnung'],start=b['t'],end=e,fa=b['fa'],late=late))
    return out
R1=fruns('BAZ1','T07'); R2=fruns('DZ2','T08')
for r in R1:                                # log-off missing and the next job came a day later: take the time from the daily report (run hours of that day)
    if r['part']=='AZ-2111': r['end']=D(2026,10,5,18,36)
    if r['part']=='KF-2157': r['end']=D(2026,11,4,15,28)
FR=dict(BAZ1=[r for r in R1 if r['end'] and r['end']<=NOW and r['part']!=R1[-1]['part']],DZ2=[r for r in R2 if r['end'] and r['end']<=NOW and r['part']!=R2[-1]['part']],BAZ3=[r for r in done if not r['na']])
for m in M:
    for w in WEEKS:
        n=sum(wk(r['end'])==w for r in FR[m]); assert n==weekly[(w,m)]['new'],(m,w,n,weekly[(w,m)]['new'])      # every weekly count is reproduced from the bookings or the log
SRCO='daily report, checked against '; CHK={'BAZ1':'FLS','DZ2':'FLS','BAZ3':'CNC 3 log'}
# ------------------------------------------------------------------ output
for m in M:
    c=CNC[m].replace(' ','').lower()
    add(c+'_plan_week',CNC[m]+' plan, full week',plan[m],'new parts','full week',TB+' [Regeln]','Soll Neuteile je Woche, Grobplan')
    add(c+'_plan_todate',CNC[m]+' plan to Friday 14:00',plan[m]*share,'new parts',src='computed',filt='weekly plan x 72 / 80')
    add(c+'_new',CNC[m]+' new parts finished',weekly[(47,m)]['new'],'parts',src=TB+' [Wochen, Tage]; '+CHK[m],filt='finished = program ended, part unclamped; not yet known to be good')
    add(c+'_diff',CNC[m]+' new parts against plan to date',weekly[(47,m)]['new']-plan[m]*share,'parts',src='computed')
    full=[weekly[(w,m)]['new'] for w in range(41,47)]
    add(c+'_avg_full',CNC[m]+' new parts, average full week',st.mean(full),'parts','weeks 41-46',TB+' [Wochen]',str(full)); add(c+'_range','range '+CNC[m],'%d to %d'%(min(full),max(full)),'parts','weeks 41-46',TB+' [Wochen]')
    same=[sum(wk(r['end'])==w and r['end']<=D.combine((W0+dt.timedelta(days=4-7*(47-w))).date(),dt.time(14,0)) for r in FR[m]) for w in range(41,47)]
    add(c+'_same_window',CNC[m]+' new parts by Friday 14:00, average',st.mean(same),'parts','weeks 41-46',CHK[m],'parts finished Mon 06:00 to Fri 14:00 in each week: '+str(same))
    for w in WEEKS: add('%s_new_w%d'%(c,w),'%s new parts finished'%CNC[m],weekly[(w,m)]['new'],'parts','week %d'%w,TB+' [Wochen]')
    for w in WEEKS: add('%s_run_w%d'%(c,w),'%s hours with a job logged on'%CNC[m],weekly[(w,m)]['run'],'h','week %d'%w,TB+' [Wochen]','Laufzeit: set-up and faults are inside, maintenance is not')
for w in (46,47): add('cnc3_rework_w%d'%w,'CNC 3 reworks finished',weekly[(w,'BAZ3')]['na'],'reworks','week %d'%w,TB+' [Wochen]; CNC 3 log')
for w in range(41,46): assert weekly[(w,'BAZ3')]['na']==0
add('rework_total','CNC 3 reworks finished since 9 Nov',weekly[(46,'BAZ3')]['na']+weekly[(47,'BAZ3')]['na'],'reworks','weeks 46-47',TB+' [Wochen]'); add('rework_before','CNC 3 reworks, weeks 41-45',0,'reworks','weeks 41-45',TB+' [Wochen]')
# ------------------------------------------------------------------ yield
au={(int(r[0].split()[1]),r[1]):(int(num(r[2])),int(num(r[3])),int(num(r[4]))) for r in xl(AU,'Wochen')[1:]}
def y(l): a=sum(au[k][0] for k in l); g=sum(au[k][1] for k in l); return a,g,100*g/a
for m in M:
    c=CNC[m].replace(' ','').lower()
    for w in WEEKS:
        a,g,b=au[(w,m)]; assert a==g+b; add('%s_first_w%d'%(c,w),'%s first checks'%CNC[m],a,'parts','week %d'%w,AU+' [Wochen]'); add('%s_good_w%d'%(c,w),'%s right first time'%CNC[m],g,'parts','week %d'%w,AU+' [Wochen]'); add('%s_fpy_w%d'%(c,w),'%s first-pass yield'%CNC[m],100*g/a,'%','week %d'%w,'computed','right first time / first checks')
    a,g,p=y([(w,m) for w in range(41,46)]); add(c+'_first_41_45',CNC[m]+' first checks',a,'parts','weeks 41-45',AU); add(c+'_good_41_45',CNC[m]+' right first time',g,'parts','weeks 41-45',AU); add(c+'_fpy_41_45',CNC[m]+' first-pass yield',p,'%','weeks 41-45','computed')
add('fpy_target','Target first-pass yield',97,'%','2026',AU+' [Regeln]')
mess=list(csv.DictReader(open(S+'02_messprotokolle.csv'))); fix={'DH-3364':'DH-3346','WK-4682':'WK-4628'}
for r in mess: r['z']=fix.get(r['drawing'],r['drawing']); r['t']=D.strptime(r['measured'],'%d.%m.%Y %H:%M'); r['yy']=float(r['y']); r['xx']=float(r['x']); r['ok']=all(r[k]=='i.O.' for k in ('x_ok','y_ok','dia_ok')); assert r['ok']==r['total'].startswith('i.O.')
b3=[r for r in mess if r['z'][:2] in ('WK','DH')]
for w in WEEKS:
    l=[r for r in b3 if r['round']=='first' and wk(r['t'])==w]; assert (len(l),sum(r['ok'] for r in l))==au[(w,'BAZ3')][:2],w       # plant list = protocols
for k,n in (('WK','tool heads'),('DH','mandrel holders')):
    for w in (46,47):
        l=[r for r in b3 if r['round']=='first' and wk(r['t'])==w and r['z'][:2]==k]; add('cnc3_%s_first_w%d'%(k,w),'CNC 3 first checks, '+n,len(l),'parts','week %d'%w,'Measuring room protocols'); add('cnc3_%s_good_w%d'%(k,w),'CNC 3 right first time, '+n,sum(r['ok'] for r in l),'parts','week %d'%w,'Measuring room protocols',', '.join(r['z']+(' ok' if r['ok'] else ' not ok') for r in l))
bad=[r for r in b3 if not r['ok']]; add('fails_all','Failed measurements since 9 Nov (first checks and reworks)',len(bad),'measurements','weeks 46-47','Measuring room protocols'); add('fails_y_only','of these, only the bore position in Y was out',sum(r['y_ok']!='i.O.' and r['x_ok']=='i.O.' and r['dia_ok']=='i.O.' for r in bad),'measurements','weeks 46-47','Measuring room protocols'); add('fails_y_positive','of these, always to the plus side',sum(r['yy']>0 for r in bad),'measurements','weeks 46-47','Measuring room protocols')
kf=[r for r in mess if r['z'].startswith('KF') and wk(r['t'])==47]; add('kf_w47','CNC 1 flanges with the same bore tolerance, measured on the same machine',len(kf),'parts',src='Measuring room protocols',filt='KF, week 47'); add('kf_ok_w47','of these in tolerance',sum(r['ok'] for r in kf),'parts',src='Measuring room protocols'); add('kf_maxy_w47','largest Y deviation of these',max(abs(r['yy']) for r in kf),'mm',src='Measuring room protocols'); add('tol','Bore position tolerance, X and Y',0.025,'mm','drawing','Engineering/Messplan_*.pdf')
# fate of this week's new parts on CNC 3
nw=[r['part'] for r in done if not r['na'] and r['end']>=W0]; fate={}
for p in nw:
    l=sorted([r for r in b3 if r['z']==p],key=lambda r:r['t']); nap=[d for d in done if d['part']==p and d['na']]
    if not l: fate[p]='first measurement running'
    elif l[0]['ok']: fate[p]='good first time'
    elif l[-1]['ok']: fate[p]='good after rework'
    elif len(nap)>len(l)-1: fate[p]='reworked, to be measured this afternoon'
    else: fate[p]='blocked'
fc=collections.Counter(fate.values()); print('fate of the new parts of this week',fate)
for k,i in (('good first time','fate_first'),('good after rework','fate_rework'),('blocked','fate_blocked'),('reworked, to be measured this afternoon','fate_re'),('first measurement running','fate_open')): add(i,'CNC 3, new parts of this week: '+k,fc[k],'parts',src='Measuring room protocols; CNC 3 log',filt=', '.join(p for p,v in fate.items() if v==k))
add('fate_good_now','CNC 3, new parts of this week that are good by now',fc['good first time']+fc['good after rework'],'parts',src='computed'); add('fate_wait','CNC 3, new parts of this week still to be measured',fc['reworked, to be measured this afternoon']+fc['first measurement running'],'parts',src='computed')
# ------------------------------------------------------------------ stops
sl=[dict(d=pd(r[0]),m=r[1],a=r[2],b=r[3],min=int(r[4]),why=r[5],txt=r[6]) for r in xl(SL)[1:]]
for m in M:
    c=CNC[m].replace(' ','').lower()
    for w in WEEKS:
        l=[s for s in sl if s['m']==m and s['why']=='Störung' and wk(s['d'])==w]; add('%s_stops_w%d'%(c,w),'%s unplanned stops'%CNC[m],len(l),'stops','week %d'%w,SL,'Grund = Störung'); add('%s_stopmin_w%d'%(c,w),'%s unplanned stop minutes'%CNC[m],sum(s['min'] for s in l),'min','week %d'%w,SL,'Grund = Störung')
add('planned_stops','Planned maintenance stops since 5 Oct',sum(s['why']=='Wartung' for s in sl),'stops','weeks 41-47',SL,', '.join('%s %s %d min'%(CNC[s['m']],s['d'].strftime('%d.%m.'),s['min']) for s in sl if s['why']=='Wartung'))
add('cnc1_fault_n','CNC 1 clamping stops since 5 Nov',sum(s['m']=='BAZ1' and s['why']=='Störung' for s in sl),'stops','5-20 Nov',SL); add('cnc1_fault_min','CNC 1 clamping stop minutes since 5 Nov',sum(s['min'] for s in sl if s['m']=='BAZ1' and s['why']=='Störung'),'min','5-20 Nov',SL)
ev=[];cur=None
for l in open(B+'IT/Machine data/MELDUNGEN_BAZ1_EXPORT.txt',encoding='latin1'):
    g=re.match(r'(\d{8}) (\d{6})\s+4417\s+(.*)',l)
    if g:
        t=D.strptime(g[1]+g[2],'%Y%m%d%H%M%S')
        if 'KOMMT' in g[3]: cur=t
        else: ev.append((cur,t)); cur=None
def inshift(a,b): return sum(1 for i in range(int((b-a).total_seconds())) if (x:=a+dt.timedelta(seconds=i)).weekday()<5 and 6<=x.hour<22)/60
MB='IT/Machine data/MELDUNGEN_BAZ1_EXPORT.txt'
octo=[(a,b) for a,b in ev if a.month==10]; nov=[(a,b) for a,b in ev if a.month==11]; short=[inshift(a,b) for a,b in octo if inshift(a,b)<15]
add('f4417_oct','CNC 1 fault 4417 in October',len(octo),'events','5-30 Oct',MB); add('f4417_oct_short','of these gone in under three minutes',sum(x<3 for x in short),'events','5-30 Oct',MB,'longest %.1f min'%max(short)); add('f4417_oct_short_avg','average length of the short ones',st.mean(short),'min','5-30 Oct',MB)
lo=[(a,b) for a,b in octo if inshift(a,b)>=15]; assert len(lo)==1; lo0=lo[0]; add('f4417_night','CNC 1 fault over the night of 20/21 Oct, minutes inside the shifts',inshift(*lo[0]),'min','20-21 Oct',MB,'%s to %s; not on the stop list'%(lo[0][0].strftime('%d.%m. %H:%M'),lo[0][1].strftime('%d.%m. %H:%M')))
add('f4417_nov','CNC 1 fault 4417 in November',len(nov),'events','5-19 Nov',MB); add('f4417_nov_avg','average length in November',st.mean(inshift(a,b) for a,b in nov),'min','5-19 Nov',MB,'%.0f to %.0f min'%(min(inshift(a,b) for a,b in nov),max(inshift(a,b) for a,b in nov))); add('f4417_w47','CNC 1 fault this week by the control',inshift(*nov[-1]),'min',src=MB,filt='19.11. 08:12 to 09:41; the stop list says 85 min')
gap=[];x0=None
for a,b in zip(log,log[1:]):
    pass
idle=[];c0=None
for r in [r for r in log if r[0]>=W0]:
    if r[2]=='1':
        if c0 and (r[0]-c0[1]).total_seconds()<=60: c0[1]=r[0]
        else: c0=[r[0],r[0]]; idle.append(c0)
add('cnc3_longest_gap','CNC 3 longest standstill between two programs this week',max(int((b-a).total_seconds()/60)+1 for a,b in idle),'min',src='CNC 3 log',filt='state 1; Wed 18 Nov, change of part and shift')
add('cnc3_prog_h','CNC 3 hours with a program running this week',sum(r[2]=='2' and r[0]>=W0 for r in log)/60,'h',src='CNC 3 log',filt='state 2')
# ------------------------------------------------------------------ CNC 1 without a job
w1=sorted([r for r in R1 if r['start'] and r['start']>=D(2026,11,13)],key=lambda r:r['start']); cur=W0; emp=[]
for r in w1:
    if (r['end'] or NOW)<=W0: continue
    if r['start']>cur: emp.append((cur,r['start']))
    cur=r['end'] if r['part']!=R1[-1]['part'] else NOW
e_h=[inshift(a,b)/60 for a,b in emp]; add('cnc1_empty_h','CNC 1 hours without a job this week',sum(e_h),'h',src='FLS bookings BAZ1',filt='shift time without a logged-on job'); add('cnc1_empty_first_h','CNC 1 empty from Monday 06:00 to Tuesday 18:06',e_h[0],'h',src='FLS bookings BAZ1',filt='no part was ready from the step before'); print('CNC 1 empty',[(a.strftime('%a %H:%M'),b.strftime('%a %H:%M'),round(h,1)) for (a,b),h in zip(emp,e_h)])
# ------------------------------------------------------------------ rates and costs
rate={r[0]:num(r[1]) for r in xl('Finance/Maschinenstundensaetze_2026_Mechanik.xlsx')[1:]}; RS='Finance/Maschinenstundensaetze_2026_Mechanik.xlsx (released by Finance, 12 Jan 2026)'
std={r['Teil']:num(r['Standardkosten']) for r in csv.DictReader(open(B+'Finance/Standardkosten_Mechanik_2026.csv',encoding='latin1'),delimiter=';')}; SC='Finance/Standardkosten_Mechanik_2026.csv'
for m in ('BAZ1','DZ2','BAZ3','MESSR'): add('rate_'+m,'Hourly rate '+CNC.get(m,'measuring room'),rate[m],'EUR/h','2026',RS)
bush=std['Buchse fuer Nacharbeit']; add('bush','Bush for a rework',bush,'EUR','2026',SC); add('std_head','Standard cost of a tool head',std['Werkzeugkopf'],'EUR','2026',SC); add('std_rework_min','Standard time of a bore rework on CNC 3, with set-up',140,'min','2026',TB+' [Regeln]')
rw1=140/60*rate['BAZ3']+bush; add('rework_each','Cost of one rework, machine and bush',rw1,'EUR','2026','computed','140 min x 165 EUR/h + 38 EUR')
rem=collections.defaultdict(list)          # re-measuring: FLS log-on to protocol time
for r in mess:
    if r['round']=='first': continue
    on=[b['t'] for b in bk if b['pl']=='MESSR' and b['art']=='AN' and coois[b['fa']]['Zeichnung']==r['z'] and b['t']<r['t']]; rem[wk(r['t'])].append((r['t']-max(on)).total_seconds()/60)
tot={}
for w in range(41,48):
    na=weekly[(w,'BAZ3')]['na']; a=na*140/60*rate['BAZ3']; b=na*bush; c=sum(rem[w])/60*rate['MESSR']; s=sum(x['min']/60*rate[x['m']] for x in sl if x['why']=='Störung' and wk(x['d'])==w); tot[w]=a+b+c+s
    for i,l,v in (('rework','rework on CNC 3, machine time',a),('bush','bushes',b),('remeasure','measuring again',c),('stop','unplanned stops on CNC 1',s),('total','direct cost of rework and stops',a+b+c+s)): add('cost_%s_w%d'%(i,w),l,v,'EUR','week %d'%w,'computed','rates and standard times of Finance and the plant rules')
add('cost_cnc3_w47','direct cost of rework on CNC 3',tot[47]-F['cost_stop_w47']['value'],'EUR',src='computed'); add('cost_cnc3_w46','direct cost of rework on CNC 3',tot[46]-F['cost_stop_w46']['value'],'EUR','week 46','computed')
add('remeasure_n_w47','Measurements repeated after rework',len(rem[47]),'measurements',src='Measuring room protocols'); add('remeasure_h_w47','Hours for these',sum(rem[47])/60,'h',src='FLS log-on to protocol time')
add('rework_h_w47','CNC 3 hours for rework this week, standard time',weekly[(47,'BAZ3')]['na']*140/60,'h',src='computed',filt='9 x 140 min'); add('rework_share_w47','Share of CNC 3 shift hours used for rework',weekly[(47,'BAZ3')]['na']*140/60/72*100,'%',src='computed'); add('rework_h_total','CNC 3 hours for rework since 9 Nov, standard time',F['rework_total']['value']*140/60,'h','weeks 46-47','computed')
nalog=sum(r[2]=='2' and r[1].endswith('_NA') and r[0]>=W0 for r in log)/60; add('rework_h_log_w47','CNC 3 hours with a rework program running this week',nalog,'h',src='CNC 3 log',filt='without set-up')
bl=[r for r in xl('Factory management/Ausbeute_Mechanik_2026.xlsx','Nacharbeit und Sperre BAZ3')[1:]]; blocked=[r for r in bl if str(r[7]).startswith('gesperrt')]; add('blocked_n','Blocked tool heads today',len(blocked),'parts','Fri 20 Nov 14:00',AU+' [Nacharbeit und Sperre BAZ3]',', '.join(r[2] for r in blocked)); add('blocked_eur','Blocked tool heads at standard cost',len(blocked)*std['Werkzeugkopf'],'EUR','Fri 20 Nov 14:00','computed','exposure if they are scrapped, not a booked loss')
assert sum(int(r[6]) for r in bl)==F['rework_total']['value']
add('exposure_total','Direct cost this week plus blocked heads',tot[47]+len(blocked)*std['Werkzeugkopf'],'EUR',src='computed'); add('cost_two_weeks','Direct cost of rework and stops, weeks 46 and 47',tot[46]+tot[47],'EUR','weeks 46-47','computed')
# ------------------------------------------------------------------ cooling and bore position on CNC 3
SV=D(2026,10,29,10,10); SE=D(2026,10,29,12,20)
add('flow_before','CNC 3 cooling flow, mean 5 to 28 Oct',st.mean(r[4] for r in log if r[0]<D(2026,10,29)),'l/min','5-28 Oct','CNC 3 log, AI_022'); add('flow_before_day','CNC 3 cooling flow on 29 Oct before the service',st.mean(r[4] for r in log if D(2026,10,29)<=r[0]<SV),'l/min','29 Oct','CNC 3 log, AI_022'); add('flow_after_day','CNC 3 cooling flow on 29 Oct after the service',st.mean(r[4] for r in log if SE<r[0]<D(2026,10,29,16)),'l/min','29 Oct','CNC 3 log, AI_022')
add('flow_now','CNC 3 cooling flow today',st.mean(r[4] for r in log if r[0]>=D(2026,11,20)),'l/min','Fri 20 Nov','CNC 3 log, AI_022'); add('flow_9nov','CNC 3 cooling flow on 9 Nov',st.mean(r[4] for r in log if r[0].date()==dt.date(2026,11,9)),'l/min','9 Nov','CNC 3 log, AI_022')
MAN='Maintenance/BAZ3_Betriebsanleitung_Kap5-7_Auszug.pdf, chapter 7'
add('flow_full','Flow for full compensation accuracy','20 to 24','l/min','manual',MAN); add('flow_min','Smallest flow for the compensation',16,'l/min','manual',MAN,'message 7041 below it'); add('flow_stop','Flow at which the machine stops',8,'l/min','manual',MAN,'message 7042'); add('filter_should','Filter element in the manual',25,'µm','manual',MAN); add('filter_drawn','Filter element drawn from stock on the day of the service',10,'µm','29 Oct','Logistics/MB51_Materialbelege.csv','FLT-4711-10, document 4900318598, cost centre 4410')
ms=[]
for l in open(B+'IT/Machine data/MELDUNGEN_BAZ3_EXPORT.txt',encoding='latin1'):
    g=re.match(r'(\d{8}) (\d{6})\s+(\d+)',l)
    if g: ms.append((real(D.strptime(g[1]+g[2],'%Y%m%d%H%M%S')),g[3]))
add('m7041_w47','CNC 3 message "cooling flow low" (7041)',sum(n=='7041' and wk(t)==47 for t,n in ms),'messages',src='MELDUNGEN_BAZ3_EXPORT.txt'); add('m7041_all','the same since 2 Nov',sum(n=='7041' for t,n in ms),'messages','2-20 Nov','MELDUNGEN_BAZ3_EXPORT.txt'); add('m7041_before','the same before 2 Nov',sum(n=='7041' and t<D(2026,11,2) for t,n in ms),'messages','5 Oct-1 Nov','MELDUNGEN_BAZ3_EXPORT.txt')
J=[]
for r in b3:
    if r['drawing'] in fix: continue      # digits swapped on the protocol: held out until approved
    l=prog.get(r['z'].replace('-','')+('_OP20' if r['round']=='first' else '_NA'))
    if not l: continue
    p=l[1] if r['round']=='NA2' else l[0]; e=p[-1][0]; t=[x for x in p if (e-x[0]).total_seconds()<600]; J.append(dict(part=r['z'],round=r['round'],end=e,head=st.mean(x[3] for x in t),flow=st.mean(x[4] for x in t),y=r['yy'],x=r['xx'],ok=r['ok'],t=r['t']))
J.sort(key=lambda r:r['end']); aft=[r for r in J if r['end']>SE]; bef=[r for r in J if r['end']<SV]
def corr(a,b): return float(np.corrcoef(a,b)[0,1])
add('join_after','Measurements after the service that could be matched to the log',len(aft),'measurements','29 Oct-20 Nov','protocols joined with CNC 3 log'); add('join_before','Measurements before the service matched to the log',len(bef),'measurements','5-28 Oct','protocols joined with CNC 3 log')
for c,i in ((29,'29'),(30,'30')):
    lo=[r for r in aft if r['head']<c]; hi=[r for r in aft if r['head']>=c]; add('cool_n_'+i,'finished with the spindle head below %d degC'%c,len(lo),'measurements','29 Oct-20 Nov','protocols joined with CNC 3 log','mean of the last 10 min of the program'); add('cool_ok_'+i,'of these in tolerance',sum(r['ok'] for r in lo),'measurements','29 Oct-20 Nov','protocols joined with CNC 3 log'); add('hot_n_'+i,'finished at %d degC or more'%c,len(hi),'measurements','29 Oct-20 Nov','protocols joined with CNC 3 log'); add('hot_bad_'+i,'of these out of tolerance',sum(not r['ok'] for r in hi),'measurements','29 Oct-20 Nov','protocols joined with CNC 3 log')
n9=[r for r in aft if r['end']>=D(2026,11,9)]; add('cool_n_29_nov9','the same since 9 Nov, below 29 degC',sum(r['head']<29 for r in n9),'measurements','9-20 Nov','protocols joined with CNC 3 log'); add('cool_ok_29_nov9','of these in tolerance',sum(r['head']<29 and r['ok'] for r in n9),'measurements','9-20 Nov','protocols joined with CNC 3 log')
add('head_max_before','Warmest spindle head at the end of a program before the service',max(r['head'] for r in bef),'degC','5-28 Oct','CNC 3 log, AI_018'); add('corr_y','Correlation head temperature / Y deviation after the service',corr([r['head'] for r in aft],[r['y'] for r in aft]),'','29 Oct-20 Nov','computed'); add('corr_x','Correlation head temperature / X deviation after the service',corr([r['head'] for r in aft],[r['x'] for r in aft]),'','29 Oct-20 Nov','computed'); add('corr_y_before','Correlation head temperature / Y deviation before the service',corr([r['head'] for r in bef],[r['y'] for r in bef]),'','5-28 Oct','computed')
add('y_before','Mean Y deviation before the service',st.mean(r['y'] for r in bef),'mm','5-28 Oct','Measuring room protocols'); w45=[r for r in J if wk(r['t'])==45]; add('y_w45','Mean Y deviation in week 45, when all parts still passed',st.mean(r['y'] for r in w45),'mm','week 45','Measuring room protocols')
k,c=np.polyfit([r['head'] for r in aft],[r['y'] for r in aft],1); sd=math.sqrt(sum((r['y']-(k*r['head']+c))**2 for r in aft)/(len(aft)-2)); add('y_per_deg','Y deviation per degree of head temperature',k,'mm/degC','29 Oct-20 Nov','computed'); add('y_sd','scatter around that line',sd,'mm','29 Oct-20 Nov','computed')
Phi=lambda z:0.5*(1+math.erf(z/math.sqrt(2)))
for p,i in (('WK4488_NA','wk4488'),('DH3370_OP20','dh3370')):
    x=prog[p][0]; e=x[-1][0]; h=st.mean(a[3] for a in x if (e-a[0]).total_seconds()<600); add(i+'_head','Spindle head at the end of '+p,h,'degC','Fri 20 Nov','CNC 3 log',e.strftime('%H:%M')); add(i+'_pred','Y deviation to expect from that',k*h+c,'mm','Fri 20 Nov','computed from the line above'); add(i+'_p','Chance to pass by that line',100*Phi((0.0255-(k*h+c))/sd),'%','Fri 20 Nov','computed')
add('head_now','CNC 3 spindle head now',last[3],'degC','Fri 20 Nov 14:00','CNC 3 log, last row'); add('run_start','WK-4639 started',running[1][0][0].strftime('%H:%M'),'','Fri 20 Nov','CNC 3 log, clock corrected')
mn=[d['n'] for d in done if d['part'].startswith('WK') and not d['na'] and d['part']!='WK-4470']; q=st.quantiles(mn,n=4); add('head_min_median','Tool head, first operation, minutes of running program',st.median(mn),'min','weeks 41-47','CNC 3 log','middle half %.0f to %.0f min, n = %d'%(q[0],q[2],len(mn))); add('run_end','WK-4639 should end about',(running[1][0][0]+dt.timedelta(minutes=st.median(mn))).strftime('%H:%M'),'','Fri 20 Nov','computed','start + median run time'); add('run_end_early','WK-4639 earliest likely end',(running[1][0][0]+dt.timedelta(minutes=q[0])).strftime('%H:%M'),'','Fri 20 Nov','computed','start + lower quartile'); add('wk4631_h','WK-4631 on Monday, hours of running program',[d for d in done if d['part']=='WK-4631' and not d['na']][0]['n']/60,'h','Mon 16 Nov','CNC 3 log')
cd=[];c0=None
for r in log:
    if r[2]=='1' and r[0]>D(2026,11,9):
        if c0 and (r[0]-c0[1]).total_seconds()<=60: c0[1]=r[0]; c0[3]=r[3]
        else: c0=[r[0],r[0],r[3],r[3]]; cd.append(c0)
tau=st.median([((b-a).total_seconds()/60)/math.log((h0-20.5)/(h1-20.5)) for a,b,h0,h1 in cd if (b-a).total_seconds()>=840 and h0>27]); add('cool_min','Standstill needed to cool the head from 33 to 28.5 degC',tau*math.log((33-20.5)/(28.5-20.5)),'min','9-20 Nov','computed from CNC 3 log','from the pauses between programs')

add('held_out','Protocols with swapped digits, held out of the temperature comparison',sum(r['drawing'] in fix for r in b3),'protocols','5 Oct-20 Nov','Measuring room',', '.join('%s for %s'%(a,b) for a,b in fix.items()))
hot=[r for r in n9 if r['head']>=29]; add('hot_n_29_nov9','finished at 29 degC or more since 9 Nov',len(hot),'measurements','9-20 Nov','protocols joined with CNC 3 log'); add('hot_bad_29_nov9','of these out of tolerance',sum(not r['ok'] for r in hot),'measurements','9-20 Nov','protocols joined with CNC 3 log')
for nme,i,t in (('early shift','early',lambda r:r['end'].hour<14),('late shift','late',lambda r:r['end'].hour>=14)):
    l=[r for r in hot if t(r)]; add('hot_n_'+i,'since 9 Nov at 29 degC or more, finished in the '+nme,len(l),'measurements','9-20 Nov','protocols joined with CNC 3 log'); add('hot_bad_'+i,'of these out of tolerance, '+nme,sum(not r['ok'] for r in l),'measurements','9-20 Nov','protocols joined with CNC 3 log')
low=[r for r in log if r[0]>SE]; roll=[(low[i][0],st.mean(x[4] for x in low[i-59:i+1])) for i in range(59,len(low))]; t16=[t for t,v in roll if v<16][0]; add('flow_below16','Flow fell below 16 l/min for good',t16.strftime('%a %d %b %H:%M'),'','Nov','CNC 3 log','first hour with a mean below 16 l/min'); add('h_to_16','Shift hours from the service to that point',inshift(SE,t16)/60,'h','29 Oct-2 Nov','computed')
add('first_bad','First part out of tolerance',min(r['t'] for r in bad).strftime('%a %d %b %H:%M'),'','Nov','Measuring room protocols','WK-4623, Y 0.026')
add('cost_night_oct','The stop of 20/21 Oct that is missing on the list, priced',inshift(*lo0)/60*rate['BAZ1'],'EUR','20-21 Oct','computed')
add('std_h_113','Standard hours for WK-4492, DH-3372, DH-3373 (line 26-113)',(330+260+260)/60,'h','line 26-113',TB+' [Regeln]','330 + 260 + 260 min')
add('late_shift_left','Late shift left on CNC 3 after WK-4639',(D(2026,11,20,22)-(running[1][0][0]+dt.timedelta(minutes=st.median(mn)))).total_seconds()/3600,'h','Fri 20 Nov','computed')
add('near_limit','Passed measurements since 9 Nov at 0.022 mm or more',sum(r['ok'] and r['yy']>=0.022 for r in b3 if r['t']>=D(2026,11,9)),'measurements','9-20 Nov','Measuring room protocols',', '.join('%s %.3f'%(r['z'],r['yy']) for r in b3 if r['t']>=D(2026,11,9) and r['ok'] and r['yy']>=0.022))
add('ok_since9','Passed measurements since 9 Nov on CNC 3 parts',sum(r['ok'] for r in b3 if r['t']>=D(2026,11,9)),'measurements','9-20 Nov','Measuring room protocols')
add('l111_late','Working days since the planned start of pre-assembly of 26-111 (12 Nov)',int(np.busday_count(dt.date(2026,11,12),dt.date(2026,11,20))),'working days','line 26-111','computed')
add('sap_blocked','SAP: blocked heads still open','FA-205432 due 27 Nov, FA-204762 due 12 Nov, FA-205489 due 8 Dec','','','SAP COOIS, Eckendtermin')
T_=dict(WK=330,DH=260)

# parts that stayed in the machine over a night or weekend after the service, by minutes of program left in the morning
ON=[]
for p,l in prog.items():
    for x in l:
        ds=sorted({r[0].date() for r in x})
        for a,b in zip(ds,ds[1:]):
            mor=[r for r in x if r[0].date()==b]; eve=[r for r in x if r[0].date()==a]
            if b>dt.date(2026,10,29) and mor[0][0].time()<=dt.time(6,1) and eve[-1][0].time()>=dt.time(21,58):
                q=[r for r in J if r['part']==p[:2]+'-'+p[2:6] and r['end']==x[-1][0]]
                if q: ON.append((p,len(mor),q[0]['y'],q[0]['ok']))
s3=[o for o in ON if o[1]<180]; l3=[o for o in ON if o[1]>=180]
add('night_n','CNC 3 parts left in the machine overnight and finished within three hours next morning',len(s3),'parts','30 Oct-20 Nov','CNC 3 log, protocols',', '.join('%s %d min %.3f'%o[:3] for o in s3)); add('night_ok','of these in tolerance',sum(o[3] for o in s3),'parts','30 Oct-20 Nov','CNC 3 log, protocols'); add('night_maxy','largest Y deviation of these',max(abs(o[2]) for o in s3),'mm','30 Oct-20 Nov','Measuring room protocols'); add('night_long_n','parts that still ran for more than three hours next morning',len(l3),'parts','30 Oct-20 Nov','CNC 3 log, protocols',', '.join('%s %d min %.3f'%o[:3] for o in l3)); add('night_long_bad','of these out of tolerance',sum(not o[3] for o in l3),'parts','30 Oct-20 Nov','CNC 3 log, protocols')
w30=[r for r in mess if r['z']=='WK-4630' and r['round']=='NA'][0]; add('wk4630_y','WK-4630 after its rework, finished Mon 16 Nov 07:20',w30['yy'],'mm','Mon 16 Nov','20261116_WK-4630_NA.pdf')
for m in M:
    c=CNC[m].replace(' ','').lower(); add(c+'_same_w46',CNC[m]+' new parts by Friday 14:00, week 46',sum(wk(r['end'])==46 and r['end']<=D(2026,11,13,14) for r in FR[m]),'parts','week 46 to Fri 14:00',CHK[m])
for t,i in (('Jahreswartung Kühlaggregat','service'),('Dichtsatz Spannzylinder','seals')):
    l=[s for s in sl if s['txt']==t]; add('stops_'+i+'_n','Planned stops: '+t,len(l),'stops','5 Oct-20 Nov',SL); add('stops_'+i+'_min','Planned stop minutes: '+t,sum(s['min'] for s in l),'min','5 Oct-20 Nov',SL)
add('rework_as_parts','New parts CNC 3 could have made in the rework hours',F['rework_h_w47']['value']/(sum(T_[r['part'][:2]] for r in FR['BAZ3'] if wk(r['end'])==47)/60/10),'parts',src='computed',filt='21.0 h / mean standard hours of this week\'s new parts')
add('cnc3_tonight','CNC 3 new parts by tonight at best',weekly[(47,'BAZ3')]['new']+1,'parts','week 47, full',src='computed',filt='WK-4639 on the machine')

g5=[(a[0],b[0]) for a,b in zip(log,log[1:]) if a[0].date()==b[0].date() and (b[0]-a[0]).total_seconds()>60]; assert len(g5)==1; add('log_gap','Gap in the CNC 3 machine log',int((g5[0][1]-g5[0][0]).total_seconds()/60),'min','5 Nov','CNC 3 log','%s to %s; the machine PC hung, DH-3361 was running'%(g5[0][0].strftime('%H:%M'),g5[0][1].strftime('%H:%M')))
add('hardness','Hardness of batch S-2611, supplier','296 to 309','HB','16 Nov','Purchasing/20261116_AW_Charge_S-2611.eml','12 pieces; allowed 280 to 325'); add('hardness_spec','Hardness allowed','280 to 325','HB','','the same mail'); add('cool_to','Spindle temperature used for the cooling time','33 to 28.5','degC','','assumption'); add('near_limit_from','Passed but close: from','0.022','mm','','assumption')
add('failed_first','CNC 3 parts that failed the first check',au[(47,'BAZ3')][2],'parts',src=AU+' [Wochen]')

# the last pass of a tool head (about 1,040 rpm, light load): when it begins
spd=collections.defaultdict(list)
for p in sorted(glob.glob(B+'IT/Machine data/BAZ3_LOG_2026_KW*.csv')):
    for r in csv.DictReader(open(p,encoding='latin1'),delimiter=';'):
        if r['ST']=='2' and r['PRG'].startswith('WK') and r['PRG'].endswith('_OP20'): spd[r['PRG']].append(int(r['AI_016']))
beg=[]
for p,l in spd.items():
    if p in ('WK4470_OP20','WK4639_OP20'): continue
    i=len(l)-1
    while i>0 and (l[i]==0 or 980<=l[i]<=1110): i-=1
    if len(l)-1-i>=8: beg.append(i+1)
r5=lambda t:(t+dt.timedelta(minutes=2.5)-dt.timedelta(minutes=(t.minute+2.5)%5)).replace(second=0).strftime('%H:%M')
q1=st.quantiles(beg,n=4); t0=running[1][0][0]; add('last_pass','Last pass of WK-4639 should begin about',r5(t0+dt.timedelta(minutes=st.median(beg))),'','Fri 20 Nov','computed from CNC 3 log','start 10:58 + median of %d tool heads, %d min; rounded to 5 min'%(len(beg),st.median(beg))); add('last_pass_early','the same, early case',r5(t0+dt.timedelta(minutes=q1[0])),'','Fri 20 Nov','computed from CNC 3 log','start + lower quartile %d min; rounded to 5 min'%q1[0]); add('run_end_r','WK-4639 should end about, rounded',r5(t0+dt.timedelta(minutes=st.median(mn))),'','Fri 20 Nov','computed','start + median run time')
# ------------------------------------------------------------------ batches
batch={'FA-'+r['Auftrag/Kostenstelle'].lstrip('0'):r['Charge'] for r in csv.DictReader(open(B+'Logistics/MB51_Materialbelege.csv',encoding='latin1'),delimiter=';') if r['BwA']=='261'}
z2fa={v['Zeichnung']:k for k,v in coois.items()}
for ch in ('S-2588','S-2611'):
    l=[r for r in b3 if r['round']=='first' and r['t']>=D(2026,11,9) and batch.get(z2fa[r['z']])==ch]; i=ch.replace('-','').lower(); add(i+'_n','First checks since 9 Nov, batch '+ch,len(l),'parts','9-20 Nov','protocols, MB51'); add(i+'_bad','of these out of tolerance',sum(not r['ok'] for r in l),'parts','9-20 Nov','protocols, MB51')
# ------------------------------------------------------------------ lines
e=collections.defaultdict(dict)
for b in bk:
    if b['fa'].startswith('FA-2089'): e[b['fa']][(b['pl'],b['art'])]=b['t']
bd=lambda a,b:int(np.busday_count(a.date(),b.date())); L=[]
for fa in sorted(e):
    x=e[fa]
    if ('VORM','AN') in x and ('PROBE','AN') in x: L.append(('26-1'+fa[-2:],bd(x[('VORM','AN')],x[('PROBE','AN')]),bd(x[('VORM','AN')],x[('VERS','AB')]) if ('VERS','AB') in x else None))
print('lines',L); a=[x[1] for x in L]; s=[x[2] for x in L if x[2]]; FL='FLS bookings VORM, PROBE, VERS'
add('line_trial_min','Working days from pre-assembly start to trial run, shortest',min(a),'working days','last %d lines'%len(L),FL,str(L)); add('line_trial_max','the same, longest',max(a),'working days','last %d lines'%len(L),FL); add('line_ship_min','Working days from pre-assembly start to shipped, shortest',min(s),'working days','last %d lines'%len(s),FL); add('line_ship_max','the same, longest',max(s),'working days','last %d lines'%len(s),FL); add('line_n','Lines this rests on',len(L),'lines','Oct-Nov',FL)
mon=dt.date(2026,11,23); add('l111_days','Working days from Mon 23 Nov to the trial run planned for 3 Dec',int(np.busday_count(mon,dt.date(2026,12,3))),'working days','line 26-111','computed'); add('l111_days_ship','Working days from Mon 23 Nov to the promised shipping on 10 Dec',int(np.busday_count(mon,dt.date(2026,12,10))),'working days','line 26-111','computed'); add('l111_trial_first','Earliest trial run on past pace with a start on Mon 23 Nov',str(np.busday_offset(mon,min(a))),'','line 26-111','computed'); add('l111_trial_last','Latest on past pace',str(np.busday_offset(mon,max(a))),'','line 26-111','computed'); add('l111_ship_first','Earliest shipping on past pace',str(np.busday_offset(mon,min(s))),'','line 26-111','computed'); add('l112_days','Working days from Mon 23 Nov to the trial run planned for 9 Dec',int(np.busday_count(mon,dt.date(2026,12,9))),'working days','line 26-112','computed')
pv=[bd(x[('VORM','AN')],x[('VORM','AB')]) for x in e.values() if ('VORM','AN') in x and ('VORM','AB') in x]; add('preassembly_days','Pre-assembly of one line','%d to %d'%(min(pv),max(pv)),'working days','last %d lines'%len(pv),FL); lastv=max(t for x in e.values() for kk,t in x.items() if kk==('VORM','AB')); add('preassembly_empty','Pre-assembly has had no line since',lastv.strftime('%d %b %H:%M'),'','Nov',FL)
# ------------------------------------------------------------------ OEE by the plant's own standard times
T=dict(GR=430,AZ=330,KF=300,ZY=980,SN=1150,WK=330,DH=260)
for m in M:
    c=CNC[m].replace(' ','').lower()
    for w in WEEKS+['41_45']:
        ww=range(41,46) if w=='41_45' else [w]; H=sum(weekly[(x,m)]['hours'] for x in ww); run=sum(weekly[(x,m)]['run'] for x in ww)-sum(s['min'] for s in sl if s['m']==m and s['why']=='Störung' and wk(s['d']) in ww)/60; stdh=sum(T[r['part'][:2]] for r in FR[m] if wk(r['end']) in ww)/60; Q=y([(x,m) for x in ww])[2]/100; A=run/H; P=stdh/run; per='weeks 41-45' if w=='41_45' else 'week %d'%w
        for i,l,v in (('a','availability',A),('p','performance',P),('q','quality (first pass)',Q),('oee','OEE',A*P*Q)): add('%s_%s_w%s'%(c,i,w),'%s %s'%(CNC[m],l),100*v,'%',per,'computed','A = (hours with a job - reported stops) / shift hours; P = standard hours of new parts / those hours; Q = right first time / first checks')
add('oee_target','Target OEE',65,'%','2026',TB+' [Regeln]')
# ------------------------------------------------------------------ data problems
miss=[(b['pl'],b['fa']) for b in bk if b['pl'] in M and b['art']=='AN' and not any(x['pl']==b['pl'] and x['fa']==b['fa'] and x['art']=='AB' and x['t']>b['t'] for x in bk) and b['t']<D(2026,11,20,6)]; add('fls_no_logoff','Jobs on the three machines without a log-off in FLS',len(miss),'jobs','5 Oct-19 Nov','FLS bookings',', '.join('%s %s'%m for m in miss))
late=[b for b in bk if b['pl'] in M and b['art']=='AB' and b['t'].hour==21 and b['t'].minute>=38]; add('fls_bulk','Log-offs between 21:38 and 21:59 on the three machines',len(late),'bookings','5 Oct-19 Nov','FLS bookings','many are booked at the end of the shift, not when the job ended'); add('fls_logoffs','Log-offs on the three machines',sum(b['pl'] in M and b['art']=='AB' for b in bk),'bookings','5 Oct-20 Nov','FLS bookings')
add('prot_n','Measuring protocols read',len(mess),'protocols','5 Oct-20 Nov','Measuring room'); add('prot_no_fa','of these without an order number',sum(not r['fa'] for r in mess),'protocols','5 Oct-20 Nov','Measuring room')
co=list(csv.DictReader(open(B+'Factory management/SAP/CO_Rueckmeldungen.csv',encoding='latin1'),delimiter=';'))
for m in M: add('sap_new_w47_'+m,'SAP confirmations of new parts '+CNC[m],sum(r['Arbeitsplatz']==m and r['Gutmenge']=='1,000' and wk(pd(r['Buchungsdatum']))==47 for r in co),'parts','posted in week 47','SAP CO_Rueckmeldungen')
add('sap_na_w47','SAP confirmations of reworks CNC 3',sum(r['Arbeitsplatz']=='BAZ3' and r['Nacharbeit']=='1,000' and wk(pd(r['Buchungsdatum']))==47 for r in co),'reworks','posted in week 47','SAP CO_Rueckmeldungen')
add('clock','CNC 3 machine PC runs ahead since the change to winter time',67,'min','since 26 Oct','CNC 3 log against FLS and the stop list','7 min before the change')
# ------------------------------------------------------------------ data for tables and charts
out=dict(figures=F,daily=[dict(d=x['d'].strftime('%Y-%m-%d'),**{k:x[k] for k in ('w','m','new','na','run','stop','note')}) for x in days],
 flow=[dict(d=str(d),v=round(st.mean(r[4] for r in log if r[0].date()==d and not (SV<=r[0]<=SE)),2)) for d in sorted({r[0].date() for r in log})],
 scatter=[dict(part=r['part'],round=r['round'],end=r['end'].strftime('%d %b %H:%M'),head=round(r['head'],2),y=r['y'],ok=r['ok'],after=r['end']>SE) for r in J],
 stops=[dict(d=s['d'].strftime('%d %b'),w=wk(s['d']),m=CNC[s['m']],a=s['a'],b=s['b'],min=s['min'],why=s['why'],txt=s['txt']) for s in sl],
 f4417=[dict(a=a.strftime('%a %d %b %H:%M'),b=b.strftime('%a %d %b %H:%M'),min=round(inshift(a,b),1)) for a,b in ev],
 rework=[[('' if v is None else str(v)) for v in r] for r in bl],fate=fate,lines=L,
 parts47={m:[(r['part'],r['end'].strftime('%a %H:%M')) for r in sorted(FR[m],key=lambda r:r['end']) if r['end']>=W0] for m in M})
json.dump(out,open(S+'20_figures.json','w'),indent=1,ensure_ascii=False,default=str)
with open(S+'20_figures.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['id','figure','value','unit','period','source','filter'])
    for i,v in F.items(): w.writerow([i]+[v[k] for k in ('figure','value','unit','period','source','filter')])
print(len(F),'figures')
for i,v in F.items():
    if not re.search(r'_w4[1-5]$',i): print('%-22s %-78s %s %s [%s] %s'%(i,v['figure'],v['value'],v['unit'],v['period'],v['filter'][:110]))
