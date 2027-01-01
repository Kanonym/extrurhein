"""python3 tools/three_folders.py  ->  for each of the two examples the picture "The same two questions, three folders" (images/three_folders.svg, three_folders_lift.svg) and a preview for links to its page (images/preview_stages.png, preview_stages_lift.png, 1200 x 627)
Words from viewer/factory/stages_words.py and stages_lift_words.py, squares counted from out/stages.json and out/stages_lift.json, minutes from the recorded runs. Needs playwright; CHROME=/path/to/chrome if needed."""
import collections, html, importlib, json, os, sys
from playwright.sync_api import sync_playwright
W = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path[:0] = [f"{W}/viewer/factory"]
if len(sys.argv) < 2:                                         # both, one after the other
    for k in ("holes", "lift"): os.system(f'"{sys.executable}" "{os.path.abspath(__file__)}" {k}')
    sys.exit()
EX = sys.argv[1]; X = importlib.import_module(dict(holes="stages_words", lift="stages_lift_words")[EX]); SRC, RUN, Q2, SVG, PNG = dict(holes=("stages", "2027-01-01_stages", "output", "three_folders", "preview_stages"), lift=("stages_lift", "2027-01-01_lift_stages", "list", "three_folders_lift", "preview_stages_lift"))[EX]
RUN = f"{W}/runs/{RUN}"; D = json.load(open(f"{W}/out/{SRC}.json", encoding="utf-8")); F = D["files"]
WHAT=X.WHAT; ORDER=[d for d in WHAT if isinstance(d, str)]; NAME=X.STAGE; OUT=X.OUT; MIN=[[round(json.load(open(f"{RUN}/stage{i}_{q}/times.json"))["replies"][0]/60) for q in ("cause",Q2)] for i in (1,2,3)]
def sq(n,new): return f'<span class="sq {"n" if new else "o"}">'+"<i></i>"*n+"</span>"
rows=""
for i in (1,2,3):
    c=collections.Counter(f[1] for f in F if f[0]<=i); n=sum(c.values()); blocks=""
    for d in ORDER:
        if c[d]:
            k = sum(f[1] == d and f[0] == i for f in F); new = k > 0; old = c[d] - k          # a department can bring more files later
            blocks+=f'<div class="dep {"n" if new else "o"}{" big" if c[d]>60 else ""}"><b>{d}</b>{f"<small>{WHAT.get((d, i)) or WHAT[d]}</small>" if new else ""}<div class="two">{sq(old, False) if old else ""}{sq(k, True) if k else ""}</div></div>'
    a,b=OUT[i-1]
    rows+=f'<section><div class="in"><h2><em>{i}</em>{NAME[i-1]}<span>{n} files</span></h2><div class="deps">{blocks}</div></div><div class="ar"><svg viewBox="0 0 40 24"><path d="M2 12h33M26 3l10 9-10 9" fill="none" stroke="#1c2742" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg></div>'+"".join(f'<div class="out"><p>{x[0]}</p><small>{x[1]}</small><u>{m} minutes</u></div>' for x,m in ((a,MIN[i-1][0]),(b,MIN[i-1][1])))+"</section>"
H=f"""<!DOCTYPE html><meta charset="utf-8"><style>
@font-face{{font-family:Inter;src:url(file://{W}/viewer/factory/font/inter.woff2);font-weight:100 900}}
*{{box-sizing:border-box;margin:0}}body{{width:1600px;padding:44px 52px 34px;font:17px/1.35 Inter;color:#1c2742;background:#fff}}
h1{{font-size:40px;letter-spacing:-.025em;line-height:1.1}}.sub{{font-size:20px;color:#59647a;margin:8px 0 22px}}
.hd,section{{display:grid;grid-template-columns:640px 56px 1fr 1fr;gap:0 26px}}.hd{{border-bottom:2.5px solid #1c2742;padding-bottom:10px;align-items:end}}.hd b{{font-size:15px;letter-spacing:.02em;color:#c94f00;display:block}}.hd span{{font-size:20px;font-weight:650;line-height:1.2;display:block}}
section{{border-bottom:1.5px solid #d6dae2;padding:20px 0 20px;align-items:start}}section:last-of-type{{border-bottom:2.5px solid #1c2742}}
h2{{font-size:23px;letter-spacing:-.015em;display:flex;align-items:center;gap:11px;margin-bottom:12px}}h2 em{{font-style:normal;width:32px;height:32px;border-radius:20px;background:#1c2742;color:#fff;font-size:17px;display:grid;place-items:center}}h2 span{{margin-left:auto;font-size:18px;font-weight:600;color:#59647a}}
.deps{{display:flex;flex-wrap:wrap;gap:12px 20px}}.dep b{{font-size:15px;font-weight:650;display:block;line-height:1.2}}.dep.o b{{color:#8a94a6;font-weight:600}}.dep small{{display:block;font-size:14px;color:#59647a;line-height:1.25}}
.sq{{display:flex;flex-wrap:wrap;gap:3px;margin-top:6px;max-width:288px}}.big .sq{{max-width:604px}}.sq i{{width:9.5px;height:12.5px;border-radius:2px;background:#e8650a}}.sq.o i{{background:#b9c2d2}}
.two{{display:flex;gap:3px}}.ar{{margin-top:2px}}.ar svg{{width:52px}}.out p{{font-size:23px;font-weight:650;line-height:1.24;letter-spacing:-.012em;text-wrap:balance}}.out small{{display:block;font-size:17px;color:#59647a;margin-top:8px;line-height:1.35}}.out u{{display:block;text-decoration:none;font-size:14.5px;color:#8a94a6;margin-top:10px}}
.ft{{display:flex;gap:26px;align-items:center;font-size:15px;color:#59647a;margin-top:14px}}.ft i{{display:inline-block;width:10px;height:13px;border-radius:2px;margin-right:7px;vertical-align:-2px}}
</style><h1>{X.W['h']}</h1><p class="sub">{X.PICTURE[0]} Claude for Manufacturing is asked three times, each time a new one that knows nothing of the others. Only the folder grows.</p>
<div class="hd"><div><b>INPUT</b><span>What lies in the folder</span></div><div></div><div><b>OUTPUT 1</b><span>{X.ASKS[0]}</span></div><div><b>OUTPUT 2</b><span>{X.ASKS[1]}</span></div></div>{rows}
<div class="ft"><span><i style="background:#e8650a"></i>new in this stage</span><span><i style="background:#b9c2d2"></i>already there</span><span style="margin-left:auto">ExtruRhein is invented, the six runs are real: 1 January 2027, one run for each question and folder</span></div>"""

# the preview: one line for each folder
def line(i):
    n = sum(f[0] <= i for f in F); new = sum(f[0] == i for f in F); return f'<section><div class="l"><h2><em>{i}</em>{NAME[i - 1]}<span>{n} files</span></h2>{sq(n - new, False).replace("</span>", "") if n > new else '<span class="sq n">'}{sq(new, True)[len('<span class="sq n">'):].replace("<i>", '<i class="n">') if n > new else "<i></i>" * n + "</span>"}</div><svg viewBox="0 0 40 24"><path d="M2 12h33M26 3l10 9-10 9" fill="none" stroke="#1c2742" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg><p>{OUT[i - 1][0][0]}</p></section>'
P = H[:H.index("</style>")] + """
body{width:1200px;height:627px;padding:38px 46px}h1{font-size:44px}.sub{font-size:20px;margin:6px 0 14px}section{grid-template-columns:600px 52px 1fr;gap:0 24px;padding:25px 0;align-items:center;border-top:1.5px solid #d6dae2;border-bottom:0!important}section svg{width:52px}
p{font-size:25px;font-weight:680;line-height:1.22;letter-spacing:-.014em;text-wrap:balance}h2{font-size:24px;margin-bottom:8px}.sq,.sq.n,.sq.o{max-width:600px}.sq i.n{background:#e8650a}</style>""" + f'<h1>{X.PICTURE[1]}</h1><div class="sub">{X.PICTURE[2]}</div>' + "".join(line(i) for i in (1, 2, 3)) + '<div class="sub" style="border-top:1.5px solid #d6dae2;padding-top:14px;margin:0">The factory is invented. The runs are real.</div>'
JS = """()=>{const T=[],S=[],A=[],R=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
while(n=w.nextNode()){if(!n.data.trim()||n.parentElement.closest('style'))continue;const c=getComputedStyle(n.parentElement);let line=null;
 for(let i=0;i<n.data.length;i++){const r=document.createRange();r.setStart(n,i);r.setEnd(n,i+1);const b=r.getBoundingClientRect();if(!b.width&&n.data[i]!==' ')continue;if(!b.width)continue;
  if(line&&Math.abs(line.y-b.top)<3){line.t+=n.data[i];line.r=b.right}else{line={t:n.data[i],x:b.left,y:b.top,h:b.height,r:b.right,f:parseFloat(c.fontSize),w:c.fontWeight,c:c.color};T.push(line)}}}
document.querySelectorAll('.sq').forEach(q=>{const rows={};[...q.children].forEach(i=>{const b=i.getBoundingClientRect();const k=Math.round(b.top*10)/10;(rows[k]=rows[k]||[]).push(b)});const c=getComputedStyle(q.children[0]).backgroundColor;
 Object.values(rows).forEach(r=>S.push([r[0].left,r[0].top,r.length,r[0].width,r[0].height,r.length>1?r[1].left-r[0].left:0,c]))});
document.querySelectorAll('.ar svg').forEach(s=>{const b=s.getBoundingClientRect();A.push([b.left,b.top,b.width,b.height])});
document.querySelectorAll('.hd,section').forEach(s=>{const b=s.getBoundingClientRect(),c=getComputedStyle(s);R.push([b.left,b.bottom-parseFloat(c.borderBottomWidth)/2,b.right,parseFloat(c.borderBottomWidth),c.borderBottomColor])});
document.querySelectorAll('h2 em').forEach(s=>{const b=s.getBoundingClientRect();R.push(['o',b.left+b.width/2,b.top+b.height/2,b.width/2])});
document.querySelectorAll('.ft i').forEach(s=>{const b=s.getBoundingClientRect();S.push([b.left,b.top,1,b.width,b.height,0,getComputedStyle(s).backgroundColor])});
return {T,S,A,R,h:document.documentElement.scrollHeight}}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox", "--allow-file-access-from-files"]); t = f"{W}/images/.three.html"
    try:
        open(t, "w", encoding="utf-8").write(H); pg = b.new_page(viewport=dict(width=1600, height=900)); pg.goto(f"file://{t}"); pg.wait_for_timeout(400); d = pg.evaluate(JS)
        open(t, "w", encoding="utf-8").write(P); pg = b.new_page(viewport=dict(width=1200, height=627)); pg.goto(f"file://{t}"); pg.wait_for_timeout(400); pg.screenshot(path=f"{W}/images/{PNG}.png"); print("preview", pg.evaluate("document.documentElement.scrollHeight"))
    finally: os.remove(t); b.close()
def col(c): v = [int(float(x)) for x in c[c.index("(") + 1:-1].split(",")[:3]]; return "#%02x%02x%02x" % tuple(v)
n = lambda x: f"{x:.1f}".rstrip("0").rstrip("."); O = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 {d["h"]}" font-family="Inter,-apple-system,Helvetica,Arial,sans-serif">', f'<rect width="1600" height="{d["h"]}" fill="#fff"/>']
for r in d["R"]:
    O.append(f'<circle cx="{n(r[1])}" cy="{n(r[2])}" r="{n(r[3])}" fill="#1c2742"/>' if r[0] == "o" else f'<path d="M{n(r[0])} {n(r[1])}H{n(r[2])}" stroke="{col(r[4])}" stroke-width="{n(r[3])}"/>')
for c in sorted({s[6] for s in d["S"]}):
    O.append(f'<g stroke="{col(c)}" stroke-width="12.5" stroke-dasharray="9.5 3">' + "".join(f'<path d="M{n(x)} {n(y + h / 2)}h{n((k - 1) * st + w)}"/>' for x, y, k, w, h, st, q in d["S"] if q == c) + "</g>")
O.append('<g fill="none" stroke="#1c2742" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round">' + "".join(f'<path d="M{n(x + 2.6)} {n(y + h / 2)}h43m-12-11.7l13 11.7-13 11.7"/>' for x, y, w, h in d["A"]) + "</g>")
G = {}
for t in d["T"]:
    s = t["t"].strip()
    if s: G.setdefault((t["f"], t["w"], col(t["c"])), []).append(f'<text x="{n(t["x"])}" y="{n(t["y"] + t["h"] * .78)}" textLength="{n(t["r"] - t["x"] - (t["f"] * .28 if t["t"].endswith(" ") else 0))}">{html.escape(s, quote=False)}</text>')
for (f, w, c), L in G.items(): O.append(f'<g font-size="{n(f)}" font-weight="{w}" fill="{c}">' + "".join(L) + "</g>")
O.append("</svg>"); open(f"{W}/images/{SVG}.svg", "w", encoding="utf-8").write("\n".join(O) + "\n")
print(f"images/{SVG}.svg", os.path.getsize(f"{W}/images/{SVG}.svg"), f"bytes, images/{PNG}.png", os.path.getsize(f"{W}/images/{PNG}.png") // 1000, "KB")
