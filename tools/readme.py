"""python3 tools/readme.py  ->  README.md, the first thing people see on GitHub. Results, folders and words come from viewer/factory/tests_words.py, the minutes from the recorded runs. Everything longer stands in DETAILS.md."""
import json, os, re, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path[:0] = [f"{ROOT}/viewer/factory"]
import tests_words as W
SITE = "https://kanonym.github.io/extrurhein"; PAGE = f"{SITE}/viewer/factory"; mmss = lambda s: f"{s // 60}:{s % 60:02d}"
sec = lambda t, i: json.load(open(f"{ROOT}/runs/{W.RUN}/{t['id']}_{i + 1}/run.json", encoding="utf-8"))["seconds"]
S = [sec(t, i) for t in W.TESTS for i in range(len(t["folders"]))]


def rows(t):
    R = []
    for i, f in enumerate(t["folders"]):
        R.append(f"| [**{f['n']} files**](tests/{t['dir']}/{f['dir']}) | {'+ ' + f['plus'] if f['plus'] else ''} | {f['says']} | {W.MARK[f['kind']]} **{f['word']}** | [its page]({PAGE}/reports/{t['id']}_{i + 1}.html) · [all about it]({PAGE}/tests.html#{t['id']}-{i + 1}) |")
    return "\n".join(R)


md = lambda s: s.replace("<b>", "**").replace("</b>", "**")
part = lambda t: f"""### {t['name']}: {t['ask']}{' ' + t['tag'] + '.' if t['tag'] else ''}

{t['case']}

| The folder | New in it | What Claude says | True? | |
|---|---|---|---|---|
{rows(t)}

{md(t['learn'])}
"""
six = "\n".join(f"| {q['who']} | {q['ask']} | [{q['n']} files](tests/{W.SIX_DIR}/{q['dir']}) | `{q['skill']}` | [watch]({PAGE}/index.html#{q['id']}) · [its page]({PAGE}/reports/{q['run'] or 'lift_4'}.html) |" for q in W.SIX)
TEXT = f"""# ExtruRhein: does Claude find the fault in a factory?

**[Open the page]({SITE}/)** · [the files of all tests](tests) · [do it yourself](#do-it-yourself) · [the whole factory]({PAGE}/factory.html)

[![Four tests, each with folders that grow, and whether Claude was right: blue right, light blue half right or not sure, grey does not know, orange wrong](images/all_tests.svg)]({SITE}/)

We invented a factory and built four faults into it. Then we asked Claude for the cause. First with a few files, then with more, every time a new Claude. **The factory is invented. The answers are real.** Claude is an AI that you write to. Claude for Manufacturing is a plugin for it, made by Anthropic as an example: 17 pages with rules for work in a factory.

## The four tests

Press a folder to look at its files here on GitHub. Nothing is downloaded by itself.

{chr(10).join(part(t) for t in W.TESTS)}
## What came out

{W.OUT}

## Six everyday questions

One folder each. *Watch*: recorded minute by minute, which files Claude opens, what its programs print, and which line stands behind each sentence. *Its page*: what Claude Code made of the same folder (for the lift: of the biggest folder of the Lift Test).

| Who asks | The question | The folder | Skill | |
|---|---|---|---|---|
{six}

## Do it yourself

1. **Claude Code** in a terminal, or the Claude app for Mac or Windows, with a paid plan.
2. **The plugin.** In Claude Code type `/plugin install claude-for-manufacturing@anthropic-plugin-directory`. It worked for us on a Mac with version 2.1.358. In the app: [Plugins](https://claude.ai/plugins), look for *Claude for Manufacturing*, press *Add*. Anthropic offers it for its company plans, Team and Enterprise. Not there? Ask without it: in our test the same cause, with less form.
3. **A folder.** Open [`tests`](tests) and choose a test. Beside every folder lies a zip with the same name: press it, then the download button on the page that opens. Unzip it.
4. **The question.** Each test has a `Question.md`, word for word as we typed it. Start `claude` inside the folder and paste it. In the app: a new chat, **+**, **Add folder**, paste.
5. **Compare** with Claude's pages above. Yours will use other words. For us one answer took {mmss(min(S))} to {mmss(max(S))} minutes.

**What these folders hide.** They are already filled. In a real plant that is the slow part: finding out who has which list, and getting a yes for it. [The story of the lift]({PAGE}/lift.html) shows it in 15 pictures, [Two ways to start]({PAGE}/two_ways.html) how to begin in your own plant, and [ONE_FAULT.md](ONE_FAULT.md) has an empty folder for it.

## More

| | |
|---|---|
| [DETAILS.md](DETAILS.md) | every folder of this repository, how the files are made, what is simplified, all tests so far, related work |
| [`runs`](runs) | everything Claude wrote, every program, every second. The runs of the four tests: [`runs/{W.RUN}`](runs/{W.RUN}) |
| [RUN_IT.md](RUN_IT.md) | the big case: a whole company, 1,458 files, seven messages, one to two hours |
| [`out/answer_key`](out/answer_key) | what is true in each case, written before the runs. Not for the AI that you test |

Two answers for each folder are an example, not a statistic. We made the files and the faults ourselves, and AI and plugin come from the same maker as the program that wrote the files.

Code: [MIT](LICENSE). Data, texts, pictures: [CC BY 4.0](LICENSE-DATA.md), use and change them if you name the source: ExtruRhein by Kanonym, https://github.com/Kanonym/extrurhein. Product names belong to their owners. This project is not by Anthropic and has no connection to it.
"""
assert "TODO" not in TEXT, "words are missing"
open(f"{ROOT}/README.md", "w", encoding="utf-8").write(TEXT); print("README.md", len(TEXT.split()), "words; one answer took", mmss(min(S)), "to", mmss(max(S)))
