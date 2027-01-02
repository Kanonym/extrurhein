"""python3 tools/tests.py  ->  tests/, the one place for everybody who wants the files of a test: plain folders to look at, a zip beside each, the question, and a page that says what is what.

The files are copies of what build.py writes into out/. The words of the pages come from viewer/factory/tests_words.py, the same ones that stand on the website.
"""
import os, shutil, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path[:0] = [f"{ROOT}/tools", f"{ROOT}/viewer/factory", ROOT]
import start, tests_words as W
WEB = "https://kanonym.github.io/extrurhein/viewer/factory"


def count(d): return sum(len(f) for _, _, f in os.walk(d))


def zipped(src, dst, name):
    """the folder as it is, and the same as a zip beside it"""
    n = count(f"{ROOT}/{src}"); shutil.copytree(f"{ROOT}/{src}", f"{dst}/{name}"); start.pack(f"../tests/{os.path.relpath(dst, ROOT + '/tests')}/{name}", f"{dst}/{name}", name); return n


def page(path, text): open(path, "w", encoding="utf-8").write(text.strip() + "\n")


if __name__ == "__main__":
    out = f"{ROOT}/tests"; shutil.rmtree(out, ignore_errors=True); top = []
    for t in W.TESTS:
        d = f"{out}/{t['dir']}"; os.makedirs(d); row = []
        for i, f in enumerate(t["folders"]):
            n = zipped(f["src"], d, f["dir"]); assert n == f["n"], (f["dir"], n, f["n"])
            row.append(f"| {i + 1} | [{f['n']} files]({f['dir']}) | {f['plus'] or 'the first ones'} | {f['says']} | {W.MARK[f['kind']]} **{f['word']}** | [report]({WEB}/reports/{t['id']}_{i + 1}.html) |")
        page(f"{d}/Question.md", f"# The message, word for word\n\nType it in Claude Code, in the folder of your choice, or in the Claude app after you have added the folder. The first word switches on the skill.\n\n```\n{W.message(t)}\n```")
        page(f"{d}/README.md", f"""# {t['name']}: {t['ask']}

{t['case']}

**[Look at it on the website]({WEB}/tests.html#{t['id']}-1)**: what lay in the folder, what Claude wrote, and whether it was true.

| Folder | What is in it | New in this folder | What Claude says | True? | Claude's page |
|---|---|---|---|---|---|
{chr(10).join(row)}

**Do it yourself.** Press a folder to look at its files. To take one along, press the zip of the same name, then the download button on the page that opens. The message for Claude: [Question.md](Question.md).

<details><summary><b>What is true.</b> Open this only when you have your own answer</summary>

{t['true']}

</details>

{t['learn']}

The files are German, as they would be in such a factory. Company, people and files are invented. Claude's answers are real: Claude Code with {W.MODEL} and the plugin Claude for Manufacturing {W.PLUGIN}, 2 January 2027, a new Claude for every folder. Every folder was asked twice, with the same result. That is still an example, not a statistic.""")
        top.append(f"| **[{t['name']}]({t['dir']})**{'<br>' + t['tag'] if t['tag'] else ''} | {t['ask']} | " + "<br>".join(f"[{f['n']} files]({t['dir']}/{f['dir']}): {W.MARK[f['kind']]} {f['word']}" for f in t["folders"]) + f" | {t['short']} |")
    d = f"{out}/{W.SIX_DIR}"; os.makedirs(d); six = []
    for q in W.SIX:
        n = zipped(q["src"], d, q["dir"]); assert n == q["n"], (q["dir"], n, q["n"]); six.append(f"| {q['who']} | {q['ask']} | [{n} files]({q['dir']}) | `{q['skill']}` | [watch]({WEB}/index.html#{q['id']}) · [its page]({WEB}/reports/{q['run'] or 'lift_4'}.html) |")
    page(f"{d}/README.md", f"""# Six everyday questions

One folder for each question, as one person had collected it. *Watch*: minute by minute what Claude does with it. *Its page*: what Claude Code made of it (for the lift: of the biggest folder of the [Lift Test](../2_Lift_Test)).

| Who asks | The question | The folder | Skill | |
|---|---|---|---|---|
{chr(10).join(six)}

To take a folder along, press the zip of the same name, then the download button on the page that opens. The messages for Claude: [Questions.md](Questions.md).""")
    page(f"{d}/Questions.md", "# The messages, word for word\n\nType the one you need in Claude Code, in its folder, or in the Claude app after you have added the folder. The first word switches on the skill.\n\n" + "\n\n".join(f"## {q['who']}: {q['ask']}\n\nFolder: [{q['dir']}]({q['dir']})\n\n```\n{W.message(q['run'] or 'lift')}\n```" for q in W.SIX))
    page(f"{out}/README.md", f"""# The tests

An invented factory, real answers. Press a test to see its folders and its question.

| Test | The question | The folders, and was Claude right? | What it shows |
|---|---|---|---|
{chr(10).join(top)}
| **[Six everyday questions]({W.SIX_DIR})** | a breakdown, a defect report, a morning report, three offers, a customer, four lists | one folder each | how Claude works, minute by minute |

**[All of it on one page of the website]({WEB}/index.html)**""")
    print("tests/:", count(out), "files")
