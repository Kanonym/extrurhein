# Control checks: order change without a steel change; all recorded factors in one model; age of each source.
import sys; sys.path.insert(0, '/srv/desk/aa/scratch')
from load import *
import numpy as np, statsmodels.api as sm
from scipy import stats
d = joined(); um = 1000
print('=== ORDER CHANGE WITHOUT STEEL CHANGE ===')
for k, n in ((False,'stock'), (True,'Canada')):
    x = d[d.canada == k].reset_index(drop=True); i = [j for j in range(1, len(x)) if x.order_p[j] != x.order_p[j-1]]
    st = [x['mean'][j:j+6].mean()-x['mean'][max(0,j-6):j].mean() for j in i]
    print(f'{n}: {len(i)} changes to the next order with the same steel; step (6 axles after minus 6 before), um:', [round(s*um,1) for s in st], '| mean %.1f' % (np.mean(st)*um))
b = [g for _, g in d.groupby('block')]
st = [b[i]['mean'].head(6).mean()-b[i-1]['mean'].tail(6).mean() for i in range(1, len(b))]
print('steel changes, same arithmetic: to Canada min %.1f max %.1f | back to stock min %.1f max %.1f um' % (min(st[0::2])*um, max(st[0::2])*um, min(st[1::2])*um, max(st[1::2])*um))
f1 = d[(d.in_block == 1) & d.canada]['mean']; f0 = d[(d.in_block == 1) & ~d.canada & (d.block > 1)]['mean']
print('smallest first axle after a switch to Canada %.4f | biggest first axle after a switch back %.4f' % (f1.min(), f0.max()))
l = d.groupby('block').agg(c=('canada','first'), load=('load','mean')); print('block mean load: Canada min %.1f max %.1f | stock min %.1f max %.1f' % (l[l.c].load.min(), l[l.c].load.max(), l[~l.c].load.min(), l[~l.c].load.max()))
l1 = d[(d.in_block == 1)]; print('load of the first axle after a switch: to Canada mean %.1f | back to stock mean %.1f' % (l1[l1.canada].load.mean(), l1[~l1.canada & (l1.block > 1)].load.mean()))
print('\n=== ALL RECORDED FACTORS IN ONE MODEL (size in um) ===')
e = d[d.person.isin(['4109','4118'])].copy()      # persons 4127/4133 made Canada axles only, they cannot be compared
X = pd.DataFrame({'new steel': e.canada.astype(float), 'spindle load, per point': e.load-e.load.mean(), 'insert, per 10 axles': e.on_insert/10, 'waiting time before measuring, per 10 min': e.delay/10, 'clock, per hour': e.hour, 'person 4118 against 4109': (e.person=='4118').astype(float), 'day, per day since 16.11.': (e.made-e.made.min()).dt.total_seconds()/86400})
r = sm.OLS(e['mean']*um, sm.add_constant(X)).fit(); ci = r.conf_int()
for k in X: print(f'{k:44s} {r.params[k]:+6.2f} um (95% {ci.loc[k,0]:+.2f} to {ci.loc[k,1]:+.2f})  p={r.pvalues[k]:.2g}')
print('n=%d, share of the variation explained %.0f %%; by the steel alone %.0f %%' % (len(e), 100*r.rsquared, 100*sm.OLS(e['mean'], sm.add_constant(X[['new steel']])).fit().rsquared))
print('\n=== AGE OF THE SOURCES (last saved, from the file properties) ===')
import openpyxl
for rel in ('Maintenance/Wartung_DREH4_2026.xlsx','Planning/Auftraege_AL-2207.xlsx'):
    print(rel, openpyxl.load_workbook(ROOT/rel).properties.modified)
import zipfile
z = zipfile.ZipFile(ROOT/'Quality/8D-2024-017_Werkzeugkopf_Bohrungslage.docx'); print('8D parts:', [n for n in z.namelist() if 'media' in n or 'comment' in n or 'foot' in n] or 'no pictures, comments or footnotes')
t = z.read('word/document.xml').decode(); print('tracked changes in the 8D:', '<w:ins ' in t or '<w:del ' in t)
