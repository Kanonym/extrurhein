"""Figure 1 of the report: cooling flow (top) and head temperature at the end of every run (bottom), same date axis, plant time."""
from parts import *
import json, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.dates as md
plt.rcParams.update({'font.family':['Liberation Sans','DejaVu Sans'],'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#9AA1A9','axes.linewidth':.8,'xtick.color':'#4A5058','ytick.color':'#4A5058','text.color':'#1A1D21'})
INK,MUTE,ACC,BAD,OPEN,LINE='#1A1D21','#6B7480','#1F5C8B','#A93226','#A8641A','#D6D9DD'
X=json.load(open('figures.json'))['X']; L=log_plant(); R=pd.read_pickle('runs.pkl'); sv=pd.Timestamp('2026-10-29 11:15')
a=L[(L.t<'2026-10-29 10:10')].groupby('d').flow.median(); b=L[(L.t>='2026-10-29 12:20')].groupby('d').flow.median()
xa=[d+pd.Timedelta(hours=14) for d in a.index]; xa[-1]=pd.Timestamp('2026-10-29 08:00'); xb=[d+pd.Timedelta(hours=14) for d in b.index]; xb[0]=pd.Timestamp('2026-10-29 16:00')
fig,(p,q)=plt.subplots(2,1,figsize=(6.7,5.5),dpi=220,sharex=True,gridspec_kw={'height_ratios':[1,1.35],'hspace':.28})
p.axhspan(float(X['f_lcl']),float(X['f_ucl']),color='#E8EBEE',lw=0); p.text(pd.Timestamp('2026-11-20 20:00'),float(X['f_ucl'])+.4,'normal range before the service',ha='right',va='bottom',color=MUTE,fontsize=8)
for x,y in ((xa,a),(xb,b)): p.plot(x,y.values,color=ACC,lw=2,marker='o',ms=4.5,mec='white',mew=.8)
p.set_ylim(0,25); p.set_yticks([0,5,10,15,20]); p.grid(axis='y',color=LINE,lw=.6); p.set_axisbelow(True)
p.set_title('Cooling flow through the spindle, l/min (one point per working day)',loc='left',fontsize=9.5,fontweight='bold',color=INK,pad=8)
p.annotate(f"{X['flow_today']} today",(xb[-1],b.iloc[-1]),xytext=(6,-14),textcoords='offset points',ha='right',fontsize=8.5)
p.text(sv+pd.Timedelta(hours=10),1.2,'service of the cooling unit, 29 Oct',fontsize=8.5,color=INK,ha='left')
for r,mk,fc,ec,s,lab in (('bad','D',BAD,'white',30,'hole out of position'),('ok','o','white','#4A5560',22,'hole good'),('open','^','white',OPEN,40,'no result yet')):
    d=R[R.res==r]; q.scatter(d.b,d.h_last30,marker=mk,facecolor=fc,edgecolor=ec,s=s,lw=1.1 if r!='bad' else .7,zorder={'bad':3,'ok':4,'open':5}[r],label=f'{lab} ({len(d)})')
q.axhline(30,color=INK,lw=1,ls=(0,(4,3)),zorder=1); q.text(pd.Timestamp('2026-10-04 20:00'),30.15,'30 °C',fontsize=8.5,va='bottom')
q.set_ylim(21.5,34.5); q.set_yticks([22,24,26,28,30,32,34]); q.grid(axis='y',color=LINE,lw=.6); q.set_axisbelow(True)
q.set_title('Spindle head temperature at the end of each program, °C (one mark per run)',loc='left',fontsize=9.5,fontweight='bold',color=INK,pad=8)
q.legend(loc='upper left',bbox_to_anchor=(-.01,-.09),frameon=False,fontsize=8.5,handletextpad=.3,ncol=3,columnspacing=1.6)
for ax in (p,q): ax.axvline(sv,color=INK,lw=1)
q.set_xlim(pd.Timestamp('2026-10-04 12:00'),pd.Timestamp('2026-11-21 06:00')); q.xaxis.set_major_locator(md.WeekdayLocator(byweekday=0)); q.xaxis.set_major_formatter(md.DateFormatter('%-d %b')); p.tick_params(length=3); q.tick_params(length=3)
fig.savefig('figure1.png',bbox_inches='tight',facecolor='white'); print('figure1.png written;',(R.res=='ok').sum(),'good',(R.res=='bad').sum(),'bad',(R.res=='open').sum(),'open')
