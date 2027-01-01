# SAP confirmations for the three machines and for the measuring room, with the order master joined.
import pandas as pd
B='/srv/desk/e/Factory_files/Factory management/SAP/'
c=pd.read_csv(B+'CO_Rueckmeldungen.csv',sep=';',dtype=str,encoding='latin1'); c['line']=c.index+2
o=pd.read_csv(B+'COOIS_FAUF_EXPORT.csv',sep=';',dtype=str,encoding='latin1')
c=c.merge(o[['Auftrag','Materialkurztext','Zeichnung','Kundenauftrag','Eckendtermin','Systemstatus']],on='Auftrag',how='left')
print('SAP rows without order master:', c['Zeichnung'].isna().sum())
c['d']=pd.to_datetime(c.Buchungsdatum,format='%d.%m.%Y'); c['KW']=c.d.dt.isocalendar().week
for m in ['BAZ1','DZ2','BAZ3']:
    x=c[c.Arbeitsplatz==m]
    print('='*90); print(m,len(x)); print(x.groupby(['KW','Vorgang']).size().unstack(fill_value=0))
print('='*90); print('BAZ3 all rows'); print(c[c.Arbeitsplatz=='BAZ3'][['line','Buchungsdatum','Auftrag','Vorgang','Gutmenge','Nacharbeit','Materialkurztext','Zeichnung','Kundenauftrag','Eckendtermin','Systemstatus']].to_string(index=False))
print('='*90); print('all rows with Nacharbeit=1'); print(c[c.Nacharbeit=='1,000'][['line','Buchungsdatum','Auftrag','Vorgang','Arbeitsplatz','Gutmenge','Nacharbeit','Materialkurztext','Zeichnung','Kundenauftrag','Eckendtermin','Systemstatus']].to_string(index=False))
