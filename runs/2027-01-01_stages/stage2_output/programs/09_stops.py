# Stops: the shift leaders' list against the controller messages of BAZ1 (alarm 4417) and the BAZ3 service message.
import re, pandas as pd, openpyxl
B='/srv/desk/e/Factory_files/'
def shift_min(s,e):
    tot=0; day=s.normalize()
    while day<=e.normalize():
        if day.weekday()<5:
            a=max(s,day+pd.Timedelta(hours=6)); z=min(e,day+pd.Timedelta(hours=22))
            if z>a: tot+=(z-a).total_seconds()/60
        day+=pd.Timedelta(days=1)
    return tot
L=[]
for m in ['BAZ1','BAZ3']:
    for i,l in enumerate(open(B+f'IT/Machine data/MELDUNGEN_{m}_EXPORT.txt',encoding='latin1'),1):
        k=re.match(r'(\d{8}) (\d{6})\s+(\d+)\s+(.*?)\s{2,}(.*)$',l.rstrip()) or re.match(r'(\d{8}) (\d{6})\s+(\d+)\s+(.*)$',l.rstrip())
        if k: L.append(dict(M=m,line=i,t=pd.to_datetime(k[1]+k[2],format='%Y%m%d%H%M%S'),nr=int(k[3]),text=' '.join(x for x in k.groups()[3:] if x)))
d=pd.DataFrame(L); d['KW']=d.t.dt.isocalendar().week
print('message counts per week'); print(d.groupby(['M','nr','KW']).size().unstack(fill_value=0).to_string())
x=d[(d.M=='BAZ1')&(d.nr==4417)].reset_index(drop=True)
assert all(x.text.iloc[i].startswith('STOERUNG KOMMT') and x.text.iloc[i+1].startswith('STOERUNG GEHT') for i in range(0,len(x),2))
b=pd.read_csv(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',sep=';',dtype=str,encoding='latin1'); b['t']=pd.to_datetime(b.Buchung,format='%d.%m.%Y %H:%M')
ws=openpyxl.load_workbook(B+'Factory management/Stillstaende_Mechanik_2026.xlsx',data_only=True)['ab Oktober']
li=pd.DataFrame(list(ws.values)[1:],columns=['Datum','Maschine','Von','Bis','Minuten','Grund','Text'])
li['s']=pd.to_datetime(li.Datum+' '+li.Von,format='%d.%m.%Y %H:%M'); li['e']=pd.to_datetime(li.Datum+' '+li.Bis,format='%d.%m.%Y %H:%M')
li['chk']=(li.e-li.s).dt.total_seconds()/60; assert (li.chk==li.Minuten.astype(float)).all(); li['KW']=li.s.dt.isocalendar().week
R=[]
for i in range(0,len(x),2):
    s,e=x.t[i],x.t[i+1]; on=b[(b.Platz=='BAZ1')&(b.Terminal=='T07')&(b.Art=='AN')&(b.t<=s)].tail(1).iloc[0]
    hit=li[(li.Maschine=='BAZ1')&(li.Grund.str.startswith('St'))&((li.s-s).abs()<pd.Timedelta(minutes=10))]
    R.append(dict(KW=int(s.isocalendar().week),start=s,end=e,clock_min=round((e-s).total_seconds()/60,1),shift_min=round(shift_min(s,e),1),job=on['FA-Nr'],teil=on.Bezeichnung,signed_on=on.t,in_list=(hit.Minuten.iloc[0] if len(hit) else '-')))
R=pd.DataFrame(R); print('\nBAZ1 alarm 4417 (clamping not confirmed, feed locked)'); print(R.to_string(index=False))
print('\nper week: alarms, minutes in shift (controller), minutes in the list'); 
w=R.groupby('KW').agg(alarms=('start','size'),ctrl_min=('shift_min','sum')).join(li[li.Grund.str.startswith('St')].groupby('KW').Minuten.sum()).reindex(range(41,48)).fillna(0); print(w.to_string())
early=R[R.start<'2026-11-05']; late=R[R.start>='2026-11-05']
print('before 5 Nov:',len(early),'alarms; median',early.clock_min.median(),'min; longer than 15 min:',(early.shift_min>15).sum()); print('since 5 Nov:',len(late),'alarms; median',late.clock_min.median(),'min; sum controller',late.shift_min.sum(),'min, sum list',late.in_list.sum(),'min')
print('\nthe list itself, minutes per machine, week and reason'); print(li.groupby(['KW','Maschine','Grund']).Minuten.agg(['size','sum']).to_string())
print('not in list although longer than 15 min:'); print(R[(R.in_list=='-')&(R.shift_min>15)].to_string(index=False))
