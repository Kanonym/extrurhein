# CNC 3: parts that stayed in the machine over a night or weekend, and how long into the morning the program still ran
import json, csv, glob, datetime as dt, collections
D=dt.datetime; B='/srv/desk/f/Factory_files/'
log=[]
for p in sorted(glob.glob(B+'IT/Machine data/BAZ3_LOG_2026_KW*.csv')):
    for r in csv.DictReader(open(p,encoding='latin1'),delimiter=';'):
        if r['ST']=='2': t=D.strptime(r['ZEIT'],'%d.%m.%Y %H:%M:%S'); log.append((t-dt.timedelta(minutes=7 if t<D(2026,10,25) else 67),r['PRG'],float(r['AI_018'].replace(',','.'))))
m={(r['drawing'].replace('-',''),r['round']):r for r in csv.DictReader(open('/srv/desk/f/scratch/02_messprotokolle.csv'))}
pr=collections.defaultdict(list)
for t,p,h in log: pr[p].append((t,h))
print('program        started            finished           min in the morning  head at end   measured Y')
for p,l in pr.items():
    days=sorted({t.date() for t,h in l})
    for a,b in zip(days,days[1:]):
        x=[t for t,h in l if t.date()==a]; y=[(t,h) for t,h in l if t.date()==b]
        if y[0][0].time()<=dt.time(6,1) and x[-1].time()>=dt.time(21,58) and b>dt.date(2026,10,29):
            r=m.get((p[:6],'first' if p.endswith('OP20') else 'NA')); print('%-13s %s  %s  %3d  %.1f  %s %s'%(p,x[0].strftime('%a %d %b %H:%M'),y[-1][0].strftime('%a %d %b %H:%M'),len(y),y[-1][1],r['y'] if r else '-',r['y_ok'] if r else ''))
