# Step 1-2 of the skill: what is in each file, what window does it cover, what looks odd.
import csv, collections, datetime as dt, pathlib, re
B = pathlib.Path("/srv/desk/p/Factory_files")
F = "%d.%m.%Y %H:%M:%S"
def read(p):
    with open(p, encoding="utf-8", newline="") as f:
        r = list(csv.reader(f, delimiter=";"))
    return r[0], r[1:]
def t(s): return dt.datetime.strptime(s, F) if s else None

print("##### FLS transport orders")
allrows = []
for w in ("KW47", "KW48"):
    p = B/"IT"/f"Transportauftraege_{w}.csv"
    h, rows = read(p)
    print("\n==", p.name, "rows", len(rows), "header", h)
    print(" widths", collections.Counter(len(r) for r in rows))
    for i, c in enumerate(h):
        vals = [r[i] for r in rows]
        print("  ", c, "| empty:", sum(v == "" for v in vals), "| distinct:", len(set(vals)),
              "| shapes:", collections.Counter(re.sub(r"[A-Z]", "A", re.sub(r"\d", "9", v)) for v in vals).most_common(6))
    for c in (4, 5, 6, 7):
        v = [t(r[c]) for r in rows if r[c]]
        print("   window", h[c], min(v), "..", max(v))
    print("   Von->Nach", collections.Counter((r[2], r[3]) for r in rows))
    print("   Meldung not empty:", [(n+2, r) for n, r in enumerate(rows) if r[8]])
    print("   Fertig empty:")
    for n, r in enumerate(rows):
        if not r[7]: print("     line", n+2, r)
    for n, r in enumerate(rows): allrows.append((p.name, n+2, r))
ids = collections.Counter(r[0] for _, _, r in allrows)
print("\nduplicate order numbers:", [k for k, v in ids.items() if v > 1])
nums = [int(r[0][3:]) for _, _, r in allrows]
print("order numbers ascending in file order:", nums == sorted(nums), "first", nums[0], "last", nums[-1], "count", len(nums))
print("steps between order numbers:", collections.Counter(b-a for a, b in zip(nums, nums[1:])).most_common(12))
print("per day (Gesendet):", collections.Counter(t(r[5]).date().isoformat() for _, _, r in allrows))
print("sent order ascending:", all(t(a[2][5]) <= t(b[2][5]) for a, b in zip(allrows, allrows[1:])))

print("\n##### machine logs")
for folder, name in (("Laser", "LASER1"), ("Bending press", "KANT2"), ("Welding", "SCHWEISS1")):
    for w in ("KW47", "KW48"):
        p = B/folder/f"{name}_{w}.csv"
        h, rows = read(p)
        print("\n==", p.name, "rows", len(rows), "header", h, "widths", collections.Counter(len(r) for r in rows))
        v = [t(r[0]) for r in rows]
        print("   window", min(v), "..", max(v), "ascending:", v == sorted(v))
        print("   Platz", collections.Counter(r[1] for r in rows))
        print("   tray shapes", collections.Counter(re.sub(r"\d", "9", r[2]) for r in rows))
        print("   messages", collections.Counter(re.sub(r"FA-\d+", "FA-#", r[3]) for r in rows))
        seq = [re.sub(r" FA-\d+", "", r[3]) for r in rows]
        print("   follow-ups", collections.Counter(zip(seq, seq[1:])))
        odd = [(n+2, r) for n, r in enumerate(rows) if not re.match(r"^(Kassette eingezogen|Kassette ausgeschoben|Platz frei|Start FA-\d{6}|Fertig FA-\d{6})$", r[3])]
        print("   odd messages:", odd)
