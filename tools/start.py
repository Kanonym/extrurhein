"""python3 tools/start.py  ->  start/*.zip, the folders a visitor downloads and opens in Claude. No Python needed on his side.

ExtruRhein.zip                 the whole company, every file open
ExtruRhein_closed_doors.zip    only what the factory manager may open: the same question, but the AI has to guess
ExtruRhein_set_up_done.zip     the whole company again, with the set-up from our own run (PLANT_PROFILE.md) where the plugin looks for it
ExtruRhein_one_fault.zip       the small way to begin (ONE_FAULT.md): one type of fault, an old case with a known cause and the open one
One_fault_empty.zip            the same folder, empty, for an own plant
The_lift.zip, CNC3_holes.zip, Sheet_metal_Monday.zip, Filter_offers.zip, Inquiry_Brabant.zip, One_folder.zip
                               the folders of the six cases on the start page, each as one person had collected it. The questions stand on the page and in runs/*/typed.md
ExtruRhein_Test_stage_1.zip, _2, _3
                               the same two questions with three folders: IT only, plus the factory manager, plus all departments (out/stages, viewer/factory/stages.html)
ExtruRhein_Lift_stage_1.zip, _2, _3
                               the same for the lift: its own list, plus what people wrote, plus all systems (out/stages_lift, viewer/factory/stages_lift.html)
"""
import os, shutil, sys, tempfile, zipfile
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path[:0] = [f"{ROOT}/tools", ROOT]
import case
from sim import onefault


def pack(name, src, top="ExtruRhein"):
    """same files, same bytes: fixed dates and a fixed order"""
    out = f"{ROOT}/start/{name}.zip"; n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for r, D, F in os.walk(src):
            D.sort()
            for f in sorted(F):
                p = os.path.join(r, f); i = zipfile.ZipInfo(top + "/" + os.path.relpath(p, src).replace(os.sep, "/"), (2026, 11, 20, 14, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; i.external_attr = 0o644 << 16
                z.writestr(i, open(p, "rb").read()); n += 1
    print(f"start/{name}.zip: {n} files, {os.path.getsize(out) / 1e6:.1f} MB")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as t:
        for name, full in (("ExtruRhein", True), ("ExtruRhein_set_up_done", True), ("ExtruRhein_closed_doors", False)):
            d = f"{t}/{name}"; os.makedirs(d); [shutil.copy(f"{ROOT}/start/{f}", d) for f in sorted(os.listdir(f"{ROOT}/start")) if f == "PLANT_FACTS.md"]
            shutil.copytree(f"{ROOT}/out/company", f"{d}/company") if full else case.case("lead", f"{d}/company")
            if name.endswith("set_up_done"): os.makedirs(f"{d}/plant-setup"); shutil.copy(f"{ROOT}/start/PLANT_PROFILE.md", f"{d}/plant-setup/plant-context.md")
            pack(name, d)
        onefault.write(f"{t}/one", f"{ROOT}/out/company"); pack("ExtruRhein_one_fault", f"{t}/one", "ExtruRhein_one_fault")
        onefault.template(f"{t}/empty"); pack("One_fault_empty", f"{t}/empty", "One_fault_empty")
        pack("The_lift", f"{ROOT}/out/lift", "The_lift")
        for case_, name in (("holes", "CNC3_holes"), ("morning", "Sheet_metal_Monday"), ("offers", "Filter_offers"), ("inquiry", "Inquiry_Brabant"), ("four_lists", "One_folder")): pack(name, f"{ROOT}/out/cases/{case_}", name)
        for kind, src in (("Test", "stages"), ("Lift", "stages_lift")):
            for n in (1, 2, 3): pack(f"ExtruRhein_{kind}_stage_{n}", next(f"{ROOT}/out/{src}/{d}" for d in os.listdir(f"{ROOT}/out/{src}") if d.startswith(f"Stage {n}")), f"ExtruRhein_{kind}_stage_{n}")
