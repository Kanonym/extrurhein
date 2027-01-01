# Second, independent way to the main numbers (pandas, other definitions, no shared code) to catch mistakes in the join.
import pandas as pd, glob, re
B="/srv/desk/a/Factory_files/IT/"
g=pd.concat([pd.read_csv(f,sep=";",decimal=",",encoding="latin-1") for f in sorted(glob.glob(B+"Machine data/BAZ3_LOG*.csv"))]); g["t"]=pd.to_datetime(g.ZEIT,format="%d.%m.%Y %H:%M:%S")
g["p"]=g.t-pd.to_timedelta((g.t>="2026-10-25").map({True:67,False:7}),unit="min"); g["PRG"]=g.PRG.fillna("")
# A) from the log alone: which drawings have a rework program, and how hot were the last 10 cutting minutes of OP20?
op=g[g.PRG.str.endswith("_OP20")&(g.AI_016>0)]; na=set(g[g.PRG.str.endswith("_NA")].PRG.str[:6])
last=op.groupby("PRG").tail(10).groupby("PRG").agg(T=("AI_018","mean"),end=("p","max")).reset_index(); last["d"]=last.PRG.str[:6]; last["rework"]=last.d.isin(na)
last=last[~last.d.isin(["WK4470","WK4639","DH3481","DH3370"])]
print("A) log alone: parts",len(last),"with a rework program",int(last.rework.sum()))
for a in (29.95,30.0): print("   limit %.2f: below %d parts, %d reworked | at or above %d parts, %d reworked"%(a,(last["T"]<a).sum(),last[last["T"]<a].rework.sum(),(last["T"]>=a).sum(),last[last["T"]>=a].rework.sum()))
n=last[last.end>="2026-11-09"]; print("   only from 9 Nov: below 30.0 %d parts, %d reworked | above %d, %d"%((n["T"]<30).sum(),n[n["T"]<30].rework.sum(),(n["T"]>=30).sum(),n[n["T"]>=30].rework.sum()))
print("   coolest reworked part %.2f, hottest not reworked:"%last[last.rework]["T"].min(),last[~last.rework].nlargest(4,"T")[["d","T"]].round(2).values.tolist())
# B) from the MES alone: heads and holders that go measuring room -> CNC 3
b=pd.read_csv(B+"MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv",sep=";",encoding="latin-1"); b["t"]=pd.to_datetime(b.Buchung,format="%d.%m.%Y %H:%M"); b=b.reset_index()
k=b[b.Bezeichnung.isin(["Werkzeugkopf","Dornhalter"])&(b.Art=="AN")&b.Platz.isin(["MESSR","BAZ3","BAZ1"])].sort_values(["FA-Nr","t","index"]); k["prev"]=k.groupby("FA-Nr").Platz.shift()
r=k[(k.Platz=="BAZ3")&(k.prev=="MESSR")]; print("B) MES alone: returns",len(r),"parts",r["FA-Nr"].nunique(),"first",r.t.min(),"| by part name",r.drop_duplicates("FA-Nr").Bezeichnung.value_counts().to_dict())
# C) flow and head
g["day"]=g.p.dt.date; f=g[g.ST!=9]; s0=pd.Timestamp("2026-10-29 10:10"); s1=pd.Timestamp("2026-10-29 12:20")
print("C) flow: before %.2f | morning of 29 Oct %.2f | first hour after %.2f | today %.2f"%(f[f.p<"2026-10-29"].AI_022.mean(),f[(f.p>="2026-10-29")&(f.p<s0)].AI_022.mean(),f[(f.p>=s1)&(f.p<s1+pd.Timedelta("1h"))].AI_022.mean(),f[f.p>="2026-11-20"].AI_022.mean()))
print("   head: hottest before %.1f, since %.1f | inlet %.2f / %.2f"%(g[g.p<"2026-10-29"].AI_018.max(),g[g.p>=s1].AI_018.max(),g[g.p<"2026-10-29"].AI_021.mean(),g[g.p>="2026-11-09"].AI_021.mean()))
m=[l for l in open(B+"Machine data/MELDUNGEN_BAZ3_EXPORT.txt") if re.search(r"\s7041\s",l)]; print("   7041:",len(m),"first",m[0].split()[:2])
print("   rework minutes",int(g.PRG.str.endswith("_NA").sum()),"= %.1f h"%(g.PRG.str.endswith("_NA").sum()/60))
