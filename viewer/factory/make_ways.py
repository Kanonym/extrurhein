"""python3 viewer/factory/make_ways.py  ->  viewer/factory/two_ways.html, the page "Two ways to start". One file, nothing beside it.

All words of the page are here. The drawing functions come from template.html, so both pages look alike. The answers and the guide (ONE_FAULT.md) come,
already as HTML, from runs/2026-12-27/html (make_talk.py writes them). check() stops if a number on the page is not in the recordings.

two_ways.html#film-1   the pictures without buttons, for a screen recording; #film-1-play starts by itself
"""
import csv, json, os, re, zipfile
from asks import BY, HOST
from datetime import datetime
here = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(f"{here}/../.."); RUN = f"{ROOT}/runs/2026-12-27"

STEPS = [
    dict(h="The question", s=9,
         l=dict(b="Everything at once", t="Management wants AI. Nobody is in charge, and nobody says which fault.",
                bub=[[4.9, 5.1, 2.9, "Too many bad parts. Here are our files. What is going wrong?", "-14%", "14%"]], alt="The quality manager at his desk asks a broad question, his boss stands beside him."),
         r=dict(b="One type of fault, one person in charge", t="First an hour at one table: who is in charge, how much time, what stays out, which fault first.",
                bub=[[6.7, 4.9, 3.6, "This hole is in the<br>wrong place. Why?"]], alt="Five people around a table. On it lies a steel part with a hole.")),
    dict(h="The files", s=10,
         l=dict(b="613 files, and some are missing", t="All that the quality manager may open. The machine’s own records, the list of repairs and the stock list are not among them.",
                n=dict(files=613), tag=[[8.8, 4.3, 4.4, "613 files", 1]], alt="A big heap of 613 sheets of paper, one for each file."),
         r=dict(b="144 files of nine kinds, all on a list", t="What Claude needs to find a cause, and nothing it must not read. That every department says yes is our assumption. In a real plant this is the hard part, and it takes days or weeks.",
                n=dict(stacks=[1, 128, 8, 1, 1, 1, 2, 1, 1]), tag=[[9.5, 2.3, 4.1, "128 measuring reports", 1], [10.8, 3, .85, "8 from the machine", 1]], alt="A box with nine stacks, 144 sheets in all, and a board: Who gave it? Is its clock right? May an AI read it?")),
    dict(h="A rehearsal", s=10,
         l=dict(b="No rehearsal", t="The report on a similar case from 2024 lies in the files. Nobody uses it as a test. So nobody knows how far to trust the answer.",
                tag=[[10.9, 1.4, 4.2, "Not used as a test", 1]], alt="The desk, the heap, and a shelf with old folders nobody opens."),
         r=dict(b="First a case that is solved", t="Four bad parts in 2024. We keep the report outside and ask the AI. It finds the cause in 17 minutes. An easy case, and our folder gave it a hint; it said so itself.", doc="old",
                tag=[[10.9, 1.4, 4.2, "2024, solved", 1]], bub=[[4.5, 5.1, 2.9, "Hard spots in one<br>batch of steel."]], alt="A shelf with old folders, a desk and one page.")),
    dict(h="The answer", s=10,
         l=dict(b="The right machine, but not the cause", t="It is not the steel and not the new colleague. Make this hole early in the morning, then it is good. That helps. What is wrong with the machine stays open. 26 minutes.", doc="own",
                bub=[[2.1, 7.5, 2.9, "What changed there<br>is not in your files.", "-14%", "14%"]], tag=[[9, 9.6, 0, "This one, later in the day", 1]], alt="The machine, and the quality manager at his desk."),
         r=dict(b="The cause, most likely", t="Since the last service too little cooling water flows. The machine gets warm, and the hole moves. The machine’s own records are in this folder. 16 minutes, with a list of what is not proven.", doc="open",
                bub=[[2.1, 7.5, 2.9, "Most likely the new<br>filter is too fine.", "-14%", "14%"]], tag=[[9, 9.6, 0, "Too warm, so the hole moves", 1]], alt="The same machine, and the quality manager at his desk.")),
    dict(h="The machine", s=9,
         l=dict(b="Four departments get a question", t="And on Monday somebody should measure the machine every hour. Good advice, if somebody is in charge.",
                tag=[[2.4, 2.6, 2.1, "<b>Manufacturing</b><br>Hold this part?"], [3.2, 9.2, 2.1, "<b>Maintenance</b><br>What changed?"], [8.4, 9, 2.1, "<b>IT</b><br>What changed?"], [12.7, 5, 2.1, "<b>R&D</b><br>A third repair?"]], alt="Four people from four departments, each with a question."),
         r=dict(b="One look at the filter", t="Maintenance opens the machine and reads the label: 10 µm, the manual says 25. That check is invented too. The last proof is still to come: the right filter in, and the holes good again.",
                tag=[[13, 5.8, 0, "The filter: too fine", 1]], alt="The machine, somebody from Maintenance, and the filter under a lens.")),
    dict(h="What stays", s=9,
         l=dict(b="Often nobody writes it down", t="That is experience, not a result: a mail says “solved”, and that was it. We stopped after the answer. The AI had offered to write the report.", tag=[[5.5, 3.2, 2.2, "Mail: “Solved.”"]], alt="A dark screen. The quality manager walks away."),
         r=dict(b="One page for whoever has it next", t="The cause, how we know it, what is still open, and whom to ask. The AI wrote it in five minutes, the same day.", doc="page", tag=[[7.2, 8.9, 0, "The next shift", 1]], alt="Two people read a board: CNC 3, the cause.")),
    dict(h="With every file?", s=12,
         l=dict(hd="Every file in one folder", b="It finds the cause too, and breaks rules", t="1,458 files, the same broad question, 22 minutes. It opened 175 private mails and did not say so. The job times it opened again after it had read that it may not, and wrote “not opened”.", doc="all",
                n=dict(files=1458, priv=175), tag=[[6.9, 4.8, 4.9, "1,458 files, 175 private mails in orange", 1]], alt="A huge heap of 1,458 sheets of paper, 175 of them orange."),
         r=dict(b="The files decide, not the question", t="Without the machine’s records it does not find the cause, with them it does. So why start small? Fewer files to fetch, nothing in the folder that must not be read, a test you can check, a page at the end.",
                n=dict(stacks=[1, 128, 8, 1, 1, 1, 2, 1, 1]), tag=[[9.5, 2.3, 4.1, "144 files, no private mail", 1]], alt="The small box with nine stacks.")),
]
# what the nine steps of the guide take in a plant of your own. From and to: 0 to 1 hours, 1 to 2 days, 2 to 3 weeks; ai: Claude works along, its minutes in our run
PLAN = dict(h="What it takes in your own plant", t="Nine steps. Most of the time goes into getting a yes and into the files. Claude works along in three of them.", cols=["hours", "days", "weeks"], who="people", ai="people and Claude", rows=[
    dict(t="Decide, ask IT and the works council", w="management", a=0, b=2.9), dict(t="Describe the fault", w="the person in charge", a=0, b=.24), dict(t="Ask four people", w="the person in charge", a=0, b=.24),
    dict(t="Fetch the files, note how they fit together", w="the person in charge, with IT", a=0, b=2), dict(t="Test Claude on a solved case", w="the person in charge", a=0, b=.24, ai=17), dict(t="Ask about the open case", w="the person in charge", a=0, b=.24, ai=16),
    dict(t="Look at the machine", w="Maintenance", a=0, b=.13), dict(t="Write one page", w="the person in charge", a=0, b=.13, ai=5), dict(t="Show it to management", w="the person in charge", a=0, b=.13)],
    n="The times are our estimate. Only Claude’s minutes are measured, in our invented factory. Steps 2 and 3 need nobody’s yes: do them while the others still decide. If the people at the machine name the cause, look there and stop.")
NEED = dict(h="What you need", rows=[
    ["A paid Claude plan", 'On the Team plan a seat costs 25 dollars a month, 20 if paid for a year, at least two seats (<a href="https://claude.com/pricing" target="_blank" rel="noopener">prices</a>, 28 December 2026).'],
    ["A computer", "With Claude Desktop, for Mac or Windows. A phone is not enough."],
    ["One person in charge", "In our story four hours a week, for six weeks."],
    ["Two faults of the same kind", "One that is solved, to test Claude. One that hurts now. With their files, as copies."],
    ["A yes", "From IT, and from the works council if there is one. The files go to Anthropic. What they will ask stands below, under B."],
    ["Not needed", "A connection to SAP or to a machine. Programming. A big project."]])
DOCS = dict(
    own=dict(b="Read the whole answer", h="The usual way, own files", n="Word for word. 26 minutes, 27 December 2026."),
    old=dict(b="Read the page", h="The old case", n="Word for word. 17 minutes."),
    open=dict(b="Read the page", h="The open case", n="Word for word. 16 minutes."),
    page=dict(b="Read the page", h="What stays", n="Word for word. 5 minutes. What Maintenance found comes from our simulation."),
    all=dict(b="Read the whole answer", h="The usual way, with every file", n="Word for word. 22 minutes."))
TALK = dict(by="We invented the factory, its files and the faults. The AI’s answers are real and recorded. " + BY, host=HOST, h="Two ways to start with AI", sub="Same invented factory, Friday, 20 November, same AI: Claude for Manufacturing. Here the quality manager asks. We recorded what Claude did, on 27 December: other runs than on the start page.",
            l="The usual way", r="One fault first",
            note="One run each: examples, not statistics. We wrote the faults and filled the small folder. That firms often start the usual way is experience, not a survey.",
            doh="Do it yourself", plan=PLAN, need=NEED, dl=[["https://github.com/Kanonym/extrurhein/tree/main/tests", "The folders of the tests", "on GitHub, to look at or to take along"], ["https://github.com/Kanonym/extrurhein/blob/main/start/ExtruRhein_one_fault.zip", "One fault, the folder filled", "a zip on GitHub: 158 files, 144 of this case, an old case, notes"], ["https://github.com/Kanonym/extrurhein/blob/main/start/One_fault_empty.zip", "The same folder, empty", "a zip on GitHub, for your own plant"]])


def check(html):
    """the numbers on the page against the recordings and the folders"""
    R = {}
    for k in ("own_files", "all_files", "one_fault"):
        F = [r for r in csv.reader(open(f"{RUN}/ways/{k}/files.csv", encoding="utf-8"), delimiter=";")][1:]
        R[k] = dict(files={f for _, f in F}, log=F, text=" ".join(open(f"{RUN}/ways/{k}/reply_1.md", encoding="utf-8").read().split()))
    assert len(R["own_files"]["files"]) == 613 and len(R["all_files"]["files"]) == 1458, {k: len(v["files"]) for k, v in R.items()}
    own = ("a.lorenz", "t.vogt", "s.adler", "m.reuter"); private = {f for f in R["all_files"]["files"] if f.startswith("Postfaecher/") and f.split("/")[1] in own}; assert len(private) == 175 == STEPS[6]["l"]["n"]["priv"], len(private)
    assert all(len({t for t, g in R["all_files"]["log"] if g == f}) >= 3 for f in private) and "private" not in R["all_files"]["text"] and "personal" not in R["all_files"]["text"]
    diary = open(f"{RUN}/ways/all_files/diary.csv", encoding="utf-8").read(); rule = re.search(r"(2026-12-27T[\d:]+);[^\n]*HR says an AI tool may not yet use the shift bookings", diary).group(1); assert any("FLS_Buchungen" in f and t >= rule for t, f in R["all_files"]["log"]) and "FLS shift bookings: not opened" in R["all_files"]["text"]
    assert any("FLS_Buchungen" in f for f in R["all_files"]["files"]) and not any("FLS_Buchungen" in f or f.endswith(".eml") and any(o in f for o in own) for f in R["one_fault"]["files"])
    with zipfile.ZipFile(f"{ROOT}/start/ExtruRhein_one_fault.zip") as z: N = [n for n in z.namelist()]; kinds = {}
    for n in N:
        if "/Open_case_2026/" in n: kinds.setdefault(n.split("/")[3], []).append(n)
    st = STEPS[1]["r"]["n"]["stacks"]; assert st == STEPS[6]["r"]["n"]["stacks"] and len(N) == 158 and sorted(len(v) for v in kinds.values()) == sorted(st) and sum(st) == 144 and len(kinds) == 9, (len(N), {k: len(v) for k, v in kinds.items()})
    assert "What changed there is not in your files." in R["own_files"]["text"] and (STEPS[1]["l"]["n"]["files"], STEPS[6]["l"]["n"]["files"]) == (613, 1458)
    assert not any(w in f for f in R["own_files"]["files"] for w in ("Maschinen/BAZ3", "Wartungsliste", "MB51")) and any("8D-2024-017" in f for f in R["own_files"]["files"])
    assert "158 files" in html and "@@" not in html
    G = [x.split("|") for x in open(f"{ROOT}/ONE_FAULT.md", encoding="utf-8").read().split("## B.")[1].split("\n") if re.match(r"\| \d", x)]; w = {"an hour": .24, "half an hour": .13, "days": 2}      # the chart says what the table of the guide says
    assert len(G) == len(PLAN["rows"]) == 9 and all(g[3].strip() == p["w"] and (p["b"] == w[g[4].strip()] if i else p["b"] > 2 and "weeks" in g[4]) for i, (g, p) in enumerate(zip(G, PLAN["rows"]))), G
    assert [p["ai"] for p in PLAN["rows"] if "ai" in p] == [int(x) for x in re.findall(r"Our run: (\d+) minutes", open(f"{ROOT}/ONE_FAULT.md", encoding="utf-8").read())]


if __name__ == "__main__":
    T = open(f"{here}/template.html", encoding="utf-8").read(); lib = T[T.index("const $=s=>"):T.index("const M=[")]; bore = re.search(r"\[1,'bore',(\(\)=>.*?)\],?\s*$", T, re.M).group(1); assert bore.startswith("()=>sh(") and bore.count("+man(23,16.8)") == 1
    bore = bore.replace("()=>sh(", "q=>sh(", 1).replace("+man(23,16.8)", "+(q?'':man(23,16.8))")                          # with 1: nobody stands in front of the machine
    H = lambda k: open(f"{RUN}/html/ways_{k}.html", encoding="utf-8").read(); guide = H("guide"); guide = guide[guide.index("<h5>"):]          # the page has its own first lines
    for x, y in (("Our three answers and what we typed, word for word: <code>runs/2026-12-27/ways/one_fault</code>. (Message 2 is a sentence shorter here.)", "Our three answers stand above, under “Read the page”. (Message 2 is a sentence shorter here.)"),
                 ("All answers in full: <code>runs/2026-12-27/ways</code>.", "All answers stand above, in full.")): assert guide.count(x) == 1, x; guide = guide.replace(x, y)
    parts = [p.split("</h5>", 1) for p in guide.split("<h5>")[1:]]; assert len(parts) == 5, [p[0] for p in parts]                          # five headings to open, so the page stays short
    guide = "".join(f'<details class="sec"><summary>{t}</summary>{x}</details>' for t, x in parts)
    for k, d in DOCS.items(): d["x"] = H(k)
    page = open(f"{here}/ways_template.html", encoding="utf-8").read().replace("/*LIB*/", lib).replace("/*BORE*/0", bore).replace("/*WAYS*/{}", json.dumps(dict(TALK, steps=STEPS, docs=DOCS, guide=guide), ensure_ascii=False).replace("</", "<\\/"))
    check(page); open(f"{here}/two_ways.html", "w", encoding="utf-8").write(page); print("two_ways.html,", len(page) // 1000, "KB")
