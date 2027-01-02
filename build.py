"""python3 build.py  ->  out/plant_raw, out/plant_aligned, out/company, out/answer_key, out/flow.json, out/company.json, out/lift, out/lift.json, out/cases, out/cases.json, out/stages, out/stages.json, out/stages_lift, out/stages_lift.json   (same files every time)"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim.plant import *; from sim.clock import *; from sim import records, key, viewer, company, lift, cases, stages, stages_lift, misled
here = os.path.dirname(os.path.abspath(__file__)); out = f"{here}/out"
shutil.rmtree(out, ignore_errors=True)
p = Plant(True).run(); q = Plant(False).run()
records.raw(p, f"{out}/plant_raw"); records.clean(p, f"{out}/plant_aligned")
key.write(p, q, f"{out}/answer_key"); viewer.write(p, q, f"{out}/flow.json")
company.write(p, f"{out}/plant_raw", f"{out}/company", f"{out}/answer_key")
lift.write(f"{out}/lift", f"{out}/answer_key/LIFT_KEY.md", f"{out}/lift.json")
cases.write(f"{out}/cases", f"{out}/company", f"{out}/lift")
stages.write(p, f"{out}/stages", f"{out}/company", f"{out}/answer_key/STAGES_KEY.md")
stages_lift.write(f"{out}/lift", f"{out}/stages_lift", f"{out}/answer_key/STAGES_LIFT_KEY.md")
misled.write(f"{out}/misled", f"{out}/answer_key/MISLED_KEY.md")
open(f"{out}/README.md", "w", encoding="utf-8").write("""# The files of the invented factory

| Folder | Whose folder | The question |
|---|---|---|
| `lift` | Jens, IT | Why does the lift wait? Green lamp, no alarm |
| `cases/holes` | S. Berger, Quality | Why are the holes in the wrong place since 9 November? |
| `cases/morning` | the factory manager | How did Monday go in sheet metal? |
| `cases/offers` | A. Lorenz, Purchasing | Which of the three filters can I order? |
| `cases/inquiry` | S. Adler, Sales | What does this customer really want? |
| `cases/four_lists` | Jens, IT | How do four lists get into one folder by themselves? |
| `stages` | first IT alone, then also the factory manager, then all departments | The same two questions with three folders, 23, 31 and 194 files: why are the holes in the wrong place, and how did the three machines do this week? |
| `stages_lift` | first the lift alone, then also what people wrote, then all systems | The same two questions with three folders, 8, 11 and 21 files: why does the lift wait, and what does one list out of all files show? |
| `misled` | S. Berger, Quality; the head of the sheet metal hall | Two cases in which the files lead the wrong way: too few (`Rollers_1`, `Rollers_2`), and too many bad ones (`Press_1` to `Press_3`) |
| `company` | everybody | the whole company on 20 November 2026, 1,458 files, with a README of its own |
| `plant_raw`, `plant_aligned` | | only the files about the holes: as they lie around, and put in order by hand |

`answer_key` holds the solutions. Read it last, and never give it to an AI that is to solve a case.
The files are German, as they would be. The programs in `sim` make them, the same ones every time: `python3 build.py`.
""")
print(sum(len(f) for _, _, f in os.walk(f"{out}/plant_raw")), "raw files")
print(sum(len(f) for _, _, f in os.walk(f"{out}/company")), "company files")
print(sum(len(f) for _, _, f in os.walk(f"{out}/lift")), "files of the lift case,", sum(len(f) for _, _, f in os.walk(f"{out}/cases")), "of the five other cases,", sum(len(f) for _, _, f in os.walk(f"{out}/stages/Stage 3 - All departments")), "in the last of the three stages")
