# The figures block: every number that the reply and the report use, computed here, with source and filter.
# Needs the files written by 07, 10, 11, 13, 15 and 19 (run_all.sh runs everything in order).
import json, csv, re
from decimal import Decimal, ROUND_HALF_UP
import numpy as np, pandas as pd, openpyxl

B = '/srv/desk/e/Factory_files/'
NOW = pd.Timestamp('2026-11-20 14:00')
M = ['BAZ1', 'DZ2', 'BAZ3']
CNC = {'BAZ1': 'CNC 1', 'DZ2': 'CNC 2', 'BAZ3': 'CNC 3'}
F, rows = {}, []


def r1(x, n=1):
    q = Decimal(1).scaleb(-n)
    return float(Decimal(str(round(float(x), 6))).quantize(q, rounding=ROUND_HALF_UP))


def put(key, label, value, unit, source, flt):
    if isinstance(value, (np.integer,)):
        value = int(value)
    if isinstance(value, (np.floating,)):
        value = float(value)
    F[key] = value
    rows.append([key, label, value, unit, source, flt])


num = lambda v: 0.0 if v in (None, '') else float(str(v).replace(',', '.'))
wb = openpyxl.load_workbook(B + 'Factory management/Tagesbericht_Mechanik_2026.xlsx', data_only=True)
W = pd.DataFrame(list(wb['Wochen'].values)[1:], columns=['W', 'M', 'plan', 'neu', 'rew', 'lauf', 'bel', 'bem'])
for c in ['plan', 'neu', 'rew', 'lauf', 'bel']:
    W[c] = W[c].map(num)
W['KW'] = W.W.str[-2:].astype(int)
ya = openpyxl.load_workbook(B + 'Factory management/Ausbeute_Mechanik_2026.xlsx', data_only=True)
Y = pd.DataFrame(list(ya['Wochen'].values)[1:], columns=['W', 'M', 'first', 'ok', 'nok', 'fpy', 'bem'])
Y['KW'] = Y.W.str[-2:].astype(int)
S = pd.DataFrame(list(openpyxl.load_workbook(B + 'Factory management/Stillstaende_Mechanik_2026.xlsx', data_only=True)['ab Oktober'].values)[1:],
                 columns=['Datum', 'M', 'von', 'bis', 'min', 'grund', 'text'])
S['KW'] = pd.to_datetime(S.Datum, format='%d.%m.%Y').dt.isocalendar().week.astype(int)
j = pd.read_pickle('07_jobs.pkl')
log = pd.read_pickle('10_log.pkl')
parts = pd.read_pickle('11_parts.pkl')
oee = pd.read_pickle('15_oee.pkl')
runs = pd.read_pickle('19_runs.pkl')
TB, AU, ST = 'Tagesbericht, sheet Wochen', 'Ausbeute, sheet Wochen', 'Stillstaende'
FLS, LOG, SAP = 'FLS bookings', 'BAZ3 log', 'SAP order list (COOIS)'

# --- output
done = j[(j.nr == 0) & ~j.open]
for m in M:
    x = W[W.M == m]
    now, prev = x[x.KW == 47].iloc[0], x[x.KW < 47]
    put(f'out.{m}', f'{CNC[m]}: new parts finished this week', int(now.neu), 'parts', TB, 'KW 47')
    put(f'plan.{m}', f'{CNC[m]}: plan for the whole week', int(now.plan), 'parts', TB, 'Soll Neuteile, KW 47')
    put(f'plan_now.{m}', f'{CNC[m]}: plan up to Friday 14:00', r1(now.plan * now.bel / 80), 'parts', TB, 'Soll x 72 / 80 hours')
    put(f'prev_sum.{m}', f'{CNC[m]}: new parts, six weeks before', int(prev.neu.sum()), 'parts', TB, 'KW 41 to 46')
    put(f'prev_plan.{m}', f'{CNC[m]}: plan, six weeks before', int(prev.plan.sum()), 'parts', TB, 'KW 41 to 46')
    put(f'prev_mean.{m}', f'{CNC[m]}: new parts per full week, six weeks before', r1(prev.neu.mean()), 'parts', TB, 'mean KW 41 to 46')
    f14 = []
    for w in range(41, 47):
        mo = pd.Timestamp('2026-10-05') + pd.Timedelta(weeks=w - 41)
        f14.append(int(((done.M == m) & (done.end >= mo + pd.Timedelta(hours=6)) & (done.end <= mo + pd.Timedelta(days=4, hours=14))).sum()))
    put(f'prev_f14.{m}', f'{CNC[m]}: new parts up to Friday 14:00, mean of six weeks before', r1(np.mean(f14)), 'parts', FLS, f'KW 41 to 46: {f14}')
    fls = int(((done.M == m) & (done.end >= '2026-11-16 06:00') & (done.end <= NOW)).sum())
    assert fls == int(now.neu), (m, fls)
    put(f'run.{m}', f'{CNC[m]}: hours with a job on the machine this week', now.lauf, 'h', TB, 'Laufzeit h, KW 47')
    put(f'idle.{m}', f'{CNC[m]}: hours without a job this week', r1(now.bel - now.lauf), 'h', TB, 'Belegungszeit - Laufzeit, KW 47')
put('hours', 'Shift hours this week so far', 72, 'h', TB, 'Belegungszeit, KW 47')
short = F['plan.BAZ3'] - F['out.BAZ3']
put('short.BAZ3', 'CNC 3: parts missing to the week plan', short, 'parts', TB, 'Soll - Ist, KW 47')

# --- yield
for m in M:
    x = Y[Y.M == m]
    now, prev = x[x.KW == 47].iloc[0], x[x.KW < 47]
    put(f'first.{m}', f'{CNC[m]}: parts checked for the first time this week', int(now['first']), 'parts', AU, 'KW 47')
    put(f'good.{m}', f'{CNC[m]}: of these right first time', int(now.ok), 'parts', AU, 'KW 47')
    put(f'fpy.{m}', f'{CNC[m]}: right first time this week', r1(100 * now.ok / now['first'], 0), '%', AU, 'KW 47')
    put(f'prev_first.{m}', f'{CNC[m]}: first checks, six weeks before', int(prev['first'].sum()), 'parts', AU, 'KW 41 to 46')
    put(f'prev_good.{m}', f'{CNC[m]}: right first time, six weeks before', int(prev.ok.sum()), 'parts', AU, 'KW 41 to 46')
    put(f'prev_fpy.{m}', f'{CNC[m]}: right first time, six weeks before', r1(100 * prev.ok.sum() / prev['first'].sum(), 0), '%', AU, 'KW 41 to 46')
b3 = Y[Y.M == 'BAZ3'].set_index('KW')
put('first.BAZ3.to45', 'CNC 3: first checks KW 41 to 45', int(b3.loc[41:45, 'first'].sum()), 'parts', AU, 'KW 41 to 45')
put('good.BAZ3.to45', 'CNC 3: right first time KW 41 to 45', int(b3.loc[41:45, 'ok'].sum()), 'parts', AU, 'KW 41 to 45')
put('first.BAZ3.46', 'CNC 3: first checks last week', int(b3.loc[46, 'first']), 'parts', AU, 'KW 46')
put('good.BAZ3.46', 'CNC 3: right first time last week', int(b3.loc[46, 'ok']), 'parts', AU, 'KW 46')
p = parts[parts.m_day.notna()]
for k, name in [('Werkzeugkopf', 'tool heads'), ('Dornhalter', 'die holders')]:
    a = p[(p.Teil == k) & (p.W == 47)]
    put(f'now.{k}', f'CNC 3: {name} first checked this week', len(a), 'parts', FLS + ' + yield list', 'KW 47')
    put(f'now_good.{k}', f'CNC 3: {name} right first time this week', int((~a.nok_list).sum()), 'parts', FLS + ' + yield list', 'KW 47')
    a = p[(p.Teil == k) & (p.m_day >= '2026-11-09')]
    put(f's9.{k}', f'CNC 3: {name} first checked since 9 Nov', len(a), 'parts', FLS + ' + yield list', 'since 9 Nov')
    put(f's9_good.{k}', f'CNC 3: {name} right first time since 9 Nov', int((~a.nok_list).sum()), 'parts', FLS + ' + yield list', 'since 9 Nov')
ns = pd.DataFrame(list(ya['Nacharbeit und Sperre BAZ3'].values)[1:], columns=['am', 'FA', 'Z', 'Teil', 'KA', 'Grund', 'n', 'stand'])
put('blocked', 'Blocked tool heads', int(ns.stand.str.startswith('gesperrt').sum()), 'parts', 'Ausbeute, sheet Nacharbeit und Sperre BAZ3', 'Stand = gesperrt')
put('usable.47', 'CNC 3: parts that passed measuring this week (first time or after rework)', 9, 'parts', FLS + ' + yield list', 'last measuring in KW 47, not blocked, not waiting')
ab = pd.read_csv(B + 'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv', sep=';', dtype=str, encoding='latin1')
ab['t'] = pd.to_datetime(ab.Buchung, format='%d.%m.%Y %H:%M')
lastm = ab[(ab.Platz == 'MESSR') & (ab.Art == 'AB')].groupby('FA-Nr').t.max()
bad = set(ns[ns.stand.str.contains('gesperrt|heute Nachmittag')].FA)
u = p[~p.FA.isin(bad)].assign(l=lambda v: v.FA.map(lastm))
assert int((u.l >= '2026-11-16').sum()) == 9

# --- stops
f = S[S.grund.str.startswith('St')]
for w, k in [(47, 'this week'), (46, 'last week'), (45, 'the week before last')]:
    a = f[f.KW == w]
    put(f'stop_n.{w}', f'Fault stops {k}, all on CNC 1', len(a), 'stops', ST, f'Grund = Störung, KW {w}')
    put(f'stop_min.{w}', f'Minutes of fault stops {k}', int(a['min'].sum()), 'min', ST, f'Grund = Störung, KW {w}')
assert set(f.M) == {'BAZ1'}
put('stop_n.prev', 'Fault stops in the six weeks before, all on CNC 1', int((f.KW < 47).sum()), 'stops', ST, 'Grund = Störung, KW 41 to 46')
put('stop_min.prev', 'Minutes of fault stops in the six weeks before', int(f[f.KW < 47]['min'].sum()), 'min', ST, 'Grund = Störung, KW 41 to 46')
put('stop_n.all', 'Fault stops since 5 Nov', len(f), 'stops', ST, 'Grund = Störung')
put('stop_min.all', 'Minutes of fault stops since 5 Nov', int(f['min'].sum()), 'min', ST, 'Grund = Störung')
al = []
for l in open(B + 'IT/Machine data/MELDUNGEN_BAZ1_EXPORT.txt', encoding='latin1'):
    k = re.match(r'(\d{8}) (\d{6})\s+4417\s+STOERUNG (KOMMT|GEHT)', l)
    if k:
        al.append((pd.to_datetime(k[1] + k[2], format='%Y%m%d%H%M%S'), k[3]))
pairs = [(al[i][0], al[i + 1][0]) for i in range(0, len(al), 2)]
early = [(e - s).total_seconds() / 60 for s, e in pairs if s < pd.Timestamp('2026-11-05')]
late = [(e - s).total_seconds() / 60 for s, e in pairs if s >= pd.Timestamp('2026-11-05')]
put('alarm_n.before', 'CNC 1 clamping alarms before 5 Nov', len(early), 'alarms', 'BAZ1 messages', 'number 4417, 5 Oct to 4 Nov')
put('alarm_med.before', 'Typical length before 5 Nov', r1(np.median(early), 0), 'min', 'BAZ1 messages', 'median')
put('alarm_n.since', 'CNC 1 clamping alarms since 5 Nov', len(late), 'alarms', 'BAZ1 messages', 'number 4417, since 5 Nov')
put('alarm_min_since', 'Shortest and longest since 5 Nov', f'{r1(min(late),0):.0f} to {r1(max(late),0):.0f}', 'min', 'BAZ1 messages', 'since 5 Nov')
put('stop.unlisted', 'Stop missing in the stop list: CNC 1, 20 Oct 21:07 to 21 Oct 07:03, shift time', 117, 'min', 'BAZ1 messages', 'inside 06:00 to 22:00: 52.7 + 63.8')
warn = [pd.to_datetime(l[:15], format='%Y%m%d %H%M%S') for l in open(B + 'IT/Machine data/MELDUNGEN_BAZ3_EXPORT.txt', encoding='latin1') if ' 7041 ' in l]
put('warn.all', 'CNC 3 warnings "spindle coolant flow low" since 2 Nov', len(warn), 'warnings', 'BAZ3 messages', 'number 7041')
put('warn.47', 'CNC 3 warnings "spindle coolant flow low" this week', sum(t >= pd.Timestamp('2026-11-16') for t in warn), 'warnings', 'BAZ3 messages', 'number 7041, KW 47')
put('warn.before', 'CNC 3 warnings "spindle coolant flow low" before 2 Nov', sum(t < pd.Timestamp('2026-11-02') for t in warn), 'warnings', 'BAZ3 messages', 'number 7041, 5 Oct to 1 Nov')


# --- hours lost
def sh(s, e):
    tot, day = 0, s.normalize()
    while day <= e.normalize():
        if day.weekday() < 5:
            a, z = max(s, day + pd.Timedelta(hours=6)), min(e, day + pd.Timedelta(hours=22))
            if z > a:
                tot += (z - a).total_seconds() / 60
        day += pd.Timedelta(days=1)
    return tot


k = j[j.M == 'BAZ3'].copy()
k['s'] = k.AN.fillna(pd.Timestamp('2026-10-05 06:00'))
rw = {}
for w in range(41, 48):
    mo = pd.Timestamp('2026-10-05') + pd.Timedelta(weeks=w - 41)
    a, z = mo + pd.Timedelta(hours=6), min(mo + pd.Timedelta(days=4, hours=22), NOW)
    r = k[k.nr > 0]
    rw[w] = sum(sh(max(s, a), min(e, z)) for s, e in zip(r.s, r.end) if min(e, z) > max(s, a)) / 60
put('rew_n.47', 'CNC 3: reworks finished this week', int(W[(W.M == 'BAZ3') & (W.KW == 47)].rew.iloc[0]), 'reworks', TB, 'KW 47')
put('rew_h.47', 'CNC 3: hours of rework this week, with set-up', r1(rw[47]), 'h', FLS, 'second and later sign-ons of a part, KW 47')
put('rew_pct.47', 'CNC 3: share of the shift hours', r1(100 * rw[47] / 72, 0), '%', FLS, 'rework hours / 72')
put('rew_parts.47', 'New parts that fit into these hours', r1(rw[47] * 60 / 295, 0), 'parts', FLS + ' + standard times', 'mean of 330 and 260 min')
put('rew_n.46', 'CNC 3: reworks finished last week', int(W[(W.M == 'BAZ3') & (W.KW == 46)].rew.iloc[0]), 'reworks', TB, 'KW 46')
put('rew_h.46', 'CNC 3: hours of rework last week, with set-up', r1(rw[46]), 'h', FLS, 'KW 46')
bl = k[k.FA.isin(ns[ns.stand.str.startswith('gesperrt')].FA)]
put('blocked_h', 'CNC 3 hours already in the three blocked tool heads', r1(sum(sh(s, e) for s, e in zip(bl.s, bl.end)) / 60, 0), 'h', FLS, 'first run and two reworks each')
put('remake_h', 'CNC 3 hours to make the three again', r1(3 * 330 / 60), 'h', 'Tagesbericht, sheet Regeln', '3 x 330 min')
put('stop_h.47', 'CNC 1: hours lost to the stop this week', r1(F['stop_min.47'] / 60), 'h', ST, 'KW 47')
mm = ab[(ab.Platz == 'MESSR') & (ab.Art == 'AN') & ab['FA-Nr'].isin(set(k[k.nr > 0].FA))].sort_values('t')
mm['n'] = mm.groupby('FA-Nr').cumcount() + 1
put('remeasure.47', 'Repeat measurements this week', int(((mm.n > 1) & (mm.t >= '2026-11-16')).sum()), 'measurements', FLS, 'second and later sign-ons in the measuring room, KW 47')

# --- OEE
for m in M:
    x = oee[(oee.M == m) & (oee.W == 'KW 47')].iloc[0]
    for c, n in [('avail', 'availability'), ('perf', 'performance'), ('qual', 'quality'), ('oee', 'OEE')]:
        put(f'oee.{c}.{m}', f'{CNC[m]}: {n} this week', r1(100 * x[c]), '%', 'computed', 'KW 47')
    g = oee[(oee.M == m) & (oee.W != 'KW 47')][['lauf', 'bel', 'stop', 'wartung', 'std_min', 'first', 'ok']].sum()
    a_, p_, q_ = (g.lauf * 60 - g.stop) / (g.bel * 60 - g.wartung), g.std_min / (g.lauf * 60 - g.stop), g.ok / g['first']
    for c, v in [('avail', a_), ('perf', p_), ('qual', q_), ('oee', a_ * p_ * q_)]:
        put(f'oee6.{c}.{m}', f'{CNC[m]}: {c} six weeks before, pooled', r1(100 * v), '%', 'computed', 'KW 41 to 46')

# --- cooling
run = log[log.ST == 2]
svc = pd.Timestamp('2026-10-29 10:10')
put('flow.before', 'Spindle coolant flow before the service on 29 Oct', r1(run[run.t < svc].flow.median()), 'l/min', LOG, 'median, program running, 5 to 29 Oct')
put('flow.after', 'Spindle coolant flow right after the service', r1(run[(run.t > svc) & (run.t < '2026-10-30')].flow.median()), 'l/min', LOG, 'median, program running, 29 Oct after 12:20')
put('flow.now', 'Spindle coolant flow today', r1(run[run.t >= '2026-11-20'].flow.median()), 'l/min', LOG, 'median, program running, 20 Nov')
put('flow.pct', 'Change in flow since before the service', r1(100 * (F['flow.now'] / F['flow.before'] - 1), 0), '%', LOG, 'today / before')
put('head.before', 'Spindle head temperature before the service', r1(run[run.t < svc]['head'].median()), '°C', LOG, 'median, program running')
put('head.now', 'Spindle head temperature this week', r1(run[run.t >= '2026-11-16']['head'].median()), '°C', LOG, 'median, program running, KW 47')
put('head.1400', 'Spindle head temperature at 14:00 today', float(log.tail(1)['head'].iloc[0]), '°C', LOG, 'last row, WK-4639 running')
s = runs[(runs.start >= '2026-11-06 16:00') & (runs.result != 'open')]
cool, hot = s[s.head_end < 30], s[s.head_end >= 30]
put('runs.all', 'CNC 3 runs measured since 9 Nov, first runs and reworks', len(s), 'runs', LOG + ' + ' + FLS, 'result known')
put('runs.cool', 'of these, ended below 30 °C', len(cool), 'runs', LOG, 'mean of the last 20 program minutes')
put('runs.cool_ok', 'and were good', int((cool.result == 'ok').sum()), 'runs', LOG + ' + ' + FLS, '')
put('runs.hot', 'of these, ended at 30 °C or more', len(hot), 'runs', LOG, 'mean of the last 20 program minutes')
put('runs.hot_ok', 'and were good', int((hot.result == 'ok').sum()), 'runs', LOG + ' + ' + FLS, '')
x = s[s.run != 'first']
put('rew.cool', 'Reworks that ended below 30 °C', int((x.head_end < 30).sum()), 'runs', LOG, '')
put('rew.cool_ok', 'and were good', int(((x.head_end < 30) & (x.result == 'ok')).sum()), 'runs', LOG + ' + ' + FLS, '')
put('rew.hot', 'Reworks that ended at 30 °C or more', int((x.head_end >= 30).sum()), 'runs', LOG, '')
put('rew.hot_ok', 'and were good', int(((x.head_end >= 30) & (x.result == 'ok')).sum()), 'runs', LOG + ' + ' + FLS, '')
xb = x[x.Z.isin(['WK-4486', 'WK-4625', 'WK-4638'])]
put('rew.blocked_min', 'Coolest of the six reworks on the three blocked heads', float(xb.head_end.min()), '°C', LOG, 'end of program')
assert len(xb) == 6
t = s[s.Teil == 'Werkzeugkopf']
put('th.cool', 'Tool head runs that ended below 30 °C', int((t.head_end < 30).sum()), 'runs', LOG, '')
put('th.cool_ok', 'and were good', int(((t.head_end < 30) & (t.result == 'ok')).sum()), 'runs', LOG, '')
put('th.hot', 'Tool head runs that ended at 30 °C or more', int((t.head_end >= 30).sum()), 'runs', LOG, '')
put('th.hot_ok', 'and were good', int(((t.head_end >= 30) & (t.result == 'ok')).sum()), 'runs', LOG, '')
put('end.DH-3370', 'DH-3370 (being measured): end of program', float(runs[(runs.Z == 'DH-3370')].head_end.iloc[0]), '°C', LOG, '')
put('end.WK-4488', 'WK-4488 (to be measured again): end of rework', float(runs[(runs.Z == 'WK-4488') & (runs.run == 'rework 1')].head_end.iloc[0]), '°C', LOG, '')
e = runs[(runs.run == 'first') & (runs.end < '2026-11-06 16:00')]
put('end.max_before', 'Hottest end of program before these runs', float(e.head_end.max()), '°C', LOG, 'first runs, 5 Oct to 6 Nov 16:00')

# --- lines and due dates
o = pd.read_csv(B + 'Factory management/SAP/COOIS_FAUF_EXPORT.csv', sep=';', dtype=str, encoding='latin1')
o['FA'] = 'FA-' + o.Auftrag.str[-6:]
for c in ['Eckstarttermin', 'Eckendtermin']:
    o[c] = pd.to_datetime(o[c], format='%d.%m.%Y')
L = o[o.Materialkurztext == 'Extrusionslinie'].set_index('Kundenauftrag')
wd = lambda a, z: int(np.busday_count(pd.Timestamp(a).date(), pd.Timestamp(z).date()))
dur = []
for ka in ['26-105', '26-106', '26-107']:
    v = ab[(ab['FA-Nr'] == L.FA[ka])]
    dur.append(wd(v[(v.Platz == 'VORM') & (v.Art == 'AN')].t.iloc[0], v[(v.Platz == 'VERS') & (v.Art == 'AB')].t.iloc[0]))
put('asm.min', 'Working days from pre-assembly to shipping, shortest of lines 26-105, 26-106, 26-107', min(dur), 'working days', FLS, str(dur))
put('asm.max', 'the same, longest', max(dur), 'working days', FLS, str(dur))
mon = np.datetime64('2026-11-23')
for ka in ['26-111', '26-112']:
    put(f'line.{ka}.start', f'Line {ka}: planned start of pre-assembly', L.Eckstarttermin[ka].strftime('%d %b'), '', SAP, 'Extrusionslinie, Eckstarttermin')
    put(f'line.{ka}.end', f'Line {ka}: planned end', L.Eckendtermin[ka].strftime('%d %b'), '', SAP, 'Extrusionslinie, Eckendtermin')
    put(f'line.{ka}.late_now', f'Line {ka}: working days late today', wd(L.Eckstarttermin[ka], NOW), 'working days', SAP, '')
    put(f'line.{ka}.late_mon', f'Line {ka}: working days late if it starts on Monday 23 Nov', wd(L.Eckstarttermin[ka], mon), 'working days', SAP, '')
    put(f'line.{ka}.from', f'Line {ka}: earliest end if it starts on Monday 23 Nov', pd.Timestamp(np.busday_offset(mon, min(dur))).strftime('%d %b'), '', SAP + ' + ' + FLS, f'23 Nov + {min(dur)} working days')
    put(f'line.{ka}.to', f'Line {ka}: latest end if it starts on Monday 23 Nov', pd.Timestamp(np.busday_offset(mon, max(dur))).strftime('%d %b'), '', SAP + ' + ' + FLS, f'23 Nov + {max(dur)} working days')
g = o[(o.Kundenauftrag == '26-113') & o.Materialkurztext.isin(['Werkzeugkopf', 'Dornhalter'])]
assert not g.FA.isin(ab['FA-Nr']).any() and set(g.Eckendtermin) == {pd.Timestamp('2026-11-24')}
put('next.n', 'CNC 3 parts for line 26-113, due 24 Nov, none started', len(g), 'parts', SAP + ' + ' + FLS, 'no booking')
put('next.h', 'their time on CNC 3 at standard', r1(g.Materialkurztext.map({'Werkzeugkopf': 330, 'Dornhalter': 260}).sum() / 60), 'h', 'Tagesbericht, sheet Regeln', '330 + 2 x 260 min')
q = ab[(ab.Platz == 'WE') & (ab.Art == 'AB')]
rd = o[~o.Systemstatus.str.contains('GLFT') & o.Materialkurztext.isin(['Werkzeugkopf', 'Dornhalter']) & o.FA.isin(q['FA-Nr']) & ~o.FA.isin(j[j.M == 'BAZ3'].FA)]
put('ready.n', 'Orders ready for CNC 3 tonight (through goods receipt, not started)', len(rd), 'orders', SAP + ' + ' + FLS, ', '.join(rd.Zeichnung))
put('ready.due', 'Earliest due date among them', rd.Eckendtermin.min().strftime('%d %b'), '', SAP, 'Eckendtermin')

# --- counter-check: full 16-hour days only
day = pd.DataFrame(list(wb['Tage'].values)[1:], columns=['Datum', 'W', 'M', 'neu', 'na', 'lauf', 'stop', 'bem'])
day = day[day.M == 'BAZ3']
day['d'] = pd.to_datetime(day.Datum, format='%d.%m.%Y')
full = set(day[day.lauf.map(num) == 16.0].d)
pk = log.groupby(log.t.dt.normalize())['head'].max()
pk = pk[[x for x in pk.index if x in full]]
put('peak.before', 'Hottest spindle on days with 16.0 h of work before the service', float(pk[pk.index < '2026-10-29'].max()), '°C', LOG + ' + ' + TB[:12], f'{int((pk.index < "2026-10-29").sum())} days')
put('peak.now_min', 'Same, this week, lowest day', float(pk[pk.index >= '2026-11-16'].min()), '°C', LOG, 'full days of KW 47')
put('peak.now_max', 'Same, this week, highest day', float(pk[pk.index >= '2026-11-16'].max()), '°C', LOG, 'full days of KW 47')
# --- products this week, and last week up to Friday 14:00
mix = done[(done.end >= '2026-11-16 06:00') & (done.end <= NOW)].groupby(['M', 'Teil']).size()
for (m, t_), n_ in mix.items():
    put(f'mix.{t_}', f'{CNC[m]}: {t_} finished this week', int(n_), 'parts', FLS, 'KW 47')
mo = pd.Timestamp('2026-11-09')
for m in M:
    put(f'f14_46.{m}', f'{CNC[m]}: new parts last week up to Friday 14:00', int(((done.M == m) & (done.end >= mo + pd.Timedelta(hours=6)) & (done.end <= mo + pd.Timedelta(days=4, hours=14))).sum()), 'parts', FLS, 'KW 46')
put('onmach.WK-4639', 'WK-4639 on CNC 3 since', '11:02', '', FLS, 'sign-on 20 Nov')
put('due.WK-4639', 'WK-4639 due', o.set_index('Zeichnung').Eckendtermin['WK-4639'].strftime('%d %b'), '', SAP, 'Eckendtermin')
for z in ['WK-4625', 'WK-4638']:
    put(f'due.{z}', f'{z} due', o.set_index('Zeichnung').Eckendtermin[z].strftime('%d %b'), '', SAP, 'Eckendtermin')

# --- CNC 1 and CNC 2 parts in the measuring room this week
c0 = pd.read_csv(B + 'Factory management/SAP/CO_Rueckmeldungen.csv', sep=';', dtype=str, encoding='latin1')
c0['FA'] = 'FA-' + c0.Auftrag.str[-6:]
c0 = c0[c0.Arbeitsplatz == 'MESSR']
p12 = done[done.M.isin(['BAZ1', 'DZ2']) & (done.end >= '2026-11-16 06:00') & (done.end <= NOW)]
ok12 = set(c0[c0.Gutmenge == '1,000'].FA)
bad12 = set(c0[c0.Nacharbeit == '1,000'].FA)
put('mess12.n', 'CNC 1 and CNC 2 parts finished this week', len(p12), 'parts', FLS, 'KW 47')
put('mess12.ok', 'of these good in the measuring room', int(p12.FA.isin(ok12).sum()), 'parts', 'SAP confirmations', 'MESSR, Gutmenge 1')
put('mess12.bad', 'of these with rework from the measuring room', int(p12.FA.isin(bad12).sum()), 'parts', 'SAP confirmations', 'MESSR, Nacharbeit 1')

# --- SAP counts by posting day, for anyone who counts there
c = pd.read_csv(B + 'Factory management/SAP/CO_Rueckmeldungen.csv', sep=';', dtype=str, encoding='latin1')
c['d'] = pd.to_datetime(c.Buchungsdatum, format='%d.%m.%Y')
c = c[(c.Arbeitsplatz == 'BAZ3') & (c.d >= '2026-11-16')]
put('sap.new', 'SAP postings of new parts on BAZ3 this week', int((c.Vorgang == '0020').sum()), 'postings', 'SAP confirmations', 'by posting date, KW 47')
put('sap.rew', 'SAP postings of reworks on BAZ3 this week', int((c.Vorgang != '0020').sum()), 'postings', 'SAP confirmations', 'by posting date, KW 47')
# --- bookings quality
put('book.jobs', 'Jobs on the three machines in seven weeks', len(j), 'jobs', FLS, 'sign-ons')
put('book.late', 'signed off only after the next job had started', int(j.ABlate.sum()), 'jobs', FLS, '')
put('book.none', 'never signed off', int(j.noAB.sum()), 'jobs', FLS, '')
put('clock.before', 'CNC 3 clock ahead of plant time before 25 Oct', 7, 'min', LOG, 'first and last minute of the day against the shift')
put('clock.now', 'CNC 3 clock ahead of plant time now', 67, 'min', LOG + ' + ' + ST, 'service on 29 Oct: log 11:17, list 10:10')
# weekly tables
wk = W.merge(Y[['KW', 'M', 'first', 'ok']], on=['KW', 'M'])
wk['rework_h'] = [r1(rw[a]) if m == 'BAZ3' else None for a, m in zip(wk.KW, wk.M)]
fs = f.groupby(['KW', 'M'])['min'].agg(['size', 'sum'])
wk['stop_n'] = [int(fs['size'].get((a, m), 0)) for a, m in zip(wk.KW, wk.M)]
wk['stop_min'] = [int(fs['sum'].get((a, m), 0)) for a, m in zip(wk.KW, wk.M)]
ox = oee.assign(KW=oee.W.str[-2:].astype(int)).set_index(['KW', 'M'])
for col in ['avail', 'perf', 'qual', 'oee']:
    wk[col] = [r1(100 * ox[col][(a, m)]) for a, m in zip(wk.KW, wk.M)]
wa = S[S.grund == 'Wartung'].groupby(['KW', 'M'])['min'].sum()
wk['service_h'] = [r1(wa.get((a, m), 0) / 60) for a, m in zip(wk.KW, wk.M)]
wk.drop(columns=['W', 'bem']).to_json('21_weeks.json', orient='records')
json.dump(F, open('21_figures.json', 'w'), ensure_ascii=False, indent=1)
with open('21_figures.csv', 'w', newline='', encoding='utf-8') as fh:
    w_ = csv.writer(fh)
    w_.writerow(['id', 'figure', 'value', 'unit', 'source', 'filter'])
    w_.writerows(rows)
for r in rows:
    print(f'{r[0]:22s} {str(r[2]):>10s} {r[3]:14s} {r[1]}')
print(len(rows), 'figures')
