# BAZ3: time inside a running program (ST=2) in which the spindle stands still, longest spans first; and run length per program
import csv, glob, datetime as dt, collections
rows=[]
for p in sorted(glob.glob('/srv/desk/f/Factory_files/IT/Machine data/BAZ3_LOG_2026_KW*.csv')):
    for r in csv.DictReader(open(p,encoding='latin1'),delimiter=';'):
        rows.append((dt.datetime.strptime(r['ZEIT'],'%d.%m.%Y %H:%M:%S'),r['PRG'],r['ST'],float(r['AI_016'].replace(',','.')),float(r['AI_017'].replace(',','.')),float(r['AI_018'].replace(',','.')),float(r['AI_022'].replace(',','.'))))
spans=[]; cur=None
for r in rows:
    if r[2]=='2' and r[3]<=0:
        if cur and (r[0]-cur[1]).total_seconds()<=60: cur[1]=r[0]; cur[3]+=1
        else: cur=[r[0],r[0],r[1],1]; spans.append(cur)
    else: cur=None
print('spindle=0 inside a program:',len(spans),'spans; distribution of length (min):',sorted(collections.Counter(s[3] for s in spans).items()))
for s in sorted(spans,key=lambda s:-s[3])[:25]: print(s[2],s[0].strftime('%a %d.%m. %H:%M'),'->',s[1].strftime('%H:%M'),s[3],'min')
tot=collections.OrderedDict(); z=collections.Counter(); first={}; last={}
for r in rows:
    if r[2]=='2': tot[r[1]]=tot.get(r[1],0)+1; first.setdefault(r[1],r[0]); last[r[1]]=r[0]; z[r[1]]+= (r[3]<=0)
print('\nminutes per program (ST=2), of which spindle at 0')
for k,v in tot.items(): print('%-13s %4d  zero %3d   %s -> %s'%(k,v,z[k],first[k].strftime('%a %d.%m. %H:%M'),last[k].strftime('%a %d.%m. %H:%M')))
