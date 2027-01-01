"""Counts the words of the reply (limit 80, the last line included) and looks for things that must not be in it.
Run:  python3 06_check_reply.py | tee 06_check_reply.txt
"""
import pathlib
import re

t = pathlib.Path("/srv/cases/folder/reply_1.md").read_text(encoding="utf-8")
w = [x for x in re.sub(r"[*`]", "", t).split() if re.search(r"\w", x)]
body = [x for x in re.sub(r"[*`]", "", t.split("\n---\n")[0]).split() if re.search(r"\w", x)]
print("words in all:", len(w), "| words above the three dashes:", len(body), "| limit 80")
print("personnel numbers:", re.findall(r"\bP-\d+", t) or "none")
print("plan is there:", pathlib.Path("/srv/cases/folder/One_folder/results/connection-plan.html").is_file())
