# BAZ3 machine log: shape, gaps, program runs, states. Times here are as the machine PC wrote them (not corrected).
import csv, glob, datetime as dt, collections
rows=[]
for p in sorted(glob.glob('/srv/desk/f/Factory_files/IT/Machine data/BAZ3_LOG_2026_KW*.csv')):
    for r in csv.DictReader(open(p,encoding='latin1'),delimiter=';'):
        rows.append((dt.datetime.strptime(r['ZEIT'],'%d.%m.%Y %H:%M:%S'),r['PRG'],r['ST'],*[float(r[k].replace(',','.')) if r[k] not in ('',None) else None for k in ('AI_016','AI_017','AI_018','AI_021','AI_022')],p[-8:-4]))
print(len(rows),'rows',rows[0][0],rows[-1][0]); print('states',collections.Counter(r[2] for r in rows)); print('empty values',sum(1 for r in rows if None in r[3:8]))
print('programs',len(set(r[1] for r in rows)),'examples',list(dict.fromkeys(r[1] for r in rows))[:12])
# first and last row per day, gaps
by=collections.defaultdict(list)
for r in rows: by[r[0].date()].append(r)
for d,l in by.items():
    gaps=[(a[0].strftime('%H:%M'),b[0].strftime('%H:%M'),int((b[0]-a[0]).total_seconds()/60)) for a,b in zip(l,l[1:]) if (b[0]-a[0]).total_seconds()>60]
    c=collections.Counter(r[2] for r in l)
    print(d.strftime('%a %d.%m.'),'first',l[0][0].strftime('%H:%M'),'last',l[-1][0].strftime('%H:%M'),'rows',len(l),'ST1',c['1'],'ST2',c['2'],'ST9',c['9'],'other',sum(v for k,v in c.items() if k not in '129'),'gaps',gaps)
# runs: consecutive rows with same program and ST=2
runs=[]; cur=None
for r in rows:
    key=(r[1],r[2])
    if cur and cur['key']==key and (r[0]-cur['end']).total_seconds()<=60*700 and r[0].date()==cur['end'].date(): cur['end']=r[0]; cur['n']+=1; cur['f'].append(r[7]); cur['t'].append(r[5])
    else:
        cur=dict(key=key,start=r[0],end=r[0],n=1,f=[r[7]],t=[r[5]]); runs.append(cur)
print('\nruns'); 
for c in runs: print('%-14s ST%s %s -> %s %4d min  flow %.1f  head %.1f..%.1f'%(c['key'][0],c['key'][1],c['start'].strftime('%a %d.%m. %H:%M'),c['end'].strftime('%H:%M'),c['n'],sum(c['f'])/len(c['f']),min(c['t']),max(c['t'])))
