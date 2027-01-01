# Like for like: every week counted only up to Friday 14:00. New parts, first checks, first-time good, reworks, usable parts.
import pandas as pd, numpy as np, openpyxl
B='/srv/desk/e/Factory_files/'
j=pd.read_pickle('07_jobs.pkl'); parts=pd.read_pickle('11_parts.pkl'); NOW=pd.Timestamp('2026-11-20 14:00')
b=pd.read_csv(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',sep=';',dtype=str,encoding='latin1'); b['t']=pd.to_datetime(b.Buchung,format='%d.%m.%Y %H:%M')
plan={'BAZ1':7,'DZ2':5,'BAZ3':14}
rows=[]
for w in range(41,48):
    mo=pd.Timestamp('2026-10-05')+pd.Timedelta(weeks=w-41); a=mo+pd.Timedelta(hours=6); f14=mo+pd.Timedelta(days=4,hours=14); f22=min(mo+pd.Timedelta(days=4,hours=22),NOW)
    for m in plan:
        x=j[(j.M==m)&~j.open]; n=x[x.nr==0]; r=x[x.nr>0]
        rows.append(dict(KW=w,M=m,new_f14=((n.end>=a)&(n.end<=f14)).sum(),new_full=((n.end>=a)&(n.end<=f22)).sum(),rew_f14=((r.end>=a)&(r.end<=f14)).sum(),rew_full=((r.end>=a)&(r.end<=f22)).sum()))
t=pd.DataFrame(rows); print('new parts finished, up to Friday 14:00 and full week'); print(t.pivot(index='KW',columns='M',values=['new_f14','new_full','rew_f14','rew_full'])[['new_f14','new_full','rew_f14','rew_full']].to_string())
e=t[t.KW<47].groupby('M')[['new_f14','new_full']].mean().round(2); print('mean of the six weeks before'); print(e.to_string())
e5=t[t.KW<46].groupby('M')[['new_f14','new_full']].mean().round(2); print('mean KW 41 to 45'); print(e5.to_string())
# first checks by Friday 14:00, BAZ3 (by end of the first measurement)
p=parts[parts.m_ab.notna()].copy(); rr=[]
for w in range(41,48):
    mo=pd.Timestamp('2026-10-05')+pd.Timedelta(weeks=w-41); f14=mo+pd.Timedelta(days=4,hours=14)
    x=p[(p.m_ab>=mo)&(p.m_ab<=mo+pd.Timedelta(days=5))]; y=x[x.m_ab<=f14]; rr.append((w,len(x),(~x.nok_list).sum(),len(y),(~y.nok_list).sum()))
print('\nBAZ3 first checks (by end of measuring): full week n, good | to Friday 14:00 n, good'); print(pd.DataFrame(rr,columns=['KW','n','good','n_f14','good_f14']).to_string(index=False))
# usable parts from BAZ3: last measuring result good. A part is usable when its last measurement is not followed by rework and it is not blocked.
ns=pd.DataFrame(list(openpyxl.load_workbook(B+'Factory management/Ausbeute_Mechanik_2026.xlsx',data_only=True)['Nacharbeit und Sperre BAZ3'].values)[1:],columns=['nio_am','FA','Zeichnung','Teil','Auftrag','Grund','n_na','stand'])
ab=b[(b.Platz=='MESSR')&(b.Art=='AB')].sort_values('t').groupby('FA-Nr').t.last(); p['last_ab']=p.FA.map(ab)
bad=set(ns[ns.stand.str.contains('gesperrt|heute Nachmittag')].FA); p['usable']=~p.FA.isin(bad); p['UW']=p.last_ab.dt.isocalendar().week
print('\nusable parts by the week of the passing measurement: first time good / good after rework'); print(p[p.usable].groupby(['UW','nok_list']).size().unstack(fill_value=0).rename(columns={False:'first time',True:'after rework'}).assign(total=lambda q:q.sum(axis=1)).to_string())
print('\nstate of the 10 new parts that came off CNC 3 this week'); q=parts[(parts.FA.isin(j[(j.M=='BAZ3')&(j.nr==0)&(j.end>='2026-11-16 06:00')&~j.open].FA))].merge(ns[['FA','n_na','stand']],on='FA',how='left'); print(q[['FA','Zeichnung','Auftrag','nok_list','n_na','stand','m_an','m_ab']].to_string(index=False))
