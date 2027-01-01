# First look. It counts the two protocols with swapped digits as matched; the report holds them out until they are approved (see 20_figures.py), so its counts are one lower.
# Joins every BAZ3 measurement with the machine log: head temperature and cooling flow at the end of the program that made the bore
import csv, glob, datetime as dt, collections, statistics as st, math
B='/srv/desk/f/Factory_files/'; D=dt.datetime
rows=[]
for p in sorted(glob.glob(B+'IT/Machine data/BAZ3_LOG_2026_KW*.csv')):
    for r in csv.DictReader(open(p,encoding='latin1'),delimiter=';'): rows.append((D.strptime(r['ZEIT'],'%d.%m.%Y %H:%M:%S'),r['PRG'],r['ST'],float(r['AI_018'].replace(',','.')),float(r['AI_022'].replace(',','.'))))
def real(t): return t-dt.timedelta(minutes=7 if t<D(2026,10,25) else 67)
# passes: one list of rows per program pass; a second rework of the same part is a new pass
prog=collections.defaultdict(list)
for t,p,s,h,f in rows:
    if s!='2': continue
    rt=real(t); l=prog[p]
    newpass = not l or (p.endswith('_NA') and (rt-l[-1][-1][0]).total_seconds()>1200 and l[-1][-1][0].time()<dt.time(21,58))
    if newpass: l.append([])
    l[-1].append((rt,h,f))
mess=[r for r in csv.DictReader(open('/srv/desk/f/scratch/02_messprotokolle.csv')) if not r['drawing'].startswith('KF')]
fix={'DH-3364':'DH-3346','WK-4682':'WK-4628'}   # digits swapped on the protocol; same part by FA number (204590) and by FLS time (FA-205451, 13.11. 13:49)
out=[]
for m in mess:
    z=fix.get(m['drawing'],m['drawing']); key=z.replace('-','')+('_OP20' if m['round']=='first' else '_NA')
    l=prog.get(key)
    if not l: print('no log for',m['drawing'],m['measured']); continue
    p=l[0] if m['round'] in ('first','NA') else l[1]
    end=p[-1][0]; tail=[x for x in p if (end-x[0]).total_seconds()<600]
    out.append(dict(part=z,round=m['round'],measured=D.strptime(m['measured'],'%d.%m.%Y %H:%M'),end=end,y=float(m['y']),x=float(m['x']),ok=m['y_ok']=='i.O.',head=st.mean(a[1] for a in tail),flow=st.mean(a[2] for a in tail),kind=z[:2],minutes=len(p)))
out.sort(key=lambda r:r['end'])
with open('/srv/desk/f/scratch/08_y_vs_head_temp.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['part','round','program_end_real_time','measured','y_mm','x_mm','ok','head_degC_last10min','flow_l_min','program_minutes'])
    for r in out: w.writerow([r['part'],r['round'],r['end'],r['measured'],r['y'],r['x'],r['ok'],round(r['head'],2),round(r['flow'],2),r['minutes']])
print(len(out),'BAZ3 measurements joined, incl. the 2 protocols with swapped digits that the report holds out')
S=D(2026,10,29,12,20)   # end of the cooling service, real time
def corr(a,b):
    ma,mb=st.mean(a),st.mean(b); return sum((i-ma)*(j-mb) for i,j in zip(a,b))/math.sqrt(sum((i-ma)**2 for i in a)*sum((j-mb)**2 for j in b))
def line(a,b):
    ma,mb=st.mean(a),st.mean(b); k=sum((i-ma)*(j-mb) for i,j in zip(a,b))/sum((i-ma)**2 for i in a); c=mb-k*ma; s=math.sqrt(sum((j-(c+k*i))**2 for i,j in zip(a,b))/(len(a)-2)); return k,c,s
bef=[r for r in out if r['end']<S]; aft=[r for r in out if r['end']>=S]
for n,l in (('before service',bef),('after service',aft)):
    h=[r['head'] for r in l]; y=[r['y'] for r in l]; x=[r['x'] for r in l]; fl=[r['flow'] for r in l]
    print(n,len(l),'parts; head %.1f..%.1f mean %.1f; flow %.1f..%.1f; Y mean %.4f sd %.4f max %.3f; X mean %.4f sd %.4f; corr(Y,head) %.2f corr(X,head) %.2f; line k,c,s'%(min(h),max(h),st.mean(h),min(fl),max(fl),st.mean(y),st.stdev(y),max(y),st.mean(x),st.stdev(x),corr(y,h),corr(x,h)),[round(v,4) for v in line(h,y)])
print('\nafter the service, sorted by head temperature')
for r in sorted(aft,key=lambda r:r['head']): print('%-8s %-5s end %s head %.1f flow %.1f  Y %6.3f  %s'%(r['part'],r['round'],r['end'].strftime('%a %d.%m. %H:%M'),r['head'],r['flow'],r['y'],'ok' if r['ok'] else 'NOT OK'))
print('\npass rate by head temperature, after the service')
for lo,hi in ((0,27),(27,28),(28,29),(29,30),(30,31),(31,40)):
    l=[r for r in aft if lo<=r['head']<hi]; print('%2d to <%2d degC: %2d parts, %2d ok, %2d not ok'%(lo,hi,len(l),sum(r['ok'] for r in l),sum(not r['ok'] for r in l)))
for cut in (28.5,29,29.5,30):
    a=[r for r in aft if r['head']<cut]; b=[r for r in aft if r['head']>=cut]; print('cut %.1f: below %d/%d ok, at or above %d/%d ok'%(cut,sum(r['ok'] for r in a),len(a),sum(r['ok'] for r in b),len(b)))
nov=[r for r in aft if r['end']>=D(2026,11,9)]
print('\nsince 9 Nov: below 29: %d/%d ok; 29 and more: %d/%d ok'%(sum(r['ok'] for r in nov if r['head']<29),sum(r['head']<29 for r in nov),sum(r['ok'] for r in nov if r['head']>=29),sum(r['head']>=29 for r in nov)))
print('before the service, hottest head at the end of a program: %.1f'%max(r['head'] for r in bef))
