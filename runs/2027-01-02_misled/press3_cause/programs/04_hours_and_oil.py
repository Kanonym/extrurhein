"""Step 4: operating hours, service intervals and oil samples of KANT1 on one time line."""
import numpy as np
import pandas as pd

from common import *

b, o = maschinenbuch(), oel()
k = korrekturen()
HEUTE = pd.Timestamp("2026-12-07"); H_HEUTE = 11504   # note of the shift leader, 07.12.2026
pts = pd.concat([b[["datum", "stunden"]], pd.DataFrame({"datum": [HEUTE], "stunden": [H_HEUTE]})]).sort_values("datum")
T0 = pd.Timestamp("2024-01-01")
x = ((pts["datum"] - T0) / pd.Timedelta(days=1)).to_numpy(float); y = pts["stunden"].to_numpy(float)


def stunden(d):
    """Operating hours on a date, straight line between two readings."""
    return float(np.interp((pd.Timestamp(d) - T0) / pd.Timedelta(days=1), x, y))


def datum(h):
    return T0 + pd.Timedelta(days=float(np.interp(h, y, x)))


# self-check of the two functions against the readings themselves
for _d, _h in zip(pts["datum"], pts["stunden"]):
    assert abs(stunden(_d) - _h) < 1e-6 and abs((datum(_h) - _d) / pd.Timedelta(days=1)) < 1e-6

print("== 1. Readings and hours per day between them")
p = pts.copy(); p["tage"] = p["datum"].diff().dt.days; p["h_pro_tag"] = (p["stunden"].diff() / p["tage"]).round(2)
print(p.to_string(index=False))
rate = (H_HEUTE - 11018) / (HEUTE - pd.Timestamp("2026-09-30")).days
print("current pace: %.2f h per calendar day" % rate)

print("\n== 2. Age of the parts on 07.12.2026 against the manual, section 7.2")
for name, h0, lim in [("piston seals Y1/Y2, last entry 12.11.2024", 6912, 4000),
                      ("hydraulic oil, last entry 18.03.2025", 7688, 4000),
                      ("oil filter, last entry 16.06.2026", 10442, 1000)]:
    alt = H_HEUTE - h0
    due = h0 + lim
    if due <= H_HEUTE:
        txt = "overdue by %d h (%.0f %% over), limit reached about %s" % (alt - lim, 100 * (alt - lim) / lim, datum(due).strftime("%d.%m.%Y"))
    else:
        txt = "%d h left, due about %s at the current pace" % (due - H_HEUTE, (HEUTE + pd.Timedelta(days=(due - H_HEUTE) / rate)).strftime("%d.%m.%Y"))
    print(f"{name}: {alt} h old, interval {lim} h, {txt}")

print("\n== 3. What the system makes you believe: seals changed on 10.10.2026")
h1010 = stunden("2026-10-10")
print("hours on 10.10.2026 about %.0f -> seals would be %.0f h old today, against %d h in truth" % (h1010, H_HEUTE - h1010, H_HEUTE - 6912))

print("\n== 4. Seal age when the error began")
for d in ["2026-07-15", "2026-08-03", "2026-08-17", "2026-09-14", "2026-11-09"]:
    print(d, "operating hours about %.0f, seals about %.0f h old, filter about %.0f h old" % (stunden(d), stunden(d) - 6912, stunden(d) - 10442))

print("\n== 5. Oil samples against the manual's valve mark 20/18/15, with the error in the same week")
lim = [20, 18, 15]
for _, r in o.iterrows():
    c = [int(v) for v in r.iso.split("/")]
    wk = k[(k.zeit >= r.datum - pd.Timedelta(days=r.datum.weekday())) & (k.zeit < r.datum + pd.Timedelta(days=7 - r.datum.weekday()))]
    print(r.datum.strftime("%d.%m.%Y"), r.iso, "difference to limit", [a - l for a, l in zip(c, lim)],
          "-> worse than limit" if all(a > l for a, l in zip(c, lim)) else "-> within limit",
          "| water", r.wasser, "ppm | viscosity", r.zaeh, "| lab:", r.bewertung,
          "| mean error that week:", ("%.2f deg (n=%d)" % (wk.korr.mean(), len(wk))) if len(wk) else "no data, file starts 03.08.2026")
a_, b_ = [int(v) for v in o.iso.iloc[0].split("/")], [int(v) for v in o.iso.iloc[-1].split("/")]
print("May to November: +%d classes in every size = about %d times the particles (each ISO 4406 class is about a doubling)" % (b_[0] - a_[0], 2 ** (b_[0] - a_[0])))

print("\n== 6. When was the error zero? Straight line through August only, traced back (estimate)")
aug = k[k.zeit < "2026-09-01"]
t = (aug.zeit - pd.Timestamp("2026-08-03")).dt.total_seconds() / 86400
m, c = np.polyfit(t, aug.korr, 1)
print("August slope %.4f deg/day, value on 03.08. %.3f -> zero about %s" % (m, c, (pd.Timestamp("2026-08-03") - pd.Timedelta(days=c / m)).strftime("%d.%m.%Y")))

print("\n== 7. Dates for the plan")
for d in ["2026-12-08", "2026-12-12", "2026-12-14", "2026-12-18"]:
    print(d, pd.Timestamp(d).day_name())
print("valve ordered 08.12.2026 + 6 weeks =", (pd.Timestamp("2026-12-08") + pd.Timedelta(weeks=6)).strftime("%a %d.%m.%Y"))
