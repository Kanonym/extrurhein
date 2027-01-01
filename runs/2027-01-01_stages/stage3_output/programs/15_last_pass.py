# CNC 3, tool heads, first operation: when does the last pass (about 1,040 rpm, light load) begin, counted from program start and from its end?
import csv, glob, datetime as dt, collections, statistics as st
D=dt.datetime; rows=collections.defaultdict(list)
for p in sorted(glob.glob('/srv/desk/f/Factory_files/IT/Machine data/BAZ3_LOG_2026_KW*.csv')):
    for r in csv.DictReader(open(p,encoding='latin1'),delimiter=';'):
        if r['ST']=='2' and r['PRG'].startswith('WK') and r['PRG'].endswith('_OP20'): rows[r['PRG']].append((D.strptime(r['ZEIT'],'%d.%m.%Y %H:%M:%S'),int(r['AI_016']),float(r['AI_017'].replace(',','.'))))
res=[]
for p,l in rows.items():
    if p in ('WK4470_OP20','WK4639_OP20'): continue      # started before the log / still running
    i=len(l)-1
    while i>0 and (l[i][1]==0 or 980<=l[i][1]<=1110): i-=1
    n=len(l)-1-i; res.append((p,len(l),i+1,n,st.mean(x[2] for x in l[i+1:]) if n else 0))
has=[r for r in res if r[3]>=8]
print(len(res),'programs,',len(has),'with a last pass of this kind;','without:',[r[0] for r in res if r[3]<8])
ln=[r[3] for r in has]; stt=[r[2] for r in has]
print('length of the last pass: median %d min, %d to %d; load %.0f %%'%(st.median(ln),min(ln),max(ln),st.mean(r[4] for r in has)))
q=st.quantiles(stt,n=4); s0=rows['WK4639_OP20'][0][0]-dt.timedelta(minutes=67)
print('begins after: median %d min, middle half %d to %d'%(st.median(stt),q[0],q[2]))
print('WK-4639 started',s0.strftime('%H:%M'),'-> last pass begins about',(s0+dt.timedelta(minutes=st.median(stt))).strftime('%H:%M'),' early',(s0+dt.timedelta(minutes=q[0])).strftime('%H:%M'),' late',(s0+dt.timedelta(minutes=q[2])).strftime('%H:%M'))
print('spindle speed of WK-4639 in the last 20 minutes of the log:',[x[1] for x in rows['WK4639_OP20'][-20:]])
