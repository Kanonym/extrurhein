"""Measuring results of BAZ3 parts from SAP confirmations, cross-checked with the yield workbook."""
from common import *
pd.set_option('display.width',220); pd.set_option('display.max_rows',500)
CO=load_co(); C=load_coois(); F=load_fls(); A=load_ap(); W=rework()
fa3=set(CO[CO.Arbeitsplatz=='BAZ3'].FA)|set(F[F.Platz=='BAZ3']['FA-Nr'])
print('orders seen at BAZ3',len(fa3))
m=CO[CO.FA.isin(fa3)&CO.Arbeitsplatz.isin(['BAZ3','MESSR'])].merge(C[['FA','Zeichnung','Materialkurztext','Kundenauftrag','Systemstatus']],on='FA',how='left')
print(m.groupby(['Arbeitsplatz','Vorgang'])[['gut','na']].agg(['sum','count']))
bad=m[(m.na>0)]
print(bad.sort_values(['FA','Vorgang'])[['Buchungsdatum','FA','Zeichnung','Kundenauftrag','Vorgang','Arbeitsplatz','gut','na','Systemstatus']].to_string())
print('\nAll confirmations of the 13 listed orders')
x=m[m.FA.isin(W['FA-Nr'])].sort_values(['FA','tag','Vorgang'])
print(x[['Buchungsdatum','FA','Zeichnung','Vorgang','Arbeitsplatz','gut','na','Systemstatus']].to_string())
print('\nlisted orders not in SAP rework:',set(W['FA-Nr'])-set(bad.FA),' SAP rework not on the list:',set(bad.FA)-set(W['FA-Nr']))
print('\nBAZ3 order types'); print(C[C.FA.isin(fa3)].Materialkurztext.value_counts())
print('\nstatus of BAZ3 orders'); print(C[C.FA.isin(fa3)].Systemstatus.value_counts())
