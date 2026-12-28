"""python3 build.py  ->  out/plant_raw, out/plant_aligned, out/company, out/answer_key, out/flow.json, out/company.json   (same files every time)"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim.plant import *; from sim.clock import *; from sim import records, key, viewer, company
here = os.path.dirname(os.path.abspath(__file__)); out = f"{here}/out"
shutil.rmtree(out, ignore_errors=True)
p = Plant(True).run(); q = Plant(False).run()
records.raw(p, f"{out}/plant_raw"); records.clean(p, f"{out}/plant_aligned")
key.write(p, q, f"{out}/answer_key"); viewer.write(p, q, f"{out}/flow.json")
company.write(p, f"{out}/plant_raw", f"{out}/company", f"{out}/answer_key")
print(sum(len(f) for _, _, f in os.walk(f"{out}/plant_raw")), "raw files")
print(sum(len(f) for _, _, f in os.walk(f"{out}/company")), "company files")
