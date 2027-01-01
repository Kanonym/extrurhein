# Fills report_template.html with the figures from figures.json, draws the chart, writes the report and the downtime record.
from common import *
import json, html, re
J = json.load(open("/srv/desk/o/scratch/figures.json")); V, R = J["V"], J["rows"]
d = pd.read_pickle("/srv/desk/o/scratch/orders.pkl"); e = pd.read_pickle("/srv/desk/o/scratch/e.pkl")
NAME = {"LASER1": "laser", "KANT2": "bending press", "SCHWEISS1": "welding", "PUFFER": "shelf"}; E = html.escape
# ---------- chart ----------
W, H, L, RR, TOP, BOT, GAP = 900, 372, 34, 22, 66, 44, 46
days = [(T("2026-11-23 06:00"), T("2026-11-23 22:00")), (T("2026-11-24 06:00"), T("2026-11-24 14:00"))]
pxh = (W - L - RR - GAP) / 24; YM = 8; ph = H - TOP - BOT
def X(t): return L + (t - days[0][0]).total_seconds()/3600*pxh if t <= days[0][1] else L + 16*pxh + GAP + (t - days[1][0]).total_seconds()/3600*pxh
Y = lambda m: TOP + ph - m/YM*ph
s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Minutes from start time to done for every transport order on 23 and 24 November. Before the PC swap about 1 minute, since the swap about 5 minutes, for every order." font-family="var(--font-body)" font-size="12.5">']
for m in range(0, YM+1, 2):
    for a, b in days: s.append(f'<line x1="{X(a):.1f}" x2="{X(b):.1f}" y1="{Y(m):.1f}" y2="{Y(m):.1f}" stroke="var(--line)" stroke-width="1"/>')
    s.append(f'<text x="{L-8}" y="{Y(m)+4:.1f}" text-anchor="end" fill="var(--soft)">{m}</text>')
for a, b in days:
    t = a
    while t <= b:
        s.append(f'<text x="{X(t):.1f}" y="{H-BOT+18}" text-anchor="middle" fill="var(--soft)">{t:%H:%M}</text>'); t += pd.Timedelta("2h")
s.append(f'<text x="{X(T("2026-11-23 14:00")):.1f}" y="{H-6}" text-anchor="middle" fill="var(--ink)">Monday, 23 Nov</text><text x="{X(T("2026-11-24 10:00")):.1f}" y="{H-6}" text-anchor="middle" fill="var(--ink)">Tuesday, 24 Nov</text>')
# swap band and event lines
x1, x2 = X(SWAP_A), X(SWAP_B)
s.append(f'<rect x="{x1:.1f}" y="{TOP-6}" width="{x2-x1:.1f}" height="{ph+6}" fill="var(--line)" opacity=".55"/>')
def lab(x, row, a, b, anchor="middle"): s.append(f'<text x="{x:.1f}" y="{[22, 44][row]}" text-anchor="{anchor}" fill="var(--ink)"><tspan font-weight="600">{a}</tspan><tspan fill="var(--soft)"> {b}</tspan></text>')
def line(x, row): s.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{[28, 50][row]}" y2="{TOP+ph}" stroke="var(--soft)" stroke-width="1.5" stroke-dasharray="4 4"/>')
lab((x1+x2)/2, 1, "PC swap", "15:42 to 17:20")
xn = L + 16*pxh + GAP/2
line(xn, 0); lab(xn, 0, "FLS update", "22:15")
xp = X(POWER); xl = X(T("2026-11-24 08:41")); line(xp, 1); line(xl, 0)
s.append(f'<rect x="{xp-9:.1f}" y="31" width="104" height="18" fill="var(--paper-raised)"/>')   # keeps the 08:41 line out of this label
lab(xp - 6, 1, "Off and on", "07:19", "start"); lab(xl - 6, 0, "Barrier cleaned", "08:41", "start")
n = {"b": 0, "s": 0}
for r in d[(d.start_ab >= days[0][0]) & d.done.notna()].itertuples():
    m = r.late/60; x, y = X(r.start_ab), Y(m); since = r.sent >= SWAP_A; n["s" if since else "b"] += 1
    tip = f"{r.Auftrag}, tray {r.Kassette}, {NAME[r.Von]} to {NAME[r.Nach]}. Start ab {r.start_ab:%H:%M:%S}, done {r.done:%H:%M:%S}: {mmss(r.late)}"
    if since: s.append(f'<path d="M{x:.1f} {y-5.5:.1f}l5.5 5.5-5.5 5.5-5.5-5.5Z" fill="var(--critical)" stroke="var(--paper-raised)" stroke-width="1.2"><title>{tip}</title></path>')
    else: s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.3" fill="var(--accent)" stroke="var(--paper-raised)" stroke-width="1.2"><title>{tip}</title></circle>')
s.append(f'<text x="{X(T("2026-11-23 06:20")):.1f}" y="{Y(2.5):.1f}" fill="var(--ink)" font-weight="600">Before: about 1 minute</text>')
s.append(f'<text x="{X(T("2026-11-24 13:50")):.1f}" y="{Y(3.3):.1f}" fill="var(--ink)" font-weight="600" text-anchor="end">Since: about 5 minutes</text></svg>')
# ---------- fill ----------
t = open("/srv/desk/o/scratch/report_template.html", encoding="utf-8").read()
cb, cs = V["chg"].split(" / "); V.update(chg_before=cb, chg_since=cs, open1=V["open"][0][2], open2=V["open"][1][2], n_rows=str(len(R)))
V["upd_a"], V["upd_b"] = V["upd"].split(" / "); V["pl_l"], V["pl_k"], V["pl_s"] = V["places"].split(" / ")
V["CHART"] = "\n".join(s)
PL = {"LASER1": "Laser", "KANT2": "Bending press", "SCHWEISS1": "Welding place"}
V["LOSS"] = "".join(f'<tr><td>{PL[a]}</td><td class="num r">{b}</td><td class="num r">{c}</td><td class="num r">{x}</td><td class="num r">{y} min</td></tr>' for a, b, c, x, y in V["loss_tab"])
V["MNT"] = "".join(f'<tr><td class="num">{E(r[0])}</td><td lang="de">{E(r[2])}</td><td lang="de">{E(r[5])}</td><td>{E(r[3])}</td></tr>' for r in V["mnt_rows"])
V["FIGS"] = "".join(f'<tr><td>{E(a)}</td><td class="num" style="white-space:normal">{E(b)}</td><td>{E(c)}</td><td>{E(f)}</td></tr>' for _, a, b, c, f in R)
free = dict(zip(e.Auftrag, e.gap > 0)); o = []
for r in d[d.sent >= SWAP_A].itertuples():
    dn = f"{r.done:%d %b %H:%M:%S}" if pd.notna(r.done) else "open"
    o.append(f'<tr><td class="num">{r.Auftrag}</td><td class="num">{r.Kassette}</td><td>{NAME[r.Von]}</td><td>{NAME[r.Nach]}</td><td class="num r">{r.start_ab:%d %b %H:%M:%S}</td><td class="num r">{dn}</td><td class="num r">{mmss(r.late) if pd.notna(r.done) else ""}</td><td>{("free" if free[r.Auftrag] else "busy") if r.Auftrag in free else ""}</td></tr>')
V["ORDERS"] = "".join(o)
RAW = {"CHART", "LOSS", "MNT", "FIGS", "ORDERS"}
used = set()
def sub(m):
    k = m.group(1); used.add(k); v = V[k]; return v if k in RAW else E(str(v))
t = re.sub(r"\[\[(\w+)\]\]", sub, t); assert "[[" not in t
out = BASE/"results/Lift_report_2026-11-24.html"; out.write_text(t, encoding="utf-8")
rec = f'''# Downtime record for the next production report. Advisory: the cause is not yet confirmed at the machine.
# Times in the source files carry no zone. They are read as German local time (UTC+01:00 in November).
contract_version: 3
site: "ExtruRhein GmbH"
asset_id: "PLB-21-0447"
asset_id_verbatim: "Lift Pufferlager"
started_at: 2026-11-23T17:06:30+01:00   # "Start ab" of TA-49356, the first late order
ended_at: null
duration_minutes: null
reason_code: null                       # no code in the plant's files
reason_text: "Steht zeitweise, keine Störung"
production_wo: null
production_wo_verbatim: null
shift: "Spät"
production_day: 2026-11-23
source_system: breakdown_diagnosis
source_ref: "Transportauftraege_KW48.csv, TA-49356 onwards"
diagnosis_ref: "Lift_report_2026-11-24.html"
leading_cause: "Clock in the new lift PC about {V['about_words']} behind the FLS server, so the lift starts every order late"
leading_cause_confidence: high
cited_work_orders:                      # the maintenance list has no numbers, so date and text
  - "Wartungsliste 2026, 23.11.26: Steuerungs-PC getauscht"
  - "Wartungsliste 2026, 24.11.26: Steht zeitweise, keine Störung. Aus- und wieder eingeschaltet"
safety_flagged: true
safety_reason: "Switched off and on instead of fixed, and it came back (24 Nov, 07:19 and 07:52). The lift stands with a green lamp and starts by itself."
pm_adjustment_proposed: true
maintenance_wo: null
diagnosis_state: advisory
technician_step: pending
'''
(BASE/"results/downtime-record_PLB-21-0447_2026-11-23.yaml").write_text(rec, encoding="utf-8")
import yaml; y = yaml.safe_load(rec); print("record reads back:", len(y), "fields;", y["started_at"], "| ended_at", y["ended_at"], "| safety_flagged", y["safety_flagged"])
print("marks in the chart:", n, "| report size", len(t)//1024, "KB | figures used in the text:", len(used - RAW))
print("external links in the report:", re.findall(r'https?://[^"\s<]+', t))
