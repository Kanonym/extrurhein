# Two charts for the report. Colours from the plugin's house style: blue = machine reading, red = sent back, grey = not sent back.
import pickle, datetime as dt, statistics as s, collections, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.dates as md
from matplotlib.lines import Line2D
plt.rcParams.update({"font.family":"Liberation Sans","font.size":9.5,"axes.edgecolor":"#9AA0A6","axes.linewidth":0.8,"xtick.color":"#4A4F55","ytick.color":"#4A4F55","text.color":"#1A1D21","axes.labelcolor":"#4A4F55"})
INK,BLUE,RED,GREY,LINE="#1A1D21","#1F5C8B","#A93226","#8A9097","#D6D9DD"
W="/srv/desk/a/scratch/"
L,runs=pickle.load(open(W+"log.pkl","rb")); rows=pickle.load(open(W+"rows.pkl","rb")); X=pickle.load(open(W+"fig_extra.pkl","rb"))
SW=dt.datetime(2026,10,25,3)
plant=lambda t:t-dt.timedelta(minutes=7 if t<SW else 67)
T=lambda r:r["head_slow"] if r["head_slow"] else r["head_end"]
def clean(ax):
    for k in("top","right"): ax.spines[k].set_visible(False)
    ax.grid(axis="y",color=LINE,lw=0.7); ax.set_axisbelow(True); ax.tick_params(length=3)
# ---- chart 1
fig,(a,b)=plt.subplots(2,1,figsize=(7.1,4.7),sharex=True,gridspec_kw=dict(hspace=0.28))
x=[dt.datetime.combine(k[0],dt.time(8 if (k[1]=="a" and k[0]==dt.date(2026,10,29)) else 16 if k[1]=="b" else 14)) for k,v in X["D"]]; y=[v for k,v in X["D"]]
i=[k for k,_ in X["D"]].index((dt.date(2026,10,29),"b"))
a.plot(x[:i],y[:i],"-o",color=BLUE,ms=3.6,lw=1.6); a.plot(x[i:],y[i:],"-o",color=BLUE,ms=3.6,lw=1.6); a.plot(x[i-1:i+1],y[i-1:i+1],":",color=BLUE,lw=1.2)
a.axhline(X["l"],color=GREY,lw=0.9,ls="--"); a.text(dt.datetime(2026,11,21,2),X["l"]+0.25,"lower control limit %.1f"%X["l"],ha="right",va="bottom",color="#4A4F55",fontsize=8.5)
a.set_ylim(9,23.5); a.set_ylabel("l/min"); a.set_title("Cooling flow of the spindle, mean per day",loc="left",fontsize=10,fontweight="bold",color=INK); clean(a)
a.text(x[-1],y[-1]-0.45,"%.1f"%y[-1],ha="center",va="top",color=BLUE,fontweight="bold"); a.text(x[0],y[0]+0.7,"%.1f"%y[0],ha="center",va="bottom",color=BLUE,fontweight="bold")
pk=collections.OrderedDict()
for r in L: pk[plant(r["t"]).date()]=max(pk.get(plant(r["t"]).date(),0),r["head"])
px=[dt.datetime.combine(k,dt.time(14)) for k in pk if k!=dt.date(2026,10,19)]; py=[v for k,v in pk.items() if k!=dt.date(2026,10,19)]
b.plot(px,py,"-o",color=BLUE,ms=3.6,lw=1.6); b.set_ylim(25,34.5); b.set_ylabel("°C"); b.set_title("Hottest spindle head of the day",loc="left",fontsize=10,fontweight="bold",color=INK); clean(b)
j=max(range(len(py)),key=lambda q:py[q]); b.text(px[j],py[j]+0.3,"%.1f"%py[j],ha="center",va="bottom",color=BLUE,fontweight="bold"); b.text(px[0],py[0]+0.35,"%.1f"%py[0],ha="center",va="bottom",color=BLUE,fontweight="bold")
for ax in(a,b):
    ax.axvline(dt.datetime(2026,10,29,11,15),color=INK,lw=1.1); ax.axvspan(dt.datetime(2026,11,9),dt.datetime(2026,11,21),color=RED,alpha=0.07,lw=0)
a.text(dt.datetime(2026,10,29,16),22.6,"service\n29 Oct",va="top",ha="left",fontsize=8.5)
a.text(dt.datetime(2026,11,15),23.1,"parts sent back",va="top",ha="center",fontsize=8.5,color=RED)
b.xaxis.set_major_locator(md.WeekdayLocator(byweekday=md.MO)); b.xaxis.set_major_formatter(md.DateFormatter("%-d %b")); b.set_xlim(dt.datetime(2026,10,4,6),dt.datetime(2026,11,21,6))
fig.savefig(W+"chart1.png",dpi=220,bbox_inches="tight",facecolor="white"); plt.close(fig)
# ---- chart 2
fig,a=plt.subplots(figsize=(7.1,3.7)); op=[r for r in rows if r["kind"]=="OP20" and r["fa"] and r["prg"]!="WK4639_OP20"]
for r in op:
    c,f,z=(RED,RED,3) if r["res"]=="sent back" else (GREY,"#C3C8CD",2) if r["res"]=="no return booked" else (INK,"white",4)
    a.plot(r["end"],T(r),"o" if r["prg"][:2]=="WK" else "D",ms=6.3 if r["prg"][:2]=="WK" else 5.2,mec=c,mfc=f,mew=1,zorder=z)
a.axhline(30,color=INK,lw=1); a.text(dt.datetime(2026,10,4,12),30.12,"30 °C",va="bottom",ha="left",fontsize=9,fontweight="bold")
a.axvline(dt.datetime(2026,10,29,11,15),color=INK,lw=1.1); a.text(dt.datetime(2026,10,28,20),33.4,"service 29 Oct",ha="right",va="top",fontsize=8.5)
lab={"WK4619_OP20":(-7,5,"right"),"DH3512_OP20":(26,-9,"left"),"DH3516_OP20":(6,-12,"left"),"DH3370_OP20":(-7,-3,"right")}
for r in op:
    if r["prg"] in lab: q=lab[r["prg"]]; a.annotate(r["prg"][:2]+"-"+r["prg"][2:6],(r["end"],T(r)),xytext=q[:2],textcoords="offset points",ha=q[2],fontsize=8,color="#4A4F55",arrowprops=dict(arrowstyle="-",color=GREY,lw=0.6,shrinkA=0,shrinkB=3) if r["prg"]=="DH3512_OP20" else None)
ov=[r for r in op if r["prg"] in("DH3510_OP20","WK4628_OP20","DH3515_OP20","DH3368_OP20")]
for r in ov: a.plot([dt.datetime(2026,11,14,4),r["end"]],[23.9,T(r)],color=GREY,lw=0.6,zorder=1)
a.text(dt.datetime(2026,11,14,4),23.2,"finished early in the morning,\nhead cool: none came back",fontsize=8.5,color="#4A4F55",ha="center",va="center",bbox=dict(fc="white",ec="none",pad=1.5))
a.set_ylabel("spindle head at the last tool, °C"); a.set_ylim(22,34); clean(a); a.xaxis.set_major_locator(md.WeekdayLocator(byweekday=md.MO)); a.xaxis.set_major_formatter(md.DateFormatter("%-d %b")); a.set_xlim(dt.datetime(2026,10,4,6),dt.datetime(2026,11,22,6))
h=[Line2D([],[],marker="o",ls="",mec=RED,mfc=RED,ms=6),Line2D([],[],marker="o",ls="",mec=GREY,mfc="#C3C8CD",ms=6),Line2D([],[],marker="o",ls="",mec=INK,mfc="white",ms=6),Line2D([],[],marker="D",ls="",mec=GREY,mfc="white",ms=5)]
a.legend(h,["sent back","not sent back","no result yet","diamond = mandrel holder, circle = die head"],loc="lower center",bbox_to_anchor=(0.5,1.0),ncol=4,frameon=False,fontsize=8.5,handletextpad=0.2,columnspacing=1.2)
fig.savefig(W+"chart2.png",dpi=220,bbox_inches="tight",facecolor="white")
print("chart1.png and chart2.png written;",len(op),"parts drawn;",sum(r["res"]=="sent back" for r in op),"red")
