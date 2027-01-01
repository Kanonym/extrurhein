# Builds the report page from the figures block (21). No number is typed by hand where the block holds it.
import json, html, datetime as dt
import pandas as pd

F = json.load(open('21_figures.json'))
WK = json.load(open('21_weeks.json'))
runs = pd.read_pickle('19_runs.pkl')
log = pd.read_pickle('10_log.pkl')
OUT = '/srv/desk/e/Factory_files/results/CNC-report-week-47.html'
CNC = {'BAZ1': 'CNC 1', 'DZ2': 'CNC 2', 'BAZ3': 'CNC 3'}
W = {(r['KW'], r['M']): r for r in WK}


def g(x, n=None):
    """number for print: 10 not 10.0; 6.3 stays"""
    if isinstance(x, str):
        return x
    if n is not None:
        return f'{x:.{n}f}'
    return f'{x:.0f}' if float(x) == int(x) else f'{x:.1f}'


v = lambda k, n=None: g(F[k], n)
safety = [l[len('safety: '):].strip() for l in open('08_lockout_result.txt', encoding='utf-8') if l.startswith('safety: ')]
assert len(safety) == 3

# ---------------------------------------------------------------- chart 1: where CNC 3's hours went
def chart_hours():
    X0, BW, RH, H0 = 62, 690, 30, 34
    sc = BW / 80
    o = ['<svg viewBox="0 0 840 290" role="img" aria-label="Hours on CNC 3 per week: new parts, rework, service, no job">']
    for x in (0, 20, 40, 60, 80):
        o.append(f'<line class="grid" x1="{X0+x*sc:.1f}" x2="{X0+x*sc:.1f}" y1="{H0-6}" y2="{H0+7*RH}"/><text class="ax" x="{X0+x*sc:.1f}" y="{H0+7*RH+16}" text-anchor="middle">{x} h</text>')
    for i, k in enumerate(range(41, 48)):
        r = W[(k, 'BAZ3')]
        y = H0 + i * RH
        rew = r['rework_h'] or 0
        new = round(r['lauf'] - rew, 1)
        seg = [('new', new), ('rew', rew), ('svc', r['service_h']), ('idle', round(r['bel'] - r['lauf'] - r['service_h'], 1))]
        o.append(f'<text class="lab" x="{X0-10}" y="{y+17}" text-anchor="end">KW {k}</text>')
        x = X0
        for c, h in seg:
            if h <= 0:
                continue
            w = h * sc
            o.append(f'<rect class="{c}" x="{x:.1f}" y="{y+3}" width="{max(w-1.5,1):.1f}" height="{RH-9}"><title>KW {k}: {h} h</title></rect>')
            if w > 34:
                o.append(f'<text class="in {c}t" x="{x+w/2:.1f}" y="{y+18}" text-anchor="middle">{h:.1f}</text>')
            x += w
        if k == 47:
            o.append(f'<text class="ax" x="{x+6:.1f}" y="{y+18}">72 h so far</text>')
    o.append('</svg>')
    return ''.join(o)


# ---------------------------------------------------------------- chart 2: coolant flow and temperature at the end of each run
def chart_cooling():
    d0, d1 = pd.Timestamp('2026-10-05'), pd.Timestamp('2026-11-21')
    X0, X1 = 52, 826
    X = lambda t: X0 + (pd.Timestamp(t) - d0) / (d1 - d0) * (X1 - X0)
    A0, A1 = 30, 140                    # flow panel
    B0, B1 = 196, 400                   # temperature panel
    YA = lambda q: A1 - q / 25 * (A1 - A0)
    YB = lambda q: B1 - (q - 20) / 15 * (B1 - B0)
    o = ['<svg viewBox="0 0 840 440" role="img" aria-label="Coolant flow to the CNC 3 spindle by day, and spindle temperature at the end of each run with its measuring result">']
    o.append(f'<text class="ttl" x="{X0}" y="14">Coolant flow to the spindle, litres a minute (daily median)</text>')
    o.append(f'<text class="ttl" x="{X0}" y="{B0-16}">Spindle temperature at the end of each run, °C</text>')
    for q in (0, 10, 20):
        o.append(f'<line class="grid" x1="{X0}" x2="{X1}" y1="{YA(q):.1f}" y2="{YA(q):.1f}"/><text class="ax" x="{X0-8}" y="{YA(q)+4:.1f}" text-anchor="end">{q}</text>')
    for q in (20, 25, 30, 35):
        o.append(f'<line class="{"lim" if q==30 else "grid"}" x1="{X0}" x2="{X1}" y1="{YB(q):.1f}" y2="{YB(q):.1f}"/><text class="ax" x="{X0-8}" y="{YB(q)+4:.1f}" text-anchor="end">{q}</text>')
    for i, k in enumerate(range(41, 48)):
        t = d0 + pd.Timedelta(weeks=i)
        o.append(f'<line class="grid" x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{A0}" y2="{A1}"/><line class="grid" x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{B0}" y2="{B1}"/>')
        o.append(f'<text class="ax" x="{X(t)+2:.1f}" y="{B1+18}">KW {k}</text><text class="ax" x="{X(t)+2:.1f}" y="{B1+32}">{t.day} {t.strftime("%b")}</text>')
    s = pd.Timestamp('2026-10-29 11:15')
    o.append(f'<line class="svcl" x1="{X(s):.1f}" x2="{X(s):.1f}" y1="{A0}" y2="{A1}"/><line class="svcl" x1="{X(s):.1f}" x2="{X(s):.1f}" y1="{B0}" y2="{B1}"/>')
    o.append(f'<text class="note" x="{X(s)-6:.1f}" y="{A1-8}" text-anchor="end">Cooling unit service, 29 Oct</text>')
    r = log[log.ST == 2]
    m = r.groupby(r.t.dt.normalize()).flow.median()
    m = m[[x for x in m.index if x != pd.Timestamp('2026-10-19')]]   # 19 Oct: only 7 running minutes
    pts = [(X(t + pd.Timedelta(hours=14)), YA(q)) for t, q in m.items()]
    o.append('<polyline class="flow" points="' + ' '.join(f'{a:.1f},{b:.1f}' for a, b in pts) + '"/>')
    for (a, b), (t, q) in zip(pts, m.items()):
        o.append(f'<circle class="flowp" cx="{a:.1f}" cy="{b:.1f}" r="2.4"><title>{t.date()}: {q:.1f} l/min</title></circle>')
    o.append(f'<text class="val" x="{pts[0][0]:.1f}" y="{pts[0][1]-9:.1f}">{m.iloc[0]:.1f}</text><text class="val" x="{pts[-1][0]:.1f}" y="{pts[-1][1]-9:.1f}" text-anchor="end">{m.iloc[-1]:.1f}</text>')
    for _, q in runs.sort_values('end').iterrows():
        if q.Z == 'WK-4639':
            continue
        a, b = X(q.end), YB(q.head_end)
        tip = f'{q.Z}, {"first run" if q.run=="first" else q.run}, ended {q.end:%d %b %H:%M}, {q.head_end:.1f} °C: {"good" if q.result=="ok" else "not good" if q.result=="not ok" else "result not in yet"}'
        if q.result == 'ok':
            o.append(f'<circle class="ok" cx="{a:.1f}" cy="{b:.1f}" r="4"><title>{tip}</title></circle>')
        elif q.result == 'not ok':
            o.append(f'<path class="nok" d="M{a-4.2:.1f} {b-4.2:.1f}L{a+4.2:.1f} {b+4.2:.1f}M{a-4.2:.1f} {b+4.2:.1f}L{a+4.2:.1f} {b-4.2:.1f}"><title>{tip}</title></path>')
        elif q.end > pd.Timestamp('2026-11-19'):
            o.append(f'<circle class="opn" cx="{a:.1f}" cy="{b:.1f}" r="4"><title>{tip}</title></circle>')
    lx, ly = X0 + 6, B0 + 8
    o.append(f'<circle class="ok" cx="{lx+4}" cy="{ly}" r="4"/><text class="leg" x="{lx+14}" y="{ly+4}">good</text>'
             f'<path class="nok" d="M{lx+58} {ly-4}l8.4 8.4m0 -8.4l-8.4 8.4"/><text class="leg" x="{lx+74}" y="{ly+4}">not good</text>'
             f'<circle class="opn" cx="{lx+150}" cy="{ly}" r="4"/><text class="leg" x="{lx+160}" y="{ly+4}">result comes this afternoon</text>')
    o.append('</svg>')
    return ''.join(o)


def table(head, rows, num=(), cls=''):
    h = ''.join(f'<th{" class=n" if i in num else ""}>{c}</th>' for i, c in enumerate(head))
    b = ''.join('<tr>' + ''.join(f'<td{" class=n" if i in num else ""}>{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows)
    return f'<div class="table-scroll"><table class="{cls}"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


pill = lambda k, t: f'<span class="status status--{k}">{t}</span>'
c = lambda t: f'<code>{t}</code>'

sources = table(['Source', 'Last entry', 'Covers', 'Status'], [
    ['Maintenance records', 'none', 'nothing', pill('critical', 'Missing')],
    ['Measured values from the measuring room', 'none', 'nothing', pill('critical', 'Missing')],
    ['Prices, hourly rates, scrap counts', 'none', 'nothing', pill('critical', 'Missing')],
    ['Machine data of CNC 2', 'none', 'nothing. The asset list says “keine” for all five lathes', pill('critical', 'Missing')],
    ['Controller log and messages of CNC 3', '20 Nov 13:59', '5 Oct to today. 142 minutes missing on 5 Nov, 09:11 to 11:34', pill('warn', 'Clock wrong, corrected')],
    ['Fine plan week 47', 'saved 20 Nov 12:30', 'this week', pill('warn', 'No use as a plan')],
    ['SAP order list', 'no date in the file', 'orders due 6 Oct to 22 Jan', pill('warn', 'Date unknown')],
    ['SAP confirmations', '20 Nov', '5 Oct to today, by posting date', pill('good', 'Current')],
    ['FLS bookings', '20 Nov 13:51', '5 Oct to today, without staff names', pill('good', 'Current')],
    ['Daily report, yield list, stop list', 'saved 20 Nov 13:40', 'weeks 41 to 47, as of 14:00', pill('good', 'Current')],
    ['Controller messages of CNC 1', '19 Nov 20:15', '5 Oct to today', pill('good', 'Current')],
])

tiles = ''.join(f'<div class="tile"><div class="fig">{a}</div><div class="lab2">{b}</div><p>{t}</p></div>' for a, b, t in [
    (f'{v("out.BAZ1")} of {v("plan.BAZ1")}', 'CNC 1, new parts', f'Usual at this hour: {v("prev_f14.BAZ1")}. All {v("good.BAZ1")} right first time. The seventh part is on the machine.'),
    (f'{v("out.DZ2")} of {v("plan.DZ2")}', 'CNC 2, new parts', f'Usual at this hour: {v("prev_f14.DZ2")}. All {v("good.DZ2")} right first time.'),
    (f'{v("out.BAZ3")} of {v("plan.BAZ3")}', 'CNC 3, new parts', f'Usual at this hour: {v("prev_f14.BAZ3")}. “Finished” here means off the machine, not good.'),
    (f'{v("good.BAZ3")} of {v("first.BAZ3")}', 'CNC 3, right first time', f'Target 97%. Until week 45 it was {v("good.BAZ3.to45")} of {v("first.BAZ3.to45")}, last week {v("good.BAZ3.46")} of {v("first.BAZ3.46")}.'),
    (f'{v("rew_h.47")} h', 'CNC 3, rework', f'{v("rew_n.47")} reworks, {v("rew_pct.47")}% of the {v("hours")} shift hours.'),
    (f'{v("stop_min.47")} min', 'Stops, all machines', f'One stop, on CNC 1. Last week {v("stop_n.46")} stops, {v("stop_min.46")} min.'),
])

actions = table(['', 'Issue', 'Effect', 'Next step', 'Who', 'Type'], [
    ['1', f'CNC 3 makes bad bores. Flow to the spindle cooling is {v("flow.now")} instead of {v("flow.before")} l/min',
     f'{v("first.BAZ3")} parts checked, {v("good.BAZ3")} good. Line 26-113 needs {v("next.n")} CNC 3 parts by Tuesday 24 Nov',
     f'Stop now and pause WK-4639. Check the cooling in the late shift. Release only after one good test part. Lock the machine out before anyone works on it',
     'You decide. Maintenance and Quality act', pill('critical', 'Decision')],
    ['2', f'{v("blocked")} tool heads blocked: WK-4486, WK-4625, WK-4638',
     'WK-4486 holds up line 26-111. WK-4625 is due 27 Nov, WK-4638 on 8 Dec',
     'Do not scrap them yet. Quality says whether the bores still have enough material for a rework on a cool spindle. If not: new parts or a concession from Engineering',
     'You decide. Quality, Engineering', pill('critical', 'Decision')],
    ['3', 'Line 26-111 cannot keep its end date in SAP',
     f'{v("line.26-111.from")} to {v("line.26-111.to")} instead of {v("line.26-111.end")}, if pre-assembly starts on Monday',
     'Decide who tells the customer, and when', 'You decide. Suggested: Sales', pill('critical', 'Decision')],
    ['4', 'CNC 1 clamping alarm',
     f'{v("stop_n.all")} stops since 5 Nov, {v("stop_min.all")} minutes. Before, the same alarm cleared in about {v("alarm_med.before",0)} minutes',
     'Give Maintenance a fixed slot. Until it is repaired nobody bypasses the alarm: it holds the feed because the workpiece may be loose',
     'You decide. Maintenance acts', pill('critical', 'Decision')],
    ['5', 'Two results this afternoon: DH-3370 and WK-4488',
     'Line 26-112 waits for both', 'Tell me the results. They also test the cooling lead, see below', 'Measuring room', pill('warn', 'Find out')],
    ['6', 'The clock of CNC 3 is 67 minutes ahead', 'Every comparison with other systems is wrong by that much',
     'Report it to IT. They asked for this on 26 October. Only the machine maker can set the clock', 'Suggested: IT, machine maker', pill('warn', 'Find out')],
])

outw = table(['New parts, plan per week', *[f'KW {k}' for k in range(41, 48)]], [
    [f'{CNC[m]} ({m}), plan {v("plan."+m)}'] + [g(W[(k, m)]['neu']) for k in range(41, 48)] for m in CNC], num=range(1, 8))
yw = table(['Right first time, of parts checked', *[f'KW {k}' for k in range(41, 48)]], [
    [f'{CNC[m]} ({m})'] + [f'{W[(k,m)]["ok"]} of {W[(k,m)]["first"]}' for k in range(41, 48)] for m in CNC], num=range(1, 8))

plan_tab = table(['', 'Plan, full week', 'Plan up to now', 'Finished', 'Gap to now', 'Usual at this hour', 'Full week, usual'], [
    [f'{CNC[m]} ({m})', v('plan.' + m), v('plan_now.' + m), v('out.' + m), f'{F["out."+m]-F["plan_now."+m]:+.1f}', v('prev_f14.' + m), v('prev_mean.' + m)] for m in CNC], num=range(1, 7))

oee_tab = table(['', 'Availability', 'Performance', 'Quality', 'OEE', 'Six weeks before: A / P / Q', 'OEE before'], [
    [f'{CNC[m]} ({m})', v(f'oee.avail.{m}', 1) + '%', v(f'oee.perf.{m}', 1) + '%', v(f'oee.qual.{m}', 1) + '%', f'<b>{v(f"oee.oee.{m}",1)}%</b>' if m != 'DZ2' else 'not usable',
     ' / '.join(v(f'oee6.{x}.{m}', 1) for x in ('avail', 'perf', 'qual')), v(f'oee6.oee.{m}', 1) + '%' if m != 'DZ2' else 'not usable'] for m in CNC], num=range(1, 7))

P = pd.read_pickle('11_parts.pkl')
due = {'WK-4631': '2 Dec', 'DH-3515': '2 Dec', 'WK-4634': '4 Dec', 'WK-4635': '7 Dec', 'DH-3516': '7 Dec', 'DH-3519': '7 Dec', 'WK-4638': '8 Dec', 'DH-3368': '18 Nov', 'WK-4488': '18 Nov', 'DH-3370': '18 Nov', 'DH-3514': '1 Dec', 'WK-4486': '12 Nov', 'WK-4625': '27 Nov', 'WK-4639': '8 Dec'}
import csv
sap = {r['Zeichnung']: r for r in csv.DictReader(open('/srv/desk/e/Factory_files/Factory management/SAP/COOIS_FAUF_EXPORT.csv', encoding='latin1'), delimiter=';')}
for z, t in due.items():
    d_, m_, _ = sap[z]['Eckendtermin'].split('.')
    assert t == f'{int(d_)} {dt.date(2026,int(m_),1):%b}', z
state = {'WK-4631': ('not good', 'good after 1 rework'), 'DH-3515': ('good', 'good'), 'WK-4634': ('not good', 'good after 1 rework'), 'WK-4635': ('not good', 'good after 1 rework'),
         'DH-3516': ('good', 'good'), 'DH-3519': ('not good', 'good after 1 rework'), 'WK-4638': ('not good', '<b>blocked</b>, 2 reworks'), 'DH-3368': ('good', 'good'),
         'WK-4488': ('not good', 'reworked, measured this afternoon'), 'DH-3370': ('open', 'being measured since 13:03')}
e1 = runs[runs.run == 'first'].set_index('Z')
parts_tab = table(['Part', 'Order', 'Due', 'Program ended', 'Spindle at the end', 'First check', 'State at 14:00'], [
    [c(z), sap[z]['Kundenauftrag'], due[z], f'{e1.end[z]:%a %H:%M}', f'{e1.head_end[z]:.1f} °C', a, b] for z, (a, b) in state.items()], num=(3, 4))

stops_tab = table(['Reason', 'Machine', 'Events', 'Minutes', 'Rank by minutes', 'Rank by events'], [
    ['Clamping of the workpiece not confirmed (Werkstückspannung nicht bestätigt)', 'CNC 1', '4', '375', '1', '1'],
    ['Yearly service of the cooling unit (Jahreswartung Kühlaggregat)', 'CNC 1, CNC 3', '2', '255', '2', '2'],
    ['Seal kit of the clamping cylinder (Dichtsatz Spannzylinder)', 'CNC 2', '1', '150', '3', '3']], num=(2, 3, 4, 5))

loss = table(['Loss this week', 'Amount', 'Euros'], [
    [f'CNC 3: {v("rew_n.47")} reworks, with set-up', f'{v("rew_h.47")} h, the time of about {v("rew_parts.47")} new parts', 'not priced: no hourly rate'],
    ['CNC 1: one stop', f'{v("stop_h.47")} h', 'not priced: no hourly rate'],
    ['Measuring room: repeat measurements', f'{v("remeasure.47")} measurements', 'not priced: no hourly rate'],
    [f'{v("blocked")} blocked tool heads', f'{v("blocked_h")} h of CNC 3 already in them, {v("remake_h")} h to make them again', 'not priced: no part value'],
    ['Scrap', 'unknown. No file has a scrap column, so this is not zero', 'not priced']])

movers = table(['', 'Last week', 'This week', 'Change'], [
    ['CNC 1: new parts up to Friday 14:00', v('f14_46.BAZ1'), v('out.BAZ1'), 'better'],
    ['CNC 1: right first time', f'{W[(46,"BAZ1")]["ok"]} of {W[(46,"BAZ1")]["first"]}', f'{v("good.BAZ1")} of {v("first.BAZ1")}', 'better'],
    ['CNC 1: fault stops', f'{v("stop_min.46")} min', f'{v("stop_min.47")} min', 'better'],
    ['CNC 1: OEE', f'{W[(46,"BAZ1")]["oee"]}%', f'{v("oee.oee.BAZ1",1)}%', 'better'],
    ['CNC 2: new parts up to Friday 14:00', v('f14_46.DZ2'), v('out.DZ2'), 'better'],
    ['CNC 3: new parts up to Friday 14:00', v('f14_46.BAZ3'), v('out.BAZ3'), 'worse'],
    ['CNC 3: right first time', f'{v("good.BAZ3.46")} of {v("first.BAZ3.46")}', f'{v("good.BAZ3")} of {v("first.BAZ3")}', '<b>much worse</b>'],
    ['CNC 3: share of hours in rework', f'{100*F["rew_h.46"]/80:.0f}%', f'{v("rew_pct.47")}%', 'worse'],
    ['CNC 3: OEE', f'{W[(46,"BAZ3")]["oee"]}%', f'{v("oee.oee.BAZ3",1)}%', '<b>much worse</b>'],
    ['Scrap in euros', 'not priced', 'not priced', 'unknown']], num=(1, 2))

exc = table(['Part', 'Needed for', 'Promised', 'Effect'], [
    [c('WK-4486') + ', blocked since Monday', 'Line 26-111. All 14 other parts are there', f'pre-assembly {v("line.26-111.start")}, end {v("line.26-111.end")}', f'{v("line.26-111.late_now")} working days late today. End {v("line.26-111.from")} to {v("line.26-111.to")} if it starts on Monday'],
    [c('WK-4488') + ' and ' + c('DH-3370') + ', results this afternoon', 'Line 26-112. The 13 other parts are done', f'pre-assembly {v("line.26-112.start")}, end {v("line.26-112.end")}', f'{v("line.26-112.late_now")} working days late today. End {v("line.26-112.from")} to {v("line.26-112.to")} if it starts on Monday'],
    [c('WK-4625') + ', blocked', 'Order E-3438', 'due 27 Nov', 'One week left'],
    [c('WK-4638') + ', blocked', 'Order E-3457', 'due 8 Dec', 'Time left, if CNC 3 is repaired next week'],
    [c('WK-4492') + ', ' + c('DH-3372') + ', ' + c('DH-3373') + ', not started', 'Line 26-113', 'due 24 Nov', f'{v("next.h")} h on CNC 3, then 4 h rest and measuring. Works only if CNC 3 is released on Monday morning']])

gaps = table(['Question', 'What is missing', 'Who would have it'], [
    ['What did it cost in euros?', 'Hourly rates of the machines and the measuring room, material value of a tool head. I searched all files, there is no price in them', 'Controlling'],
    ['How far off are the bores, and in which direction?', 'The measured values. The list only says “Bohrungslage”. The asset list says the log of the measuring machine is on server fs01', 'Quality, measuring room. IT for the file'],
    ['What was done on CNC 3 on 29 October?', 'The service report of the cooling unit', 'Maintenance, or the service company'],
    ['Why does the CNC 1 alarm now take 1.5 hours?', 'What was found and done at the four stops', 'Maintenance, shift leaders'],
    [f'Why did {F["prev_first.BAZ1"]-F["prev_good.BAZ1"]} parts fail on CNC 1 and {F["prev_first.DZ2"]-F["prev_good.DZ2"]} on CNC 2 before this week?', 'Reason and part number. The yield list only has the count', 'Shift leaders, Quality'],
    ['Did CNC 2 really cut metal for 72 hours?', 'Machine data. FLS only shows that an order was signed on', 'Shift leader at CNC 2'],
    [f'Why had CNC 1 no job for {v("idle.BAZ1")} of {v("hours")} hours?', 'The plan as it was on Monday. The fine plan was overwritten with what really ran', 'Production planning'],
    ['What does a late line cost us with the customer?', 'Contract dates and penalties. SAP only has our own end date', 'Sales'],
    ['Can another machine make tool heads?', f'All tool heads and die holders in the bookings ran on CNC 3. The asset list has four machining centres', 'Work preparation']])

match = table(['What I treated as the same', 'Where it matters', 'Status'], [
    [c('FA-204762') + ' in FLS = ' + c('000000204762') + ' in SAP', 'due dates, part names, drawing numbers', pill('warn', 'Waits for your yes')],
    [c('WK4486_OP20') + ' and ' + c('WK4486_NA') + ' on CNC 3 = ' + c('WK-4486') + ' in SAP', 'temperature of each run', pill('warn', 'Waits for your yes')],
    [c('FA-205432') + ' booked on ' + c('BAZ1') + ' from terminal ' + c('T09') + ' on 10 Nov = a job on ' + c('BAZ3'), 'last week only. Your daily report counts it the same way', pill('warn', 'Waits for your yes')],
    ['CNC 3 clock minus 67 minutes since 26 Oct, minus 7 minutes before', 'temperature and flow by day', pill('warn', 'Waits for your yes')]])

moves = table(['', 'Tonight: CNC 3 goes to Maintenance', 'Monday: first WK-4486, then line 26-113'], [
    ['<b>Move</b>', 'Pause WK-4639. The late shift checks the cooling instead of starting DH-3520, DH-3524 or WK-4643. No extra set-up. Then finish WK-4639 on a cool spindle as the test part',
     f'After the release, CNC 3 starts with the rework of WK-4486 (140 minutes), then DH-3372, DH-3373 and WK-4492 ({v("next.h")} hours). Standard times, set-up included'],
    ['<b>Pushed back</b>', 'WK-4639 (due 8 Dec), DH-3520 and DH-3524 (9 Dec), WK-4643 (10 Dec). All can still make their dates. At most two parts are lost tonight', 'The same four orders, to the middle of next week'],
    ['<b>Still late</b>', 'Lines 26-111 and 26-112. Line 26-113 follows if CNC 3 is not released on Monday morning. So the test part should come off the machine tonight or on Saturday: a part rests four hours before it is measured', 'Line 26-111. Line 26-113 has no spare time'],
    ['<b>Checked</b>', 'Due dates in SAP, standard times, goods receipt', 'Due dates in SAP, standard times'],
    ['<b>Not checked</b>', 'Who is there tonight and on Saturday, spare parts, the service company', 'Whether WK-4486 can take a third rework. The material for line 26-113: none of its three CNC 3 parts is booked at goods receipt yet']])

assert F['mess12.n'] == F['mess12.ok'] and F['mess12.bad'] == 0
CSS = open('22_style.css').read()
H = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ExtruRhein: CNC 1, 2 and 3, week 47 up to 20 November 2026</title><style>{CSS}</style></head><body><div class="page">
<header><h1>ExtruRhein: CNC 1, 2 and 3, week 47 up to Friday 20 November 2026, 14:00</h1></header>

<section class="panel safety"><h2>Safety first</h2>
<p>{html.escape(safety[0])}</p><p>{html.escape(safety[1])}</p><p>{html.escape(safety[2])}</p>
<p class="small">BAZ1 is CNC 1. Its controller cleared the alarm on Thursday at 09:41, and it has finished parts since. The line is a precaution. Safety status: not assessed (no breakdown diagnosis records in this drop).</p></section>

<section class="panel"><h2>What the numbers rest on</h2>
<p>This week means Monday 06:00 to Friday 14:00, {v("hours")} of 80 shift hours. The weeks before are weeks 41 to 46 (5 October to 13 November). The lists are from today. Only the SAP order list carries no date.</p>
<p><b>Missing:</b> maintenance records, measured values, prices and hourly rates, machine data of CNC 2. <b>Corrected:</b> the clock of CNC 3, it runs 67 minutes ahead. <b>Not used as a plan:</b> the fine plan, because it was corrected afterwards.</p>
<details><summary>All sources with their last entry</summary>{sources}</details></section>

<section class="panel"><h2>The week in six numbers</h2><div class="tiles">{tiles}</div>
<p>CNC 1 and CNC 2 are on plan. CNC 3 looks good on paper: it had a job for {v("run.BAZ3")} of {v("hours")} hours and no stop was reported. But only {v("good.BAZ3")} of {v("first.BAZ3")} parts were right first time, and {v("rew_pct.47")}% of its hours went into rework. Its OEE fell from {v("oee6.oee.BAZ3",1)}% to {v("oee.oee.BAZ3",1)}%. The target is 65%.</p></section>

<section class="panel"><h2>To decide and to do</h2>{actions}</section>

<section class="panel"><h2>Output against plan</h2>{plan_tab}
<p>“Plan” is the weekly number in the daily report (Grobplan). “Up to now” is {v("hours")} of 80 hours of it. “Usual” is the average of the six weeks before.</p>
{outw}
<p class="small">KW 47 is not finished. This week by product: CNC 1 made {v("mix.Kopfflansch")} head flanges and {v("mix.Grundrahmen")} base frames, CNC 2 made {v("mix.Zylinder")} cylinders and {v("mix.Schnecke")} screw, CNC 3 made {v("mix.Werkzeugkopf")} tool heads and {v("mix.Dornhalter")} die holders. The plan is not split by product. By 22:00 tonight CNC 1 can reach 7. CNC 2 stays at 5, its next screw needs until Monday. Without a stop, CNC 3 could reach 12 at best.</p>
<p class="small">If you count in SAP you get {v("sap.new")} new parts and {v("sap.rew")} reworks for CNC 3 this week. SAP uses the posting day, and one new part and one rework from Friday 13 November were posted on Monday.</p></section>

<section class="panel"><h2>Yield</h2>{yw}
<p>On CNC 3 all {v("now.Werkzeugkopf")} tool heads failed this week, and {F["now.Dornhalter"]-F["now_good.Dornhalter"]} of {v("now.Dornhalter")} die holders. The reason was always the position of the bore (Bohrungslage). Counted after rework, {v("usable.47")} parts passed the measuring room this week: {v("good.BAZ3")} at once and {F["usable.47"]-F["good.BAZ3"]} after rework.</p>
<p class="small">The yield list counts the check at the machine for CNC 1 and CNC 2, and the measuring room for CNC 3. That does not change the picture: the measuring room also passed all {v("mess12.ok")} parts that CNC 1 and CNC 2 finished this week.</p>
<h3>The 10 parts that came off CNC 3 this week</h3>{parts_tab}
<p class="small">The yield of {v("good.BAZ3")} of {v("first.BAZ3")} counts parts by the day of their first check. It includes DH-3514 from last Friday (not good) and not yet DH-3370.</p></section>

<section class="panel"><h2>CNC 3: where the hours went</h2><div class="legend"><span><i class="new"></i>new parts</span><span><i class="rew"></i>rework</span><span><i class="svc"></i>service</span><span><i class="idle"></i>no job</span></div>
<figure class="chart">@@C1@@</figure>
<p>{v("rew_h.47")} hours of rework are the time of about {v("rew_parts.47")} new parts. That is what is missing from the plan of {v("plan.BAZ3")}.</p></section>

<section class="panel"><h2>CNC 3: a strong lead, not a proven cause</h2>
<p>Something changed at the yearly service of the cooling unit on 29 October. The coolant flow to the spindle fell at once from {v("flow.before")} to {v("flow.after")} l/min and has gone down since, to {v("flow.now")} today. The spindle runs hotter. The machine has warned {v("warn.all")} times since 2 November that the flow is low, and never before. None of the management lists mentions it.</p>
<figure class="chart">@@C2@@</figure>
<p class="small">Temperature is the average of the last 20 minutes of each program. Each mark is one first run or one rework.</p>
{table(['Runs measured since 9 November', 'Good', 'Not good'], [['Spindle below 30 °C at the end', v('runs.cool_ok'), g(F['runs.cool']-F['runs.cool_ok'])], ['Spindle at 30 °C or more at the end', v('runs.hot_ok'), g(F['runs.hot']-F['runs.hot_ok'])]], num=(1,2))}
<p><b>What supports it.</b> The split also holds for tool heads alone: {v("th.cool_ok")} of {v("th.cool")} good when cool, {v("th.hot_ok")} of {v("th.hot")} when hot. It holds for reworks: {v("rew.cool_ok")} of {v("rew.cool")} against {v("rew.hot_ok")} of {v("rew.hot")}. Until the afternoon of 6 November no program ended above {v("end.max_before",1)} °C, and every part was good. It is also not just because the machine has fewer pauses now: on days with 16 full hours of work the spindle peaked at {v("peak.before",1)} °C at most before the service, and at {v("peak.now_min",1)} to {v("peak.now_max",1)} °C this week.</p>
<p><b>What speaks against it.</b> Five hot runs were good, so heat alone does not decide. I chose the 30 °C line after I saw the data. I have not seen one measured value. The flow sensor itself could be wrong, but then the spindle would not be hotter.</p>
<p><b>How to test it.</b> Two results come this afternoon. DH-3370 ended cool ({v("end.DH-3370",1)} °C) and should be good. The rework of WK-4488 ended hot ({v("end.WK-4488",1)} °C) and will probably fail again. After that: Maintenance checks what was changed on 29 October and what could be clogging, because the flow dropped at once and then kept falling. When the flow is back near {v("flow.before",0)} l/min, finish one tool head and measure it before you release the machine. WK-4639, which is on the machine now, can be that part.</p>
<p>All six reworks on the three blocked heads ended hot, at {v("rew.blocked_min",1)} °C or more. That is why I would not scrap them yet.</p></section>

<section class="panel"><h2>Stops</h2>
<p>This week: one stop. CNC 1, Thursday 19 November, 08:15 to 09:40, clamping not confirmed. In the six weeks before the list has {v("stop_n.prev")} fault stops with {v("stop_min.prev")} minutes, also all on CNC 1 and all with this alarm.</p>
<h3>All stops in the list since October</h3>{stops_tab}
<p>Every stop in the list has a reason. The list starts at 15 minutes.</p>
<ul><li>The clamping alarm is not new. It came {v("alarm_n.before")} times before 5 November and mostly cleared in about {v("alarm_med.before",0)} minutes. Since then it came {v("alarm_n.since")} times and took {v("alarm_min_since")} minutes each time. The controller shows no service mode on CNC 1 since 19 October, so it was probably reset and not repaired.</li>
<li>One stop is missing in the list: CNC 1, 20 October 21:07 to 21 October 07:03, {v("stop.unlisted")} minutes of shift time, the same alarm.</li>
<li>CNC 3 has no stop in the list this week. That does not mean it ran well: it warned {v("warn.47")} times about the coolant flow.</li></ul></section>

<section class="panel"><h2>OEE</h2>{oee_tab}
<p class="small">quality = good ÷ (good + scrap + rework), first-pass yield. Availability = hours with a job minus fault stops, divided by 16 hours a day minus service. Set-up counts as running, as in your rules. Performance = standard time of the new parts ÷ running time. Rework does not count as output. Your target is 65%.</p>
<p>CNC 1 is low because it had no job for {v("idle.BAZ1")} of {v("hours")} hours, not because of its stop. CNC 2 shows {v("oee.perf.DZ2",1)}% performance. Its jobs take 16 to 19 hours and run over the weekend, so one week alone gives no usable OEE. Over all seven weeks it works at about its standard times.</p></section>

<section class="panel"><h2>What it cost</h2>{loss}
<p>No file holds a price or an hourly rate. The Excel file has a sheet “Cost” with empty fields for the rates. Fill them in and the euro figures appear.</p></section>

<section class="panel"><h2>Last week against this week</h2>{movers}</section>

<section class="panel"><h2>What is late because of CNC 3</h2>{exc}
<p class="small">Why no time can be made up later: SAP plans 20 working days from pre-assembly to the end, and lines 26-105, 26-106 and 26-107 really took {v("asm.min")} to {v("asm.max")}. The end date is the one in SAP. The date in the customer’s contract is not in the files.</p></section>

<section class="panel"><h2>Two moves for planning, as a draft</h2>
{moves}</section>

<section class="panel"><h2>What the files cannot answer</h2>{gaps}</section>

<section class="panel"><h2>Checked, nothing wrong</h2><ul>
<li>My own count from the FLS bookings gives the same new parts and reworks as your weekly list, for all 21 machine weeks.</li>
<li>The failed import of line 26-113 on 3 November was repeated by hand the same morning. All 15 orders are there.</li>
<li>The warnings for tool T14 on CNC 3 come about once a week, before and after 29 October. Tool life does not explain the rejects.</li></ul></section>

<section class="panel"><h2>What I matched, please confirm</h2>{match}
<p>Output, yield, stops and rework hours do not depend on these. The temperature figures and the dates do. Until you say yes they are provisional.</p></section>

<section class="panel"><h2>How I worked</h2><ul>
<li>The weeks before come from the lists in this folder, not from stored reports.</li>
<li>CNC 3’s clock: the first and last minute of its log, compared with the shift, show 7 minutes too much until 23 October and 67 since 26 October. The service on 29 October confirms it: 11:17 in the log, 10:10 in the stop list. It never changed to winter time.</li>
<li>{v("book.late")} of {v("book.jobs")} jobs on the three machines were signed off only after the next job had started, {v("book.none")} never. I ended such jobs when the next one started.</li>
<li>The fine plan shows exactly the jobs that were signed on, on all 15 machine days. So it was corrected afterwards, and I did not use it as a plan.</li>
<li>Floor view: no floor layout is on file. Attach a floor plan and ask for a floor view to set one up.</li>
<li>All figures with source and filter: <code>CNC-figures-week-47.xlsx</code>, in the same folder. The programs are in <code>/srv/desk/e/scratch</code>, <code>run_all.sh</code> runs them again.</li></ul></section>
<script>addEventListener('beforeprint',function(){{document.querySelectorAll('details').forEach(function(d){{d.open=true}})}})</script>
<footer>Made with <strong>daily-production-report</strong>, Claude for Manufacturing. Read only: nothing was changed in SAP, FLS or your files. State as of 20 November 2026, 14:00, not live. Next week’s page can be saved over this one.</footer>
</div></body></html>'''
import re
# keep part, order and line numbers on one line (text only, never inside a tag)
body = H.index('<body>')
H = H[:body] + re.sub(r'(<[^>]*>)|\b((?:WK|DH|FA|E)-\d{4,6}|26-1\d\d)\b', lambda m: m.group(1) or f'<span class="id">{m.group(2)}</span>', H[body:])
H = H.replace('@@C1@@', chart_hours()).replace('@@C2@@', chart_cooling())
open(OUT, 'w', encoding='utf-8').write(H)
print(OUT, len(H))
