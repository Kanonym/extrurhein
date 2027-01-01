# What a late CNC 3 part means for a line: how long assembly, test and shipping took on earlier lines; next CNC 3 jobs and their due dates.
import pandas as pd, numpy as np
B='/srv/desk/e/Factory_files/'
b=pd.read_csv(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',sep=';',dtype=str,encoding='latin1'); b['t']=pd.to_datetime(b.Buchung,format='%d.%m.%Y %H:%M')
o=pd.read_csv(B+'Factory management/SAP/COOIS_FAUF_EXPORT.csv',sep=';',dtype=str,encoding='latin1'); o['FA']='FA-'+o.Auftrag.str[-6:]
for c in ['Eckstarttermin','Eckendtermin']: o[c]=pd.to_datetime(o[c],format='%d.%m.%Y')
j=pd.read_pickle('07_jobs.pkl')
L=o[o.Materialkurztext=='Extrusionslinie']
x=b[b['FA-Nr'].isin(L.FA)].merge(L[['FA','Kundenauftrag']],left_on='FA-Nr',right_on='FA'); print(x[['Kundenauftrag','FA-Nr','Buchung','Platz','Art']].sort_values(['Kundenauftrag','Buchung'],key=lambda s:pd.to_datetime(s,format='%d.%m.%Y %H:%M') if s.name=='Buchung' else s).to_string(index=False))
piv=x.pivot_table(index='Kundenauftrag',columns=['Platz','Art'],values='t',aggfunc='first'); 
q=L.set_index('Kundenauftrag')[['Eckstarttermin','Eckendtermin','Systemstatus']].join(pd.DataFrame({'VORM_start':piv.get(('VORM','AN')),'VERS_end':piv.get(('VERS','AB'))}))
wd=lambda a,z: np.nan if pd.isna(a) or pd.isna(z) else np.busday_count(a.date(),z.date())
q['work_days_vorm_to_ship']=[wd(a,z) for a,z in zip(q.VORM_start,q.VERS_end)]; q['planned_work_days']=[wd(a,z) for a,z in zip(q.Eckstarttermin,q.Eckendtermin)]; q['ship_vs_due_days']=[wd(a,z) for a,z in zip(q.Eckendtermin,q.VERS_end)]
q['start_late_days']=[wd(a,z) for a,z in zip(q.Eckstarttermin,q.VORM_start)]
print(q.to_string())
# last mechanical part of each line: due against done
m=o[o.Kundenauftrag.str.startswith('26-')&(o.Materialkurztext!='Extrusionslinie')].copy(); last=b.sort_values('t').groupby('FA-Nr').t.last(); m['last']=m.FA.map(last); g=m.groupby('Kundenauftrag').agg(due=('Eckendtermin','max'),parts=('FA','size'),open=('Systemstatus',lambda s:(~s.str.contains('GLFT')).sum()),last_booking=('last','max')); print(g.to_string())
# CNC 3 parts of the lines: planned start, due, first booking anywhere, start on CNC 3, end
k=m[m.Materialkurztext.isin(['Werkzeugkopf','Dornhalter'])].copy(); first=b.groupby('FA-Nr').t.min(); k['first_booking']=k.FA.map(first); k['cnc3_start']=k.FA.map(j[(j.M=='BAZ3')&(j.nr==0)].groupby('FA').AN.first()); k['lag_start_days']=[wd(a,z) for a,z in zip(k.Eckstarttermin,k.cnc3_start)]; k['start_vs_due']=[wd(a,z) for a,z in zip(k.Eckendtermin,k.cnc3_start)]
print(k[['Kundenauftrag','FA','Zeichnung','Materialkurztext','Eckstarttermin','Eckendtermin','first_booking','cnc3_start','lag_start_days','start_vs_due','Systemstatus']].to_string(index=False))
# open work for CNC 3 in the next two weeks
op=o[~o.Systemstatus.str.contains('GLFT')&o.Materialkurztext.isin(['Werkzeugkopf','Dornhalter'])].copy(); op['std']=op.Materialkurztext.map({'Werkzeugkopf':330,'Dornhalter':260}); op['started']=op.FA.isin(j[j.M=='BAZ3'].FA); print(op.sort_values('Eckendtermin')[['FA','Zeichnung','Materialkurztext','Kundenauftrag','Eckstarttermin','Eckendtermin','Systemstatus','std','started']].to_string(index=False)); print('not started yet, hours at standard time, by due date'); print((op[~op.started].groupby('Eckendtermin')['std'].agg(['size','sum'])).assign(h=lambda y:(y['sum']/60).round(1),cum=lambda y:(y['sum'].cumsum()/60).round(1)).to_string())
