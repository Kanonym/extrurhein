# Do parts from CNC 1 and CNC 2 also go through the measuring room, and what came out there (FLS and SAP)?
import pandas as pd
B='/srv/desk/e/Factory_files/'; j=pd.read_pickle('07_jobs.pkl')
b=pd.read_csv(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',sep=';',dtype=str,encoding='latin1'); b['t']=pd.to_datetime(b.Buchung,format='%d.%m.%Y %H:%M')
c=pd.read_csv(B+'Factory management/SAP/CO_Rueckmeldungen.csv',sep=';',dtype=str,encoding='latin1'); c['FA']='FA-'+c.Auftrag.str[-6:]
x=j[j.M.isin(['BAZ1','DZ2'])&(j.nr==0)&~j.open].copy(); x['W']=x.end.dt.isocalendar().week
m=b[b.Platz=='MESSR']; x['in_messr']=x.FA.isin(m['FA-Nr']); s=c[c.Arbeitsplatz=='MESSR']
x['sap_good']=x.FA.map((s.Gutmenge=='1,000').groupby(s.FA).sum()); x['sap_rework']=x.FA.map((s.Nacharbeit=='1,000').groupby(s.FA).sum())
print(x.groupby(['M','Teil'])[['in_messr']].agg(['size','sum'])); print('SAP measuring rows for these parts: good',x.sap_good.sum(),'rework',x.sap_rework.sum())
print(x[x.W==47][['M','FA','Teil','end','in_messr','sap_good','sap_rework']].to_string(index=False))
print('all SAP rework rows by part type:', c[c.Nacharbeit=='1,000'].merge(j[['FA','Teil']].drop_duplicates(),on='FA').Teil.value_counts().to_dict())
last=m.sort_values('t').groupby('FA-Nr').tail(1).set_index('FA-Nr')[['Buchung','Art']]; print(x[x.W==47].join(last,on='FA')[['FA','Buchung','Art']].to_string(index=False))
