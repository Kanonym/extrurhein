# The trips on the new PC that began later than START on the lift clock although the trip before had ended more than 2 s earlier.
from lib import *
O = fls(); L = lift(); byid = {o["id"]: o for o in O}
N = [e for e in L if (e["file"].endswith("1123.log") and e["line"] >= 964) or e["file"].endswith("1124.log")]
last = None
for n, e in enumerate(N):
    if e["ev"] == "FERTIG": last = e
    if e["ev"] == "FAHRT_START" and last:
        late = sec(e["t"] - byid[e["id"]]["start"]); gap = sec(e["t"] - last["t"])
        if late > 0 and gap != 2:
            print("TA-%d START %s, began %s: %d s after START, %d s after the trip before" % (e["id"], byid[e["id"]]["start"].time(), e["t"].time(), late, gap))
            for x in N[n-7:n+3]: print("    ", x["file"], x["line"], x["raw"])
# same pattern on the old PC?
B = [e for e in L if e not in N]; last = None; c = 0; tot = 0
for n, e in enumerate(B):
    if e["ev"] == "FERTIG": last = e
    if e["ev"] == "FAHRT_START" and last:
        late = sec(e["t"] - byid[e["id"]]["start"]); gap = sec(e["t"] - last["t"])
        if late > 0:
            tot += 1
            if gap != 2: c += 1
print("old PC: trips after START:", tot, "| of these not directly after a trip:", c)
