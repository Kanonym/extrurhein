# Every number that the reply, the report and the Excel quote comes from here. Nothing is typed by hand later.
import csv, re, json, pickle, glob, statistics as s, datetime as dt, collections, numpy as np
from scipy.stats import fisher_exact
B="/srv/desk/a/Factory_files/IT/"; W="/srv/desk/a/scratch/"
L,runs=pickle.load(open(W+"log.pkl","rb")); rows=pickle.load(open(W+"rows.pkl","rb")); x1,x2=pickle.load(open(W+"model.pkl","rb"))
SW=dt.datetime(2026,10,25,3); N9=dt.datetime(2026,11,9); S0=dt.datetime(2026,10,29,10,10); S1=dt.datetime(2026,10,29,12,20)
def plant(t): return t-dt.timedelta(minutes=7 if t<SW else 67)
T=lambda r:r["head_slow"] if r["head_slow"] else r["head_end"]
F=collections.OrderedDict()
def add(k,label,val,src,flt): F[k]=dict(label=label,value=val,source=src,filter=flt)
def ts(t,f="%d %b %H:%M"): return t.strftime(f).lstrip("0")
LOG="log"; MSG="messages"; MES="MES"; JOIN="log + MES"
# sources and clock
add("log_rows","Rows in the BAZ3 log","{:,}".format(len(L)),LOG,"all rows, one per minute, shift hours only")
add("log_last","Last row of the BAZ3 log, plant time",ts(plant(L[-1]["t"])),LOG,"last row minus 67 min")
g=[(a["t"],b["t"]) for a,b in zip(L,L[1:]) if 60<(b["t"]-a["t"]).total_seconds()<4*3600]
add("gap","Gap in the log inside a shift","%s to %s (%d minutes missing)"%(ts(plant(g[0][0])),plant(g[0][1]).strftime("%H:%M"),(g[0][1]-g[0][0]).total_seconds()/60-1),LOG,"step between rows above 1 min and below 4 h; %d found"%len(g))
m=[r for r in rows if r["fa"]]
add("match","Program runs matched to an MES start","%d of %d, MES start 0 to %d min after the log start"%(len(m),len(rows),max(r["dmin"] for r in m)),LOG+" + "+MES,"same part type, start within 12 min, clock corrected")
add("joined","of these confirmed by the drawing number","%d, contradicted %d"%(sum(r["joined"] is True for r in m),sum(r["joined"] is False for r in m)),"MES work packages","FA number with a drawing in the work packages")
add("clock","BAZ3 clock ahead of plant time","7 min until 24 Oct, 67 min since 26 Oct",LOG+" + "+MES,"shift starts 06:07 then 07:07 in the log; MES first booking 06:01; 18 starts joined by drawing differ by at most 7 and 67 min")
# flow
run=lambda a,b:[r["flow"] for r in L if r["st"]!=9 and r["flow"]>1 and a<=plant(r["t"])<b]
days=collections.OrderedDict()
for r in L:
    if r["st"]!=9 and r["flow"]>1:
        p=plant(r["t"]); days.setdefault((p.date(),"b" if p.date()==S0.date() and p>=S1 else "a"),[]).append(r)
D=[(k,s.mean(q["flow"] for q in v)) for k,v in days.items()]
base=[v for k,v in D if k[0]<S0.date()]; cl=s.mean(base); sg=s.mean(abs(a-b) for a,b in zip(base,base[1:]))/1.128; u,l=cl+3*sg,cl-3*sg
add("f_cl","Cooling flow: centre line","%.1f l/min"%cl,LOG,"individuals chart on daily means, %d production days 5 to 28 Oct"%len(base))
add("f_ucl","Cooling flow: upper control limit","%.1f l/min"%u,LOG,"same chart, centre line + 3 sigma (moving range)")
add("f_lcl","Cooling flow: lower control limit","%.1f l/min"%l,LOG,"same chart, centre line - 3 sigma (moving range)")
aft=[(k,v) for k,v in D if k[0]>S0.date() or k==(S0.date(),"b")]; out=[(k,v) for k,v in aft if v<l]
add("f_basis","Cooling flow: basis of the chart","daily means, %d days before the service"%len(base),LOG,"service minutes left out")
add("f_rule","Cooling flow: points below the lower limit since the service","%d of %d, first on %s"%(len(out),len(aft),out[0][0][0].strftime("%d %b").lstrip("0")),LOG,"rule: one point beyond 3 sigma")
b4=s.mean(run(dt.datetime(2026,10,29,6),S0)); a1=s.mean(run(S1,S1+dt.timedelta(hours=1))); td=s.mean(run(dt.datetime(2026,11,20),dt.datetime(2026,11,21)))
add("f_before","Flow on 29 Oct before the service","%.1f l/min"%b4,LOG,"06:00 to 10:10 plant time")
add("f_after","Flow in the first hour after the service","%.1f l/min"%a1,LOG,"12:20 to 13:20 plant time")
add("f_step","Step over the service","%.1f l/min (%.0f %%)"%(a1-b4,100*(a1/b4-1)),LOG,"first hour after minus morning before")
add("f_today","Flow today","%.1f l/min"%td,LOG,"mean of 20 Nov up to 13:59")
add("f_loss","Flow today against the centre line","%.0f %%"%(100*(td/cl-1)),LOG,"same computation")
def slope(a,b):
    x=[v for k,v in D if a<=k[0]<=b and k[0]!=S0.date()]; n=len(x); mm=(n-1)/2; y=s.mean(x); return sum((i-mm)*(v-y) for i,v in enumerate(x))/sum((i-mm)**2 for i in range(n))
add("f_s0","Flow trend before the service","%.2f l/min per production day"%slope(dt.date(2026,10,5),dt.date(2026,10,28)),LOG,"straight line through the daily means, 5 to 28 Oct")
add("f_s1","Flow trend after the service","%.2f l/min per production day, then %.2f"%(slope(dt.date(2026,10,30),dt.date(2026,11,6)),slope(N9.date(),dt.date(2026,11,20))),LOG,"30 Oct to 6 Nov, then 9 to 20 Nov")
# when does the flow fall?
dd=collections.OrderedDict()
for r in L:
    if plant(r["t"])>=S1: dd.setdefault(r["t"].date(),[]).append(r["flow"])
ks=list(dd); ins=sum(s.mean(v[-60:])-s.mean(v[:60]) for v in dd.values()); stand=sum(s.mean(dd[b][:60])-s.mean(dd[a][-60:]) for a,b in zip(ks,ks[1:]))
add("f_shape","Since the service: change of flow during running hours / over nights and weekends","%.1f / %.1f l/min"%(ins,stand),LOG,"first and last hour of each day, 29 Oct 12:20 to 20 Nov")
msgs=[]
for x in open(B+"Machine data/MELDUNGEN_BAZ3_EXPORT.txt"):
    q=re.match(r"(\d{8}) (\d{6})\s+(\d{4})\s+(\S+)",x)
    if q: msgs.append((dt.datetime.strptime(q[1]+q[2],"%Y%m%d%H%M%S"),q[3],q[4]))
lo=[q for q in msgs if q[1]=="7041"]; fm={r["t"]:r["flow"] for r in L}
add("svc","Service mode on BAZ3, plant time","29 Oct %s to %s, flow 0 throughout"%(plant([q[0] for q in msgs if q[1]=="9000"][0]).strftime("%H:%M"),plant([q[0] for q in msgs if q[1]=="9001"][0]).strftime("%H:%M")),MSG+" + log","codes 9000 and 9001; log state 9, %d rows, highest flow %.1f"%(sum(r["st"]==9 for r in L),max(r["flow"] for r in L if r["st"]==9)))
add("n7041","'Low spindle cooling flow' notices (7041)","%d, first %s"%(len(lo),ts(plant(lo[0][0]))),MSG,"code 7041")
add("n7041split","of these before 9 Nov / from 9 Nov","%d / %d"%(sum(q[0]<N9 for q in lo),sum(q[0]>=N9 for q in lo)),MSG,"code 7041 by date")
add("n7041flow","Highest flow at which 7041 came","%.1f l/min"%max(fm[q[0].replace(second=0)] for q in lo if q[0].replace(second=0) in fm),MSG+" + log","same minute")
add("stoer","Messages of the level STOERUNG on BAZ3","%d of %d"%(sum(q[2].startswith("STOER") for q in msgs),len(msgs)),MSG,"level column")
# head
pk=lambda a,b:max((r["head"],plant(r["t"])) for r in L if a<=plant(r["t"])<b)
p0=pk(dt.datetime(2026,10,5),dt.datetime(2026,10,29)); p1=pk(S1,dt.datetime(2026,11,21))
add("h_oct","Hottest spindle head before the service","%.1f C on %s"%(p0[0],ts(p0[1],"%d %b")),LOG,"5 to 28 Oct, single minute")
add("h_max","Hottest spindle head since the service","%.1f C on %s"%(p1[0],ts(p1[1],"%d %b")),LOG,"since 29 Oct 12:20, single minute")
add("h_now","Spindle head now","%.1f C at %s, flow %.1f l/min"%(L[-1]["head"],plant(L[-1]["t"]).strftime("%H:%M"),L[-1]["flow"]),LOG,"last row")
per={"oct":(dt.datetime(2026,10,5),dt.datetime(2026,10,29)),"nov":(N9,dt.datetime(2026,11,21))}
for k,(a,b) in per.items():
    q=[r for r in L if a<=plant(r["t"])<b]; rr=[r for r in q if r["st"]==2 and r["n"]>0]; nm={"oct":"5 to 28 Oct","nov":"from 9 Nov"}[k]
    fd=collections.OrderedDict()
    for r in q: fd.setdefault(r["t"].date(),[]).append(r["head"])
    add("inlet_"+k,"Cooling water at the inlet, "+nm,"%.1f C (%.1f to %.1f)"%(s.mean(r["inlet"] for r in q),min(r["inlet"] for r in q),max(r["inlet"] for r in q)),LOG,"AI_021")
    add("work_"+k,"Mean speed and load while cutting, "+nm,"{:,.0f} rpm, {:.1f} %".format(s.mean(r["n"] for r in rr),s.mean(r["load"] for r in rr)),LOG,"state 2 and speed above 0")
    add("busy_"+k,"Share of minutes with a running program, "+nm,"%.0f %%"%(100*sum(r["st"]==2 for r in q)/len(q)),LOG,"state 2 over all rows")
    add("morn_"+k,"Spindle head at the start of the day, "+nm,"%.1f C"%s.mean(s.mean(v[:3]) for v in fd.values()),LOG,"first three minutes of each day")
# parts
op=[r for r in rows if r["kind"]=="OP20"]; me=[r for r in op if r["res"] in("sent back","no return booked")]; bk=lambda g:sum(r["res"]=="sent back" for r in g)
pre=[r for r in me if r["end"]<S0]; mid=[r for r in me if S0<=r["end"]<N9]; post=[r for r in me if r["end"]>=N9]
add("p_all","Parts machined on BAZ3 and measured","%d, sent back %d"%(len(me),bk(me)),JOIN,"OP20 programs; sent back = measuring room, then BAZ3 again")
for k,g,n in (("pre",pre,"before the service"),("mid",mid,"29 Oct to 6 Nov"),("post",post,"from 9 Nov")): add("p_"+k,"of these finished "+n,"%d, sent back %d"%(len(g),bk(g)),JOIN,"by finish time")
wk=[r for r in post if r["prg"][:2]=="WK"]; dh=[r for r in post if r["prg"][:2]=="DH"]
add("p_type","From 9 Nov: die heads / mandrel holders sent back","%d of %d / %d of %d"%(bk(wk),len(wk),bk(dh),len(dh)),JOIN,"program name WK / DH")
add("p_draw","Different drawings among the parts sent back","%d"%len({r["prg"] for r in post if r["res"]=="sent back"}),JOIN,"program names")
hot=[r for r in me if T(r)>=30]; cool=[r for r in me if T(r)<30]
add("t_cool","Parts finished with the head below 30 C","%d, sent back %d"%(len(cool),bk(cool)),JOIN,"mean head temperature at the last tool, all since 5 Oct")
add("t_hot","Parts finished with the head at 30 C or more","%d, sent back %d"%(len(hot),bk(hot)),JOIN,"same")
h9=[r for r in post if T(r)>=30]; c9=[r for r in post if T(r)<30]
pv=fisher_exact([[bk(h9),len(h9)-bk(h9)],[bk(c9),len(c9)-bk(c9)]])[1]
add("t_cool9","Same split, only parts from 9 Nov, below 30 C","%d, sent back %d"%(len(c9),bk(c9)),JOIN,"same")
add("t_hot9","Same split, only parts from 9 Nov, 30 C or more","%d, sent back %d (Fisher p = %.4f)"%(len(h9),bk(h9),pv),JOIN,"same")
b1=[r for r in hot if T(r)<31]; b2=[r for r in hot if T(r)>=31]
add("t_bands","30 to 31 C / 31 C and more","%d of %d / %d of %d sent back"%(bk(b1),len(b1),bk(b2),len(b2)),JOIN,"same")
add("t_maxoct","Hottest part at the last tool before the service","%.1f C"%max(T(r) for r in pre),JOIN,"%d parts"%len(pre))
add("t_meanoct","Mean at the last tool, parts started and finished on one day, before the service","%.1f C"%s.mean(T(r) for r in pre if not r["night"]),JOIN,"%d parts"%sum(not r["night"] for r in pre))
add("t_meanback","Mean at the last tool, parts sent back","%.1f C"%s.mean(T(r) for r in post if r["res"]=="sent back"),JOIN,"%d parts"%bk(post))
add("t_firsthot","First part finished at 30 C or more","%s on %s at %.1f C (%s)"%(hot[0]["prg"][:2]+"-"+hot[0]["prg"][2:6],ts(hot[0]["end"],"%d %b"),T(hot[0]),hot[0]["res"]),JOIN,"by finish time")
ov=[r for r in post if r["night"] and r["end"].hour<9]
add("night","From 9 Nov: parts roughed in the evening, finished before 09:00 next morning","%d, sent back %d; head at the last tool %.1f to %.1f C"%(len(ov),bk(ov),min(T(r) for r in ov),max(T(r) for r in ov)),JOIN,", ".join(r["prg"][:2]+"-"+r["prg"][2:6] for r in ov))
for n,k,f in (("06-14 h","sh_e",lambda r:r["end"].hour<14),("14-22 h","sh_l",lambda r:r["end"].hour>=14)):
    q=[r for r in post if f(r)]; add(k,"From 9 Nov, finished "+n+": hot / cooler parts sent back","%d of %d / %d of %d"%(bk([r for r in q if T(r)>=30]),sum(T(r)>=30 for r in q),bk([r for r in q if T(r)<30]),sum(T(r)<30 for r in q)),JOIN,"hot = 30 C or more")
auc=lambda f:(lambda x,y:sum((p>q)+.5*(p==q) for p in x for q in y)/(len(x)*len(y)))([f(r) for r in post if r["res"]=="sent back"],[f(r) for r in post if r["res"]!="sent back"])
rough=lambda r:s.mean(q["head"] for q in runs[r["prg"]] if 0<q["n"]<1800 and q["load"]>35)
add("auc","Separation of sent back from not (1.0 perfect, 0.5 chance)","head at the last tool %.2f; head during roughing %.2f; clock time %.2f"%(auc(T),auc(rough),auc(lambda r:r["end"].hour+r["end"].minute/60)),JOIN,"rank comparison, parts from 9 Nov")
na=[r for r in rows if r["kind"]=="NA"]; tot=sum(1 for q in L if q["st"]==2 and plant(q["t"])>=dt.datetime(2026,11,10))
add("na","Rework runs (programs _NA)","%d on %d parts, %.0f machine hours, %.0f %% of BAZ3 running time since 10 Nov"%(len(na),len({r["fa"] for r in na}),sum(r["min"] for r in na)/60,100*sum(r["min"] for r in na)/tot),LOG,"program name ends with _NA")
nh=[r for r in na if T(r)>=30]; nc=[r for r in na if T(r)<30]
add("na_hot","Rework finished at 30 C or more","%d: %d sent back again, %d not, %d not measured yet"%(len(nh),bk(nh),sum(r["res"]=="no return booked" for r in nh),sum(r["res"]=="not measured yet" for r in nh)),JOIN,"same split")
add("na_cool","Rework finished below 30 C","%d: %d sent back again, %d not"%(len(nc),bk(nc),sum(r["res"]=="no return booked" for r in nc)),JOIN,"same split")
last={}
for r in rows:
    if r["fa"] and r["res"]=="no return booked": last[r["fa"]]=r
hp=[r for r in last.values() if T(r)>=30 and r["end"]>=S1]; hp.sort(key=lambda r:r["end"])
add("hotpass","Parts whose last cut was made at 30 C or more and that were not sent back","%d"%len(hp),JOIN,", ".join(r["prg"][:2]+"-"+r["prg"][2:6]+(" (rework)" if r["kind"]=="NA" else "") for r in hp))
# other machines
bu=list(csv.DictReader(open(B+"MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv",encoding="iso-8859-1",newline=""),delimiter=";"))
by=collections.OrderedDict(); cnt=collections.Counter()
for x in bu: x["t"]=dt.datetime.strptime(x["Buchung"],"%d.%m.%Y %H:%M"); by.setdefault(x["FA-Nr"],[]).append(x)
for v in by.values():
    lastm=None; seen=False
    for x in v:
        if x["Art"]!="AN": continue
        if x["Platz"]=="MESSR":
            if lastm and x["t"]>=N9: cnt[lastm,"m"]+=1
            seen=True
        elif x["Platz"] in("BAZ1","BAZ3","DZ2","ROBSW"):
            q="BAZ3" if x["Terminal"]=="T09" else x["Platz"]
            if seen and q==lastm and x["t"]>=N9: cnt[q,"r"]+=1
            lastm=q
o=[q for q in("BAZ1","DZ2","ROBSW")]
add("other","Parts from other machines measured since 9 Nov","%d, returned to their machine %d"%(sum(cnt[q,"m"] for q in o),sum(cnt[q,"r"] for q in o)),MES,", ".join("%s %d"%(q,cnt[q,"m"]) for q in o))
t14=[q for q in msgs if q[1]=="6002"]; pal=[q for q in msgs if q[1]=="5204"]
add("t14","Tool life warnings T14","%d before the service, %d since"%(sum(q[0]<dt.datetime(2026,10,29) for q in t14),sum(q[0]>=dt.datetime(2026,10,29) for q in t14)),MSG,"code 6002")
add("pal","'Pallet not locked' notices","%d, none since %s"%(len(pal),ts(pal[-1][0],"%d %b")),MSG,"code 5204")
# now
R=runs["WK4639_OP20"]; add("now","On BAZ3 now","WK-4639 (FA-205492), running since %s"%plant(R[0]["t"]).strftime("%H:%M"),LOG+" + "+MES,"last program in the log")
ff=lambda Q:next(q["t"] for q in Q if q["n"]>2400)
def fs(Q):
    i=[k for k,q in enumerate(Q) if 1000<=q["n"]<=1080 and q["load"]<20]
    if not i: return None
    i=i[-1]
    while i>0 and (Q[i-1]["n"]==0 or (1000<=Q[i-1]["n"]<=1080 and Q[i-1]["load"]<20)): i-=1
    return Q[i]["t"]
w=[(fs(runs[r["prg"]])-ff(runs[r["prg"]])).total_seconds()/60 for r in me if r["prg"][:2]=="WK" and not r["night"] and fs(runs[r["prg"]])]
a=plant(ff(R)); add("now_last","Expected start of its last tool","about %s, range %s to %s"%((a+dt.timedelta(minutes=float(np.median(w)))).strftime("%H:%M"),(a+dt.timedelta(minutes=min(w))).strftime("%H:%M"),(a+dt.timedelta(minutes=max(w))).strftime("%H:%M")),LOG,"same interval in %d earlier die heads: median %.0f min, %.0f to %.0f"%(len(w),np.median(w),min(w),max(w)))
d3=[r for r in rows if r["prg"]=="DH3370_OP20"][0]; add("dh3370","DH-3370, in the measuring room since 13:03","finished at %.1f C"%T(d3),JOIN,"no result booked yet")
add("cooldown","Head cools with the spindle standing","from 31.5 to 28.6 C in 40 minutes",LOG,"18 Nov 14:03 to 14:43 plant time, state 1")
# heat model results read from its own printout
tx=open(W+"10_thermal_model.txt").read()
e1=re.search(r"p [\d.]+ tau.*RMSE ([\d.]+)",tx)[1]; e2=re.search(r"without any flow term: RMSE ([\d.]+)",tx)[1]
cf=[(float(q[0]),float(q[1]),float(q[2])) for q in re.findall(r"^\s+\w+_OP20\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(?:sent back|no return booked)",tx,re.M)]
add("m_err","Heat model, typical error","%.1f C with the flow in it, %.1f C without"%(float(e1),float(e2)),"heat model (program 10)","one heat store, minute steps, all days except 29 Oct")
add("m_cf","Head at the last tool, parts from 9 Nov: measured / model with October's flow","%.1f to %.1f C / %.1f to %.1f C"%(min(q[0] for q in cf),max(q[0] for q in cf),min(q[2] for q in cf),max(q[2] for q in cf)),"heat model (program 10)","%d parts"%len(cf))
dT=s.mean(T(r) for r in post if r["res"]=="sent back")-s.mean(T(r) for r in pre if not r["night"])
add("growth","Rule of thumb: growth of half a metre of cast iron for the extra heat","%.1f C more = about %.2f mm"%(dT,dT*0.5*11e-3),"handbook value","11 micrometres per metre and C; the half metre is my assumption; extra heat = mean of parts sent back minus mean of one-day parts before the service")
# control chart of the head temperature at the last tool, parts started and finished on one day
sd=[r for r in op if not r["night"] and r["fa"] and r["prg"]!="WK4639_OP20"]; hb=[T(r) for r in sd if r["end"]<S0]
hcl=s.mean(hb); hsg=s.mean(abs(a-b) for a,b in zip(hb,hb[1:]))/1.128; hu,hl=hcl+3*hsg,hcl-3*hsg
ha=[r for r in sd if r["end"]>=S1]; ho=[r for r in ha if T(r)>hu]
add("h_cl","Head at the last tool: centre line","%.1f C"%hcl,LOG,"individuals chart, %d parts started and finished on one day before the service"%len(hb))
add("h_ucl","Head at the last tool: upper control limit","%.1f C"%hu,LOG,"centre line + 3 sigma (moving range)")
add("h_lcl","Head at the last tool: lower control limit","%.1f C"%hl,LOG,"centre line - 3 sigma (moving range)")
add("h_rule","Head at the last tool: points above the upper limit since the service","%d of %d, first %s-%s on %s at %.1f C"%(len(ho),len(ha),ho[0]["prg"][:2],ho[0]["prg"][2:6],ts(ho[0]["end"],"%d %b"),T(ho[0])),LOG,"rule: one point beyond 3 sigma; same kind of parts")
add("h_diff","Hottest head since the service minus before","%.1f C"%(p1[0]-p0[0]),LOG,"same computation")
# ---- a few more counts the report quotes
se=[r for r in post if r["end"].hour<14]; sl=[r for r in post if r["end"].hour>=14]
add("sh_tot","From 9 Nov: sent back by shift","early %d of %d, late %d of %d"%(bk(se),len(se),bk(sl),len(sl)),JOIN,"finished before / after 14:00")
ap=list(csv.DictReader(open(B+"MES (FLS)/FLS_Arbeitspakete.csv",encoding="iso-8859-1",newline=""),delimiter=";")); od={x["FA-Nr"]:x["Auftrag"] for x in ap}
sb=[r for r in post if r["res"]=="sent back"]
add("orders","Parts sent back by order","%d with no order in the import logs, %s"%(sum(r["fa"] not in od for r in sb),", ".join("%d from %s"%(v,k) for k,v in sorted(collections.Counter(od[r["fa"]] for r in sb if r["fa"] in od).items()))),JOIN+" + work packages","FA number looked up")
add("bytime","Runs linked to their FA number by time only","%d of %d"%(sum(r["joined"] is None for r in m),len(m)),LOG+" + "+MES,"no drawing number in the work packages")
tw=collections.Counter(r["fa"] for r in rows if r["res"]=="sent back")
add("twice","Parts sent back twice","%d (%s)"%(sum(v>1 for v in tw.values()),", ".join(sorted({r["prg"][:2]+"-"+r["prg"][2:6] for r in rows if r["fa"] in tw and tw[r["fa"]]>1}))),JOIN,"two returns from the measuring room")
add("first_back","First part sent back","%s, finished %s at %.1f C, rework from %s"%(sb[0]["prg"][:2]+"-"+sb[0]["prg"][2:6],ts(sb[0]["end"]),T(sb[0]),ts([r for r in rows if r["fa"]==sb[0]["fa"] and r["kind"]=="NA"][0]["start"])),JOIN,"by finish time")
ld=[float(q) for q in re.findall(r"\)\s+([+-][\d.]+)$",open(W+"13_load_by_speed.txt").read(),re.M)]
add("load_same","Spindle load at the same speed, from 9 Nov minus October","%.1f to %+.1f points over %d speed steps"%(min(ld),max(ld),len(ld)),"log","program 13, OP20 programs")
# ---- raw numbers for the report
V=dict(hcl=hcl,hu=hu,hl=hl,ho=ho,ha=ha,hbn=len(hb),cl=cl,u=u,l=l,b4=b4,a1=a1,td=td,step=a1-b4,steppc=100*(a1/b4-1),loss=100*(td/cl-1),n7041=len(lo),n30=sum(q[0]<N9 for q in lo),first7041=plant(lo[0][0]),hoct=p0,hmax=p1,hnow=L[-1]["head"],fnow=L[-1]["flow"],
 nme=len(me),npre=len(pre),nmid=len(mid),npost=len(post),nback=bk(post),wkb=bk(wk),wkn=len(wk),dhb=bk(dh),dhn=len(dh),cool=len(cool),coolb=bk(cool),hot=len(hot),hotb=bk(hot),cool9=len(c9),cool9b=bk(c9),hot9=len(h9),hot9b=bk(h9),
 b1=len(b1),b1b=bk(b1),b2=len(b2),b2b=bk(b2),maxoct=max(T(r) for r in pre),dT=dT,ins=ins,stand=stand,e1=float(e1),e2=float(e2),cf0=min(q[2] for q in cf),cf1=max(q[2] for q in cf),cfm0=min(q[0] for q in cf),cfm1=max(q[0] for q in cf),
 busy0=100*sum(r["st"]==2 for r in L if plant(r["t"])<dt.datetime(2026,10,29))/sum(1 for r in L if plant(r["t"])<dt.datetime(2026,10,29)),busy1=100*sum(r["st"]==2 for r in L if plant(r["t"])>=N9)/sum(1 for r in L if plant(r["t"])>=N9),
 na=len(na),nah=sum(r["min"] for r in na)/60,napc=100*sum(r["min"] for r in na)/tot,nhot=len(nh),nhotb=bk(nh),nhotok=sum(r["res"]=="no return booked" for r in nh),ncool=len(nc),ncoolb=bk(nc),hp=hp,ov=ov,sb=sb,post=post,mid=mid,pre=pre,rows=rows,out=len(out),aft=len(aft),other=sum(cnt[q,"m"] for q in o),otherr=sum(cnt[q,"r"] for q in o),
 eb=bk(se),en=len(se),lb=bk(sl),ln=len(sl),lastmed=(a+dt.timedelta(minutes=float(np.median(w)))),lastmin=(a+dt.timedelta(minutes=min(w))),lastmax=(a+dt.timedelta(minutes=max(w))),start39=plant(R[0]["t"]),t3370=T(d3),days=D)
pickle.dump(V,open(W+"V.pkl","wb"))
json.dump(F,open(W+"figures.json","w"),indent=1,ensure_ascii=False)
pickle.dump(dict(D=D,cl=cl,u=u,l=l,hp=hp),open(W+"fig_extra.pkl","wb"))
for k,v in F.items(): print("%-11s %-78s %s   [%s | %s]"%(k,v["label"],v["value"],v["source"],v["filter"]))
