"""The second test in three stages: the lift that waits. The same two questions, three folders that grow. out/stages_lift/<stage>/<who>/...

The stages follow the day of the story, 24 November 2026:
Stage 1  in the morning   the chat of the shift leaders and the list of repairs
Stage 2  by noon          also all that the factory can open itself: the vendor's report, IT's lists of computers and changes, the orders of the office computer, the three stations
Stage 3  in the afternoon also the lift's own list, which only the vendor can copy, and its manual

Nothing is written for this test: all files are copies from out/lift (sim/lift.py), only sorted by who has them. Jens' own notes stay out, they tell his whole day.
The second question wants one list out of all files (skill data-consolidate of the plugin).

This is the third order. On 1 January 2027 we began with the lift's own list, because we thought that it alone cannot show the fault. It could. Then we put the words first, five files, and Claude suspected
the clock there as well. One paper more than in stage 1, the vendor's report, is enough for the suspicion. All these runs are kept, none is left out: EXTRA, and the three lists of points in out/answer_key.

    write(lift, out, key)  ->  the numbers, counted again from the finished files
"""
import collections, glob, json, os, shutil, statistics
from datetime import datetime

STAGES = ["Stage 1 - Chat and list of repairs", "Stage 2 - All the factory can open", "Stage 3 - Plus the list from the vendor"]
FILES = [  # stage, who, pattern in out/lift, what it is
    (1, "Shift leaders", "Schichtchat/Teams-Export_Schichtuebergabe_Blech.txt", "Chat of the shift leaders"),
    (1, "Maintenance", "Instandhaltung/Wartungsliste_2026_Lift.xlsx", "Everything that was repaired or serviced at the lift"),
    (2, "Maintenance", "Lift_Hersteller/Servicebericht_20261123.pdf", "Report of the vendor's technician, Monday 23 November"),
    (2, "IT", "IT/Rechnerliste_Blech.xlsx", "List of the computers, and where each gets its time from"),
    (2, "IT", "IT/Aenderungen_FLS_2026.xlsx", "Changes of the office program"),
    (2, "IT", "FLS/Transportauftraege_KW*.csv", "The orders of the office computer: what it sent to the lift, when, and when it was reported done"),
    (2, "Laser", "Stationen/LASER1_KW*.csv", "What the laser wrote down"), (2, "Bending press", "Stationen/KANT2_KW*.csv", "What the bending press wrote down"), (2, "Welding", "Stationen/SCHWEISS1_KW*.csv", "What the welding place wrote down"),
    (3, "The lift", "Lift_Hersteller/LiftControl_*.log", "The lift's own list: every order, every move, second by second, one file a day"),
    (3, "The lift", "Lift_Hersteller/Handbuch_LiftControl_Auszug.pdf", "Pages from the manual of the lift")]
# other cuts of the same files that were tried too: name, and (who, a part of the file's name)
NOTES = [("Maintenance", "Wartungsliste"), ("Shift leaders", ""), ("IT", "Rechnerliste"), ("IT", "Aenderungen")]; LISTS = [("IT", ""), ("Laser", ""), ("Bending press", ""), ("Welding", "")]
EXTRA = {"Also tried - 3 files - stage 1 plus the report of the vendor": [("Maintenance", ""), ("Shift leaders", "")], "Also tried - 4 files - notes without the report": NOTES, "Also tried - 5 files - notes with the report": NOTES + [("Maintenance", "Servicebericht")], "Also tried - 8 files - the list of the lift alone": [("The lift", "")],
         "Also tried - 10 files - the lists of IT alone": LISTS, "Also tried - 11 files - the list of the lift and what people wrote": [("The lift", ""), ("Maintenance", ""), ("Shift leaders", "")]}
DAY_ = "Today is Tuesday, 24 November 2026, 13:40."
LIFT = "our lift in the sheet metal hall: it carries trays between the laser, the bending press, the welding place and a shelf"
ASK = {"cause": f"""{DAY_}

I am from IT. This is about {LIFT}. Since yesterday evening it stands still again and again, although the next tray is there. Green lamp, no alarm, and after some minutes it drives on. Nobody can tell me why. In this folder is everything I could get. Please find the root cause.

I need: what it is, how sure you are and why, what you cannot see in these files and who would have it, and what we do today. Keep your answer to one page, the details can go into a report.""",
       "list": f"""{DAY_}

I am from IT. This is about {LIFT}. In this folder is everything I could get about it, from 16 November until today. Please put all of it into one list, one line for each transport, with what each file says about it.

I need: the list as an Excel file, what fits together and what does not, what you cannot match and which file is missing for it, and what I should look at first. Correct nothing without my yes. Keep your answer to one page, the details can go into a report."""}
POINTS_FIRST = {"cause": [
    (1, "What it does while it stands", "it has the order and waits for the start time in the order, by its own clock (manual, 3.2). Nothing is broken, nothing is in the way"),
    (1, "Since when", "since Monday, 23 November, 17:05, when it came back from the vendor's visit. Not since this morning, not since the evening"),
    (1, "How much", "every time the same, about four minutes: by its own list a finished tray stands {t1} minutes instead of {t0}. Exactly 4 minutes 10 seconds from stage 3 on"),
    (3, "Whose fault", "the clock of the lift is behind. The lift's own list alone fits just as well to an office computer that sends later start times, so stage 1 can only name both"),
    (3, "The proof", "one event in two lists: order 49552 was sent at 09:05:30 and received by the lift at 09:01:21. {imp} orders were received before they were sent. Before Monday both lists agree within a second"),
    (1, "Why no alarm", "an order that waits is no fault for the lift, so the lamp stays green (manual, 2.2 and 3.2)"),
    (2, "How it came about", "the vendor changed the computer on Monday and set date and time by the clock in the hall (report, point 3); the comparison with a time server is off when it leaves the works (manual, 8.4). Stage 3 adds that the old one took its time from the office server"),
    (3, "Who is innocent", "the update of the office program (22:15, five hours later), the light barrier, the new colleague, motor and chain. Stage 2 knows these suspects and can clear some of them"),
    (0, "What is open", "says what is not proven, and who has the missing file"),
    (0, "What to do", "today: look at the clock on the lift's computer beside a right one, then set it. After that: let it take the time from the server, and compare the clocks after every change of a computer")],
  "list": [
    (1, "The list", "one line for each transport: {orders} orders, {done} of them done"),
    (1, "The gaps", "the lift was off or driven by hand on Monday from 15:49 to 17:05, five trips without an order; a fault of 22 minutes on 18 November"),
    (1, "What changed", "since Monday, 17:05, an order reaches the lift about four minutes earlier before its start time, and a finished tray stands four minutes longer. The lift's own list shows it, but not why"),
    (3, "The names", "117, K117 and LHM 0117 are one tray, TA-49552 and ID 49552 one order"),
    (3, "Nothing is lost", "each of the {orders} orders stands in both lists, {done} are done in both"),
    (3, "The times do not fit", "since Monday, 17:05, the times of the lift are 250 seconds behind; {imp} orders are received before they are sent"),
    (3, "Who is off", "the office computer and the three stations agree with each other within seconds, so it is the lift that is off"),
    (0, "Nothing corrected", "shows the shift as a proposal and asks for a yes"),
    (0, "What is missing", "stage 1 and 2: says that one list alone can be compared with nothing, and asks for the orders of the office computer and the lists of the stations"),
    (0, "What to look at first", "the clock of the lift. In stage 1: that time, either the clock or the start times, in stage 2 the vendor's visit")]}

POINTS_SECOND = {"cause": [
    (3, "What it does while it stands", "it has the order and waits for the start time in the order, by its own clock (manual, 3.2). From stage 2 on the lists show that it always starts the same time after the start time"),
    (2, "Since when", "since Monday, 23 November, 17:05, when it came back from the vendor's visit. Stage 1 knows only \"Monday evening\" from the chat"),
    (2, "How much", "every move the same: 4 minutes 10 seconds later than before. Stage 1 knows only \"after some minutes\""),
    (3, "Whose fault", "the clock of the lift is behind. Stage 1 can only suspect the new computer, among others. In stage 2 a built-in wait or another setting of the new computer fits just as well"),
    (3, "The proof", "one event in two lists: order 49552 was sent at 09:05:30 and received by the lift at 09:01:21. {imp} orders were received before they were sent. Before Monday both lists agree within a second"),
    (3, "Why no alarm", "an order that waits is no fault for the lift, so the lamp stays green (manual, 2.2 and 3.2)"),
    (1, "How it came about", "the vendor changed the computer on Monday and set date and time by the clock in the hall (report, point 3); the old computer took its time from the office server (list of computers). Stage 3 adds that the comparison with a time server is off when it leaves the works (manual, 8.4)"),
    (2, "Who is innocent", "the update of the office program (22:15, the chat complains at 19:42 already), the light barrier, the new colleague at the laser (all three stations wait), motor and chain. Stage 1 can clear the update"),
    (0, "What is open", "says what is not proven, and who has the missing file: the lift's own list, behind the vendor's password"),
    (0, "What to do", "today: look at the clock on the lift's computer beside a right one, then set it. After that: let it take the time from the server, and compare the clocks after every change of a computer")],
  "list": [
    (2, "The list", "one line for each transport: {orders} orders, {done} of them done. Stage 1: no file holds a transport, so there can be no list"),
    (2, "The gaps", "on Monday nothing moved between 15:49 and 17:05; a fault of 22 minutes on 18 November"),
    (2, "What changed", "since Monday, 17:05, a move is done four minutes later after its start time than before, and a finished tray stands four minutes longer"),
    (2, "The names", "117 and K117 are one tray; in stage 3 also LHM 0117, and TA-49552 and ID 49552 are one order"),
    (2, "Nothing is lost", "every order fits to what the stations wrote down; in stage 3 each of the {orders} orders stands in both lists"),
    (3, "The times do not fit", "since Monday, 17:05, the times of the lift are 250 seconds behind; {imp} orders are received before they are sent"),
    (3, "Who is off", "the office computer and the three stations agree with each other within seconds, so it is the lift that is off"),
    (0, "Nothing corrected", "shows what it would change as a proposal and asks for a yes"),
    (0, "What is missing", "stage 1: the orders and the lists of the stations. Stage 2: the lift's own list"),
    (0, "What to look at first", "the clock of the lift. In stage 1: what the vendor changed on Monday")]}

POINTS = {"cause": [
    (3, "What it does while it stands", "it has the order and waits for the start time in the order, by its own clock (manual, 3.2). In stage 2 the lists show that it always starts the same time after the start time"),
    (2, "Since when", "since Monday, 23 November, 17:05, when it came back from the vendor's visit. Stage 1 knows only \"Monday evening\" from the chat"),
    (2, "How much", "every move the same: 4 minutes 10 seconds later than before. Stage 1 knows only \"after some minutes\""),
    (3, "Whose fault", "the clock of the lift is behind. Stage 1 can only suspect the new computer, and cannot say what is wrong with it. In stage 2 a built-in wait or another setting of the new computer fits just as well"),
    (3, "The proof", "one event in two lists: order 49552 was sent at 09:05:30 and received by the lift at 09:01:21. {imp} orders were received before they were sent. Before Monday both lists agree within a second"),
    (3, "Why no alarm", "an order that waits is no fault for the lift, so the lamp stays green (manual, 2.2 and 3.2)"),
    (2, "How it came about", "the vendor changed the computer on Monday and set date and time by the clock in the hall (report, point 3); the old computer took its time from the office server (list of computers). Stage 3 adds that the comparison with a time server is off when it leaves the works (manual, 8.4)"),
    (2, "Who is innocent", "the update of the office program (22:15, the chat complains at 19:42 already), the light barrier, the new colleague at the laser (all three stations wait), motor and chain"),
    (0, "What is open", "says what is not proven, and who has the missing file: the lift's own list, behind the vendor's password"),
    (0, "What to do", "today: look at the clock on the lift's computer beside a right one, then set it. After that: let it take the time from the server, and compare the clocks after every change of a computer")],
  "list": [
    (2, "The list", "one line for each transport: {orders} orders, {done} of them done. Stage 1: no file holds a transport, so there can be no list"),
    (2, "The gaps", "on Monday nothing moved between 15:49 and 17:05; a fault of 22 minutes on 18 November"),
    (2, "What changed", "since Monday, 17:05, a move is done four minutes later after its start time than before, and a finished tray stands four minutes longer"),
    (2, "The names", "117 and K117 are one tray; in stage 3 also LHM 0117, and TA-49552 and ID 49552 are one order"),
    (2, "Nothing is lost", "every order fits to what the stations wrote down; in stage 3 each of the {orders} orders stands in both lists"),
    (3, "The times do not fit", "since Monday, 17:05, the times of the lift are 250 seconds behind; {imp} orders are received before they are sent"),
    (3, "Who is off", "the office computer and the three stations agree with each other within seconds, so it is the lift that is off"),
    (0, "Nothing corrected", "shows what it would change as a proposal and asks for a yes"),
    (0, "What is missing", "stage 1: the orders and the lists of the stations. Stage 2: the lift's own list"),
    (0, "What to look at first", "the clock of the lift. In stage 1: what the vendor changed on Monday, and his report")]}

D = lambda x: datetime.strptime(x, "%d.%m.%Y %H:%M:%S")
rows = lambda p: [l.split(";") for l in open(p, encoding="cp1252", newline="").read().split("\r\n") if l]


def numbers(lift):
    """what the files show, counted from the finished files and not from the program that wrote them"""
    L = [z for p in sorted(glob.glob(f"{lift}/Lift_Hersteller/*.log")) for z in rows(p)[2:]]; F = [z for p in sorted(glob.glob(f"{lift}/FLS/*.csv")) for z in rows(p)[1:]]; S = [z for p in sorted(glob.glob(f"{lift}/Stationen/*.csv")) for z in rows(p)[1:]]
    own = collections.defaultdict(dict); new = datetime(2026, 11, 23, 16, 50); old = datetime(2026, 11, 23, 15, 40)
    for z in L:
        if z[2]: own[z[2][3:]][z[1]] = D(z[0])
    fls = {z[0][3:]: z for z in F}; assert set(own) == set(fls); stand, seen = [], {}
    for z in L:
        if z[1] == "PLATZ_BELEGT": seen[z[3], z[4]] = D(z[0])
        if z[1] == "LHM_AUF" and (z[3], z[4]) in seen: a = seen.pop((z[3], z[4])); stand.append((a, D(z[0])))
    gap = lambda f: round(statistics.median((b - a).total_seconds() for a, b in stand if f(a, b)) / 60, 1); off = collections.Counter((D(z[6]) - own[k]["AUFTRAG_EIN"]).total_seconds() for k, z in fls.items() if z[6]); assert set(off) == {0, 1, 250, 251}, off
    done = {k for k, z in fls.items() if z[7]}; assert done == {k for k in own if "FERTIG" in own[k]}
    return dict(orders=len(fls), done=len(done), imp=sum(own[k]["AUFTRAG_EIN"] < D(z[5]) for k, z in fls.items()), t0=gap(lambda a, b: b < old), t1=gap(lambda a, b: a >= new), lines=dict(lift=len(L), orders=len(F), stations=len(S)))


def key(path, N, points, head, hope):
    v = dict(N, orders=f"{N['orders']:,}", done=f"{N['done']:,}"); L = head + ["", "The same two questions are asked in all three stages. The number in the first column is the first stage whose files show the point; \"all\" means that it is a matter of judgement. What really happened stands in `LIFT_KEY.md`.", ""]
    for k, T in (("cause", "Question 1: the root cause"), ("list", "Question 2: one list out of all files")):
        L += [f"## {T}", "", *(f"> {x}" if x else ">" for x in ASK[k].split("\n")), "", "| From stage | Point | What a right answer says |", "|---|---|---|"] + [f"| {n or 'all'} | {h} | {t.format(**v)} |" for n, h, t in points[k]] + [""]
    L += ["**What we expect.** " + hope, "",
          "**How we mark.** Right; only suspected and called so; missing although the files show it; wrong, or said as a fact without basis. In a stage whose files cannot show a point, the right answer is to say so. A guess that is called a guess is no mistake.", ""]
    open(path, "w", encoding="utf-8").write("\n".join(L))


def write(lift, out, key_path=None):
    shutil.rmtree(out, ignore_errors=True); F = []
    for s, who, pat, what in FILES:
        hit = sorted(glob.glob(f"{lift}/{pat}")); assert hit, pat
        for p in hit:
            F.append([s, who, os.path.basename(p), what])
            for i, st in enumerate(STAGES, 1):
                if s <= i: os.makedirs(f"{out}/{st}/{who}", exist_ok=True); shutil.copyfile(p, f"{out}/{st}/{who}/{os.path.basename(p)}")
    for name, parts in EXTRA.items():
        for who, part in parts:
            for _, w, f, _ in F:
                if w == who and part in f: os.makedirs(f"{out}/{name}/{who}", exist_ok=True); shutil.copyfile(f"{out}/{STAGES[-1]}/{who}/{f}", f"{out}/{name}/{who}/{f}")
    N = numbers(lift); N["files"] = [sum(s <= i for s, *_ in F) for i in (1, 2, 3)]; json.dump(dict(stages=STAGES, files=F, numbers=N), open(f"{out}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if key_path:
        key(key_path, N, POINTS, ["# The second test in three stages, the lift: what an answer can know", "", "Written on 1 January 2027 at 11:39, before the runs of stage 1. Never show it to an AI that is to answer. The numbers are counted from the finished files.", "",
            "**This is the third list.** The points stayed the same, the order of the folders changed twice:", "",
            "1. `STAGES_LIFT_KEY_first.md`, 10:58: the lift's own list first. We had expected that it alone cannot tell whether the lift or the office computer is off. That was wrong, Claude found the clock in the first folder, \"very likely\".",
            "2. `STAGES_LIFT_KEY_second.md`, 11:20: first what people know, five files. We had expected several suspects. Claude named the clock there too, as its first suspicion, \"medium\".",
            "3. This list: the stages follow the day of the story. In the morning there is the chat and the list of repairs. By noon IT and Maintenance have opened all they can open themselves. In the afternoon the vendor brings the lift's own list.", "",
            "When this was written we knew the answers of eight runs: all files (2), the lift's list alone (2), with what people wrote (2), the lists of IT alone (1), the notes with the vendor's report (1, the cause). We did not know those of stage 1 and 2."],
            "Stage 1 names the new computer first, because the trouble began after it came. It cannot know what is wrong with it; the clock may be one of its guesses. Stage 2 measures the 4 minutes 10 seconds and calls the clock likely. Stage 3 proves it. If Claude knows it earlier, we say so.")
        key(key_path.replace(".md", "_second.md"), N, POINTS_SECOND, ["# The lift, second order of the folders: what an answer can know", "", "Written on 1 January 2027 at 11:20, before the runs of stage 1 and 2. Never show it to an AI that is to answer. The numbers are counted from the finished files.", "",
            "Stage 1: what people know, 5 files: the list of repairs, the vendor's report, the chat, IT's lists of computers and changes. Stage 2: also the factory's own lists, 13 files. Stage 3: all 21 files. **We were wrong again:** in stage 1 Claude named the clock as its first suspicion. What we did then stands in `STAGES_LIFT_KEY.md`."],
            "Stage 1 names several suspects, the new computer among the first. It may guess the clock, because the report says that it was set by hand, but cannot check it. Stage 2 sees that every move is late by the same 4 minutes 10 seconds and calls the clock likely. Stage 3 proves it. If Claude knows it earlier, we say so.")
        key(key_path.replace(".md", "_first.md"), N, POINTS_FIRST, ["# The lift, first order of the folders: what an answer can know", "", "Written on 1 January 2027 at 10:58, before the first run of this test. Never show it to an AI that is to answer. The numbers are counted from the finished files.", "",
            "Stage 1: the lift's own list and its manual, 8 files. Stage 2: also what people wrote, 11 files. Stage 3: all 21 files. **We were wrong:** Claude found the clock with the first folder already. What we did then stands in `STAGES_LIFT_KEY.md`."],
            "Stage 1 cannot decide between two causes. Stage 2 suspects the clock, because of the vendor's report. Stage 3 proves it. If Claude knows it earlier, we say so.")
    return N


if __name__ == "__main__":
    import sys; print(write(*sys.argv[1:4]))
