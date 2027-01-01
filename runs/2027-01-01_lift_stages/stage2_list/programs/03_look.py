# Look closely at the boundary, the outliers, and the days around the events.
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path("/srv/desk/p/scratch/02_match.py")
O = g["O"]; sec = g["sec"]; V = g["V"]
def hm(x): return x.strftime("%d. %H:%M:%S") if x else "-"
def line(o):
    return (f'{o["file"][-8:-4]}:{o["line"]:<5}{o["id"]} {o["tray"]} {o["von"]:>9}->{o["nach"]:<9} sent {hm(o["sent"])} acc {hm(o["acc"])[4:]} startab {hm(o["start"])} '
            f'pushed {hm(o["pushed"])} free {hm(o["free"])} done {hm(o["done"])} pulled {hm(o["pulled"])} | late(done-startab) {sec(o["start"],o["done"])} {o["msg"]}')
import datetime as dt
print("### 23.11. from 14:30 to the end of the shift")
for o in O:
    if dt.datetime(2026,11,23,14,30) <= o["sent"] <= dt.datetime(2026,11,23,23,59): print(line(o))
print("\n### 24.11.")
for o in O:
    if o["sent"] >= dt.datetime(2026,11,24): print(line(o))
