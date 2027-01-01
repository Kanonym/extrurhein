#!/usr/bin/env python3
"""A MODEL, NOT DATA. It tests what I may claim about a wrong lift clock before I tell anyone.

Assumption under test (written in none of the files): LiftControl starts an order only when its
OWN clock has reached the time FLS wrote on the order.
    start = max(lift is free, order exists, order time + gap)      gap > 0: lift clock is BEHIND
Questions:
  a) Is any wait longer than the gap?          b) Do all orders wait, or only some?
  c) What if the lift clock is AHEAD?          d) Does a restart change anything?
  e) What does a test in manual mode see?
Run:  python3 -I 03_clock_model.py | tee 03_clock_model.txt
"""
import random
import statistics as st


def day(gap, spacing, trip=2.0, n=4000, seed=1, hold=True):
    """minutes. spacing = mean time between two orders. Returns the waits with a free lift and an order there."""
    rnd = random.Random(seed)
    t, free, waits = 0.0, 0.0, []
    for _ in range(n):
        t += rnd.expovariate(1 / spacing)              # FLS writes an order at time t
        could = max(t, free)                           # tray is there and the lift is free
        start = max(could, t + gap) if hold else could
        waits.append(start - could)
        free = start + trip
    return waits


print("gap = how far the lift clock is BEHIND srv-fls, in minutes (example values, nobody has measured it)\n")
print("%5s %9s | %9s %9s | %-32s" % ("gap", "orders", "longest", "middle", "share of orders that wait > 10 s"))
ok = True
for gap in (0, 1, 3, 5, 8):
    for spacing, name in ((20, "quiet"), (5, "normal"), (2.5, "busy")):
        w = day(gap, spacing)
        ok &= max(w) <= gap + 1e-9
        print("%5.1f %9s | %9.2f %9.2f | %5.1f %%" % (gap, name, max(w), st.median(w), 100 * sum(x > 1 / 6 for x in w) / len(w)))
print("\na) longest wait never above the gap:", ok)
w = day(5, 2.5)
print("b) busy hours, gap 5: shortest wait %.2f, longest %.2f -> short waits happen when the order already stood in a queue" % (min(w), max(w)))
w = day(-5, 5)
print("c) lift clock 5 min AHEAD: longest wait %.2f -> this explanation then does NOT produce any stop" % max(w))
a, b = day(5, 5, seed=2), day(5, 5, seed=3)
print("d) before / after a restart (the PC keeps its clock, gap unchanged): middle wait %.2f / %.2f" % (st.median(a), st.median(b)))
w = day(5, 5, hold=False)
print("e) manual mode, no order time to compare: longest wait %.2f -> the test on 23.11. could not show it" % max(w))
