"""Searches behind the 'not in the folder' and 'only one' sentences of the 8D.
Run: python3 17_searches_8d.py | tee 17_searches_8d.txt   (uses word_tools.py)"""
import os, re, collections
from word_tools import B, lines
files = [os.path.relpath(os.path.join(d, f), B) for d, _, ff in os.walk(B) for f in ff if "/results" not in d]
print("files searched:", len(files))
def find(what, pat, only="", show=8):
    h = [(f, l) for f in files if f.startswith(only) for l in lines(f) if re.search(pat, l, re.I)]
    c = collections.Counter(f for f, _ in h); print("\n%s | %r | hits %d in %s" % (what, pat, len(h), dict(c) if len(c) < 9 else "%d files" % len(c)))
    for f, l in h[:show]: print("   ", f, "|", l[:150])
find("filter elements in the bookings", r"FLT-", "Logistics")
find("anything booked on 29 October", r";29\.10\.2026;", "Logistics")
find("everything done on 29 October in the maintenance list", r"29\.10", "Maintenance")
find("where 7041 stands (without the message lines)", r"7041(?!\s+HINWEIS)", "", 40)
find("a rule, instruction or work plan", r"arbeitsanweisung|arbeitsplan|wartungsplan|checkliste|anweisung|reaktionsplan")
find("which element: type or fineness outside the bookings", r"µm", "", 8)
find("names of operators", r"bediener|operator|werker")
find("hall temperature", r"hallentemperatur|umgebungstemperatur")
find("spindle cooling, chiller, coolant in the maintenance list", r"kühl", "Maintenance")
