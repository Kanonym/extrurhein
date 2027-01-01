"""Yield sheet against MES and SAP; the gap in the log on 5 November; equally busy days; runs over night; order of events at the message archive."""
from parts import *
pd.set_option('display.width',220)
L=log_plant(); R=pd.read_pickle('runs.pkl'); F=load_fls(); CO=load_co(); C=load_coois(); D=pd.read_pickle('thermal.pkl'); M=load_msgs('BAZ3'); M['t']=M.t_raw-M.t_raw.map(off)
Y=sheet('Factory management/Ausbeute_Mechanik_2026.xlsx','Wochen'); y=Y[Y.Maschine=='BAZ3'].fillna(0); print('yield sheet BAZ3: first checks',int(y['Erste Prüfung'].sum()),'good',int(y['auf Anhieb gut'].sum()),'not good',int(y['nicht gut'].sum())); print(y[['Woche','Erste Prüfung','auf Anhieb gut','nicht gut','Erstausbeute']].to_string())
# first measuring booking-off per die head / mandrel holder in the MES
ht=C[C.Materialkurztext.isin(['Werkzeugkopf','Dornhalter'])]; m=F[(F.Platz=='MESSR')&(F.Art=='AB')&F['FA-Nr'].isin(ht.FA)].groupby('FA-Nr').t.min()
wk=m.dt.isocalendar().week; print('MES, first measurement finished per week:',wk.value_counts().sort_index().to_dict())
s=CO[(CO.Arbeitsplatz=='MESSR')&(CO.Vorgang=='0030')&CO.FA.isin(ht.FA)]; print('SAP first checks of die heads and mandrel holders:',len(s),'not good',int((s.na>0).sum()),' not in the BAZ3 log:',sorted(set(s.FA)-set(R.FA)))
k=set(R[(R.op=='OP20')].FA); print('measured in the sheet window but machined before 5 Oct:',sorted(set(m.index)-k))
new=[fa for fa,t in m.items() if t>=pd.Timestamp('2026-11-09')]; bad=set(s[s.na>0].FA); print('first measurements finished since 9 Nov (MES):',len(new),' not good',len([f for f in new if f in bad]))
print('\nLOG GAP 5 Nov'); g=L[(L.t>='2026-11-05 07:50')&(L.t<='2026-11-05 12:40')]; i=g.t.diff().dt.total_seconds().div(60).gt(1).values.argmax(); print('last row before',g.t.iloc[i-1],'head %.1f flow %.1f'%(g['head'].iloc[i-1],g.flow.iloc[i-1]),' first row after',g.t.iloc[i],'head %.1f flow %.1f'%(g['head'].iloc[i],g.flow.iloc[i]))
r=R[R.Z=='DH-3361'].iloc[0]; print('DH-3361 from first to last row: %d min incl. gap; other mandrel holders: median %d, range %d to %d'%((r.b-r.a).total_seconds()/60+1,*R[(R.typ=='Dornhalter')&(R.op=='OP20')&(R.Z!='DH-3361')&(R.a.dt.date==R.b.dt.date)].n.agg(['median','min','max'])))
print('messages between 08:00 and 13:00 that day:'); print(M[(M.t>='2026-11-05 08:00')&(M.t<='2026-11-05 13:00')][['t','code','text']].to_string()); print('BAZ3 bookings that day:'); print(F[(F.Platz=='BAZ3')&(F.t.dt.date==pd.Timestamp('2026-11-05').date())][['Buchung','FA-Nr','Art']].to_string())
print('runs after the gap and before the first rejected run:',R[(R.a>'2026-11-05 12:36')&(R.a<'2026-11-06 21:50')][['Z','res']].values.tolist())
print('\nEQUALLY BUSY DAYS (14 running hours or more)'); D['day']=pd.to_datetime(D.day); x=D[D.run_h>=14]
b=x[x.day<'2026-10-29']; a=x[x.day>='2026-11-09']; print('before: %d days, load %.1f to %.1f, daily peak %.1f to %.1f C'%(len(b),b.load.min(),b.load.max(),b.max_measured.min(),b.max_measured.max())); print('since 9 Nov: %d days, load %.1f to %.1f, daily peak %.1f to %.1f C'%(len(a),a.load.min(),a.load.max(),a.max_measured.min(),a.max_measured.max()))
print('\nRUNS OVER NIGHT since 6 Nov'); n=R[(R.a>='2026-11-06 21:50')&(R.a.dt.date!=R.b.dt.date)]; print(n[['Z','op','a','b','h_last30','res']].round(1).to_string())
print('\nmissing BAZ3 bookings in the MES:'); 
for fa,g in F[F.Platz=='BAZ3'].groupby('FA-Nr'):
    an,ab=(g.Art=='AN').sum(),(g.Art=='AB').sum(); rr=len(R[R.FA==fa])
    if an!=rr or ab!=rr: print('  ',fa,'log runs',rr,'AN',an,'AB',ab)
