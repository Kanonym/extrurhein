# SAP orders that matter for the three machines: open orders, lines 26-108 to 26-116, late orders, next jobs per machine.
import pandas as pd
B='/srv/desk/e/Factory_files/'
o=pd.read_csv(B+'Factory management/SAP/COOIS_FAUF_EXPORT.csv',sep=';',dtype=str,encoding='latin1')
c=pd.read_csv(B+'Factory management/SAP/CO_Rueckmeldungen.csv',sep=';',dtype=str,encoding='latin1')
a=pd.read_csv(B+'IT/MES (FLS)/FLS_Arbeitspakete.csv',sep=';',dtype=str,encoding='latin1')
b=pd.read_csv(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',sep=';',dtype=str,encoding='latin1')
o['FA']='FA-'+o.Auftrag.str[-6:]
o['end']=pd.to_datetime(o.Eckendtermin,format='%d.%m.%Y'); o['start']=pd.to_datetime(o.Eckstarttermin,format='%d.%m.%Y')
print('status by text'); print(o.groupby(['Systemstatus','Materialkurztext']).size().unstack(fill_value=0).to_string())
print('\nLINES (Extrusionslinie orders)'); print(o[o.Materialkurztext=='Extrusionslinie'][['FA','Zeichnung','Kundenauftrag','Eckstarttermin','Eckendtermin','Systemstatus']].to_string(index=False))
now=pd.Timestamp('2026-11-20')
op=o[~o.Systemstatus.str.contains('GLFT')]
print('\nOPEN orders',len(op)); 
last=b.assign(t=pd.to_datetime(b.Buchung,format='%d.%m.%Y %H:%M')).sort_values('t').groupby('FA-Nr').tail(1).set_index('FA-Nr')[['Buchung','Platz','Art']]
x=op.join(last,on='FA').sort_values(['end','FA'])
print(x[['FA','Materialkurztext','Zeichnung','Kundenauftrag','Eckstarttermin','Eckendtermin','Systemstatus','Buchung','Platz','Art']].to_string(index=False))
print('\nall orders of lines 26-111 and 26-112'); print(o[o.Kundenauftrag.isin(['26-111','26-112'])].join(last,on='FA')[['FA','Materialkurztext','Zeichnung','Kundenauftrag','Eckstarttermin','Eckendtermin','Systemstatus','Buchung','Platz','Art']].to_string(index=False))
