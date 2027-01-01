# OEE per machine and week, three components apart, from the weekly list, the stop list, the yield list and the standard times.
import pandas as pd, openpyxl
B='/srv/desk/e/Factory_files/Factory management/'
j=pd.read_pickle('07_jobs.pkl'); std={'Werkzeugkopf':330,'Dornhalter':260,'Grundrahmen':430,'Abzugsrahmen':330,'Kopfflansch':300,'Zylinder':980,'Schnecke':1150}
f=lambda v:0.0 if v in (None,'') else float(str(v).replace(',','.'))
wb=openpyxl.load_workbook(B+'Tagesbericht_Mechanik_2026.xlsx',data_only=True); W=pd.DataFrame(list(wb['Wochen'].values)[1:],columns=['W','M','soll','ist','na','lauf','bel','bem'])
for c in ['soll','ist','na','lauf','bel']: W[c]=W[c].map(f)
Y=pd.DataFrame(list(openpyxl.load_workbook(B+'Ausbeute_Mechanik_2026.xlsx',data_only=True)['Wochen'].values)[1:],columns=['W','M','first','ok','nok','fpy','bem'])[['W','M','first','ok']]
S=pd.DataFrame(list(openpyxl.load_workbook(B+'Stillstaende_Mechanik_2026.xlsx',data_only=True)['ab Oktober'].values)[1:],columns=['d','M','v','b','min','g','t']); S['W']='KW '+pd.to_datetime(S.d,format='%d.%m.%Y').dt.isocalendar().week.astype(str)
st=S[S.g.str.startswith('St')].groupby(['W','M'])['min'].sum(); wa=S[S.g=='Wartung'].groupby(['W','M'])['min'].sum()
n=j[(j.nr==0)&~j.open].copy(); n['W']='KW '+n.end.dt.isocalendar().week.astype(str); n['std']=n.Teil.map(std); sm=n.groupby(['W','M'])['std'].sum()
t=W.merge(Y,on=['W','M']); k=list(zip(t.W,t.M)); t['stop']=[st.get(x,0) for x in k]; t['wartung']=[wa.get(x,0) for x in k]; t['std_min']=[sm.get(x,0) for x in k]
t['avail']=(t.lauf*60-t.stop)/(t.bel*60-t.wartung); t['perf']=t.std_min/(t.lauf*60-t.stop); t['qual']=t.ok/t['first']; t['oee']=t.avail*t.perf*t.qual
t['perf_incl_rework']=(t.std_min+t.na*140)/(t.lauf*60-t.stop)
pd.set_option('display.width',220)
p=t.copy(); 
for c in ['avail','perf','qual','oee','perf_incl_rework']: p[c]=(p[c]*100).round(1)
print(p[['W','M','soll','ist','na','lauf','bel','stop','wartung','std_min','first','ok','avail','perf','qual','oee','perf_incl_rework']].to_string(index=False))
t['prev']=t.W!='KW 47'
g=t[t.prev].groupby('M')[['soll','ist','lauf','bel','stop','wartung','std_min','first','ok']].sum(); g['avail']=(g.lauf*60-g.stop)/(g.bel*60-g.wartung); g['perf']=g.std_min/(g.lauf*60-g.stop); g['qual']=g.ok/g['first']; g['oee']=g.avail*g.perf*g.qual; print('\nsix weeks before, pooled'); print((g.assign(**{c:(g[c]*100).round(1) for c in ['avail','perf','qual','oee']})).to_string())
a=t.groupby('M')[['lauf','stop','std_min']].sum(); print('\nall seven weeks: standard minutes / run time', (a.std_min/(a.lauf*60-a.stop)*100).round(1).to_dict())
t.to_pickle('15_oee.pkl')
