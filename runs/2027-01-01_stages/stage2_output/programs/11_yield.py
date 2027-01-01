# First yield on BAZ3 rebuilt from FLS (a part that returns to BAZ3 after the measuring room failed there) and from SAP,
# against the yield list. Split by part type, head temperature and coolant flow during the program.
import pandas as pd, openpyxl, numpy as np
B='/srv/desk/e/Factory_files/'
j=pd.read_pickle('07_jobs.pkl'); d=pd.read_pickle('10_log.pkl')
b=pd.read_csv(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',sep=';',dtype=str,encoding='latin1'); b['t']=pd.to_datetime(b.Buchung,format='%d.%m.%Y %H:%M')
c=pd.read_csv(B+'Factory management/SAP/CO_Rueckmeldungen.csv',sep=';',dtype=str,encoding='latin1'); c['FA']='FA-'+c.Auftrag.str[-6:]; c['d']=pd.to_datetime(c.Buchungsdatum,format='%d.%m.%Y')
wb=openpyxl.load_workbook(B+'Factory management/Ausbeute_Mechanik_2026.xlsx',data_only=True)
ns=pd.DataFrame(list(wb['Nacharbeit und Sperre BAZ3'].values)[1:],columns=['nio_am','FA','Zeichnung','Teil','Auftrag','Grund','n_na','stand'])
yl=pd.DataFrame(list(wb['Wochen'].values)[1:],columns=['W','M','first','ok','nok','fpy','bem'])
b3=j[j.M=='BAZ3']; parts=b3[b3.nr==0][['FA','Teil','Zeichnung','Auftrag','AN','end','AB','open']].copy()
mess=b[b.Platz=='MESSR']
def first_meas(fa,after):
    x=mess[(mess['FA-Nr']==fa)&(mess.t>=after)].sort_values('t'); an=x[x.Art=='AN']; ab=x[x.Art=='AB']
    return (an.t.min() if len(an) else pd.NaT, ab.t.min() if len(ab) else pd.NaT, len(an), len(ab))
M=[first_meas(f,pd.Timestamp('2026-10-05')) for f in parts.FA]
parts['m_an'],parts['m_ab'],parts['m_nAN'],parts['m_nAB']=zip(*M)
parts['reworks']=parts.FA.map(b3[b3.nr>0].groupby('FA').size()).fillna(0).astype(int)
parts['nok_list']=parts.FA.isin(ns.FA)
sap=c[(c.Arbeitsplatz=='MESSR')].sort_values('d').groupby('FA').first(); parts['sap_first_date']=parts.FA.map(sap.d); parts['sap_first_rework']=parts.FA.map(sap.Nacharbeit)
parts['m_day']=parts[['m_an','m_ab']].min(axis=1); parts['W']=parts.m_day.dt.isocalendar().week
parts.loc[parts.m_ab.isna(),['m_day','W']]=[pd.NaT,pd.NA]   # measuring not finished: does not count yet
pd.set_option('display.width',260)
print(parts[parts.AN.isna()|(parts.AN>='2026-11-04')].to_string(index=False))
print('first measured per week and type; not ok by yield list'); g=parts[parts.m_day.notna()].groupby(['W','Teil']).agg(first=('FA','size'),nok=('nok_list','sum')); print(g.unstack(fill_value=0).to_string())
t=parts[parts.m_day.notna()].groupby('W').agg(first=('FA','size'),nok=('nok_list','sum')); t['list_first']=[int(yl[(yl.W=='KW %d'%w)&(yl.M=='BAZ3')]['first'].iloc[0]) for w in t.index]; t['list_nok']=[int(pd.to_numeric(yl[(yl.W=='KW %d'%w)&(yl.M=='BAZ3')].nok).fillna(0).iloc[0]) for w in t.index]; print(t.to_string())
print('failed in list but never reworked in FLS:', set(ns.FA)-set(parts[parts.reworks>0].FA),'| reworked but not in list:', set(parts[parts.reworks>0].FA)-set(ns.FA))
# program conditions
r=d[(d.ST==2)&d.PRG.notna()].copy(); r['Z']=r.PRG.str.replace(r'^([A-Z]{2})(\d{4})_.*',r'\1-\2',regex=True); r['op']=r.PRG.str.split('_').str[1]
q=r[r.op=='OP20'].groupby('Z').agg(run_min=('ST','size'),start=('t','min'),end=('t','max'),flow=('flow','median'),head_max=('head','max'),head_end=('head',lambda x:x.tail(20).mean())).round(1)
parts=parts.merge(q,left_on='Zeichnung',right_index=True,how='left')
parts.to_pickle('11_parts.pkl')
since=parts[(parts.m_day>='2026-11-09')]
print('\nfirst checks since 9 Nov:',len(since),'not ok',since.nok_list.sum()); print(since.groupby('Teil').nok_list.agg(['size','sum']))
print(since.sort_values('m_day')[['FA','Zeichnung','Teil','Auftrag','start','m_day','run_min','flow','head_max','head_end','nok_list','reworks']].to_string(index=False))
print('\nall parts: head temperature at the end of the program, ok against not ok'); print(parts[parts.m_day.notna()].groupby('nok_list').head_end.describe().round(1).to_string()); print(parts[parts.m_day.notna()].groupby('nok_list').head_max.describe().round(1).to_string())
