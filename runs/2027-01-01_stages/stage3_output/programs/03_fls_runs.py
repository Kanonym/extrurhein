# Pairs the FLS bookings (AN = logged on, AB = logged off) per work order and place; lists BAZ1, DZ2, BAZ3, MESSR
import csv, datetime as dt, collections
B='/srv/desk/f/Factory_files/'
def ts(s): return dt.datetime.strptime(s,'%d.%m.%Y %H:%M')
bk=list(csv.DictReader(open(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',encoding='latin1'),delimiter=';'))
coois={r['Auftrag'].lstrip('0'):r for r in csv.DictReader(open(B+'Factory management/SAP/COOIS_FAUF_EXPORT.csv',encoding='latin1'),delimiter=';')}
print(len(bk),'bookings; kinds',collections.Counter(r['Art'] for r in bk)); print('places',collections.Counter(r['Platz'] for r in bk)); print('terminals',collections.Counter((r['Platz'],r['Terminal']) for r in bk))
out=[]
for place in ['BAZ1','DZ2','BAZ3','MESSR']:
    openb={}; runs=[]; odd=[]
    for r in bk:
        if r['Platz']!=place: continue
        t=ts(r['Buchung']); fa=r['FA-Nr']
        if r['Art']=='AN':
            if fa in openb: odd.append(('double AN',fa,t))
            openb[fa]=t
        else:
            if fa in openb: runs.append((openb.pop(fa),t,fa,r['Bezeichnung']))
            else: odd.append(('AB without AN (started before the export)',fa,t)); runs.append((None,t,fa,r['Bezeichnung']))
    for fa,t in openb.items(): runs.append((t,None,fa,[r['Bezeichnung'] for r in bk if r['FA-Nr']==fa][0]))
    runs.sort(key=lambda x:(x[0] or dt.datetime(2026,10,1)))
    print('\n=====',place,len(runs),'runs; odd:',[(a,b,c.strftime('%d.%m. %H:%M')) for a,b,c in odd],' still on:',[(r[2],r[0].strftime('%d.%m. %H:%M')) for r in runs if r[1] is None])
    for a,b,fa,bez in runs:
        d=coois.get(fa.replace('FA-',''),{})
        print('%-5s %s -> %s  %s %-13s %-9s %-8s'%(place,a.strftime('%a %d.%m. %H:%M') if a else '       (before)   ',b.strftime('%a %d.%m. %H:%M') if b else '(still on)      ',fa,bez,d.get('Zeichnung','?'),d.get('Kundenauftrag','?')))
        out.append([place,a.strftime('%Y-%m-%d %H:%M') if a else '',b.strftime('%Y-%m-%d %H:%M') if b else '',fa,bez,d.get('Zeichnung','?'),d.get('Kundenauftrag','?')])
with open('/srv/desk/f/scratch/03_fls_runs.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['place','on','off','fa','part','drawing','order']); w.writerows(out)
