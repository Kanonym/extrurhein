# What the programs on BAZ3 do, by spindle speed: where does the final bore pass sit?
import csv, glob, datetime as dt, itertools, collections
B='/srv/desk/f/Factory_files/IT/Machine data/'
rows=[]
for p in sorted(glob.glob(B+'BAZ3_LOG_2026_KW*.csv')):
    for r in csv.DictReader(open(p,encoding='latin1'),delimiter=';'): rows.append((dt.datetime.strptime(r['ZEIT'],'%d.%m.%Y %H:%M:%S'),r['PRG'],r['ST'],int(r['AI_016']),float(r['AI_017'].replace(',','.')),float(r['AI_018'].replace(',','.')),float(r['AI_022'].replace(',','.'))))
prog=collections.OrderedDict()
for r in rows:
    if r[2]=='2': prog.setdefault(r[1],[]).append(r)
def phases(l):
    out=[]; cur=None
    for i,r in enumerate(l):
        if r[3]==0: continue
        if cur and abs(r[3]-cur[0])<=40: cur[2]=i; cur[3].append(r[4])
        else: cur=[r[3],i,i,[r[4]]]; out.append(cur)
    return [(a,b,c,round(sum(d)/len(d))) for a,b,c,d in out]
for name in ['WK4569_OP20','DH3439_OP20','WK4634_OP20','WK4631_OP20','WK4631_NA','WK4634_NA','DH3519_NA','WK4638_NA','WK4639_OP20','WK4486_NA']:
    l=prog[name]; print(name,len(l),'min:',' '.join('%drpm[%d-%d]%d%%'%p for p in phases(l)))
