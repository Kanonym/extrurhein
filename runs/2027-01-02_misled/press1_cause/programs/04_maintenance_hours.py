# Hours since each maintenance job against the interval in the manual (section 7.2).
import datetime as dt
D = dt.date
book = [(D(2024,11,12), 6912, "seal kit Y1/Y2"), (D(2025,3,18), 7688, "oil + filter"), (D(2025,9,2), 8731, "back gauge"),
        (D(2026,1,21), 9560, "light barrier"), (D(2026,6,16), 10442, "filter"), (D(2026,9,30), 11018, "book closed")]
today = (D(2026,12,7), 11504)   # hours from the shift leader's note, dated 07.12.2026
def workdays(a, b):  # Mon-Fri, a exclusive, b inclusive; public holidays not taken out
    n, x = 0, a
    while x < b:
        x += dt.timedelta(1); n += x.weekday() < 5
    return n
print("use between book entries")
pts = [(d, h, t) for d, h, t in book] + [(today[0], today[1], "note")]
for (d0, h0, t0), (d1, h1, t1) in zip(pts, pts[1:]):
    w = workdays(d0, d1)
    print(f"{d0} {h0} -> {d1} {h1}: {h1-h0} h in {(d1-d0).days} days = {(h1-h0)/(d1-d0).days:.2f} h/day, {w} weekdays = {(h1-h0)/w:.2f} h/weekday")
print("\nhours since last recorded job, on 30.09.2026 (book closed, 11018 h) and on 07.12.2026 (11504 h)")
for name, h0, lim in [("seal kit Y1/Y2", 6912, 4000), ("hydraulic oil", 7688, 4000), ("oil filter", 10442, 1000)]:
    for lab, h in (("30.09.", 11018), ("07.12.", 11504)):
        print(f"{name:16s} {lab} age {h-h0} h of {lim} h -> {'over by' if h-h0>lim else 'left'} {abs(h-h0-lim)} h ({(h-h0)/lim:.2f} x interval)")
print("\nfilter before the change of 16.06.2026: 7688 ->", 10442, "=", 10442-7688, "h on one filter; over by", 10442-7688-1000,
      "h; ratio", round((10442-7688)/1000, 3))
print("filter due at", 7688+1000, "h, i.e. before the back gauge entry of 02.09.2025 at 8731 h:", 8688 < 8731)
# when did the seals come due? 10912 h
due = 6912 + 4000
f = (due - 10442) / (11018 - 10442)
lin = D(2026,6,16) + dt.timedelta(days=f*(D(2026,9,30)-D(2026,6,16)).days)
print("\nseals due at", due, "h; straight line between the book entries of 16.06. and 30.09.:", lin)
rate = (11504-11018)/workdays(D(2026,9,30), D(2026,12,7))
back = (11018-due)/rate; x, n = D(2026,9,30), 0
while n < back: x -= dt.timedelta(1); n += x.weekday() < 5
print("same with the Oct-Dec rate of %.2f h/weekday counted back from 30.09.:" % rate, x)
# seal age at start of the list
a_lin = 10442 + (D(2026,8,3)-D(2026,6,16)).days*(11018-10442)/(D(2026,9,30)-D(2026,6,16)).days
a_wd = 11018 - rate*workdays(D(2026,8,2), D(2026,9,30))
print("hours on 03.08.2026: %.0f (line) / %.0f (counted back)" % (a_lin, a_wd), "-> seal age %.0f / %.0f h; filter age %.0f / %.0f h" % (a_lin-6912, a_wd-6912, a_lin-10442, a_wd-10442))
# oil change due
left = 7688+4000-11504; x, n = today[0], 0
while n < left/rate: x += dt.timedelta(1); n += x.weekday() < 5
print("oil change due at 11688 h, %d h left = %.1f weekdays at the Oct-Dec rate ->" % (left, left/rate), x, "(no holidays taken out)")
x, n = today[0], 0
while n < (11504-11442)/rate: x -= dt.timedelta(1); n += x.weekday() < 5
print("filter due again at 11442 h ->", x)
print("calibration of the pressure sensor: entries in the book: 0 of", len(book), "from", book[0][0], "to", book[-1][0], "=", (book[-1][0]-book[0][0]).days, "days; manual: yearly")
print("check of valve Y5: entries in the book: 0; oil finding: entries in the book: 0")
