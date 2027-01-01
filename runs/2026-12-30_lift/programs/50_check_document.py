# Takes the finished Word file, lists every number in the prose and says where it is backed: numbers table, evidence table or neither.
import docx, re
d = docx.Document("/srv/cases/lift/Lift/results/Lift_waits_2026-11-24.docx")
prose, tables, stop = [], [], False
for el in d.element.body.iterchildren():
    if el.tag.endswith("}p"):
        t = "".join(x.text or "" for x in el.iter() if x.tag.endswith("}t"))
        if t == "Numbers I calculated": stop = True
        if not stop: prose.append(t)
for i, t in enumerate(d.tables): tables.append([[c.text for c in r.cells] for r in t.rows])
print("tables:", [(len(t), t[0]) for t in tables][1:])
safety = tables[0][0][0]; prose.insert(0, safety)
num = " ".join(" ".join(r) for r in tables[3]); evi = " ".join(" ".join(r) for r in tables[4]); small = " ".join(" ".join(r) for t in tables[1:3] for r in t)
back = lambda n: [k for k, v in (("numbers", num), ("evidence", evi), ("small tables", small)) if re.search(r"(?<![\d:.,])" + re.escape(n) + r"(?![\d])", v)]
seen = {}
for p in prose:
    for n in re.findall(r"\d[\d,.:½]*\d|\d½?", p):
        seen.setdefault(n, p[:70])
for n, p in seen.items(): print(n.ljust(10), ", ".join(back(n)).ljust(34), "|", p.replace("\n", " "))
words = sum(len(p.split()) for p in prose); print("\nwords in the prose part:", words)
print("last table header:", tables[-1][0], "| rows:", len(tables[-1]) - 1, "| is anything after it?", [x.tag.split("}")[1] for x in list(d.element.body.iterchildren())[-2:]])
