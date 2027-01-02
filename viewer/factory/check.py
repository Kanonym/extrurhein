"""Checks the pages in a real browser: the three folders, the six recorded cases, the story of the lift, 20 minutes of traffic, every click, every department, every question, every file, both ways to start, every window size.

    pip install playwright && playwright install chromium     (or set CHROME=/path/to/chrome)
    python3 viewer/factory/check.py [folder for pictures]

Prints one line per check. Pictures of all stations and faults are only written when a folder is given.
"""
import os, pathlib, re, sys, urllib.parse
from playwright.sync_api import sync_playwright

PAGE = pathlib.Path(__file__).with_name('factory.html').resolve().as_uri()
CASES = PAGE.replace('factory.html', 'index.html')
START = PAGE.replace('factory.html', 'lift.html')
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
VIEW = {0: 'station', 1: 'fault', 2: 'who', 3: 'yes', 4: 'run'}
SIZES = [(1920, 1040), (1440, 900), (1366, 768), (1280, 720), (1180, 820), (1024, 768), (780, 900), (390, 844), (360, 740)]
# a clock the test can turn: run(s) plays s seconds of the page without waiting for them
CLOCK = """window.__q=[];window.requestAnimationFrame=f=>{__q.push(f);return 1};
window.__run=s=>{for(let i=0;i<s*20;i++){window.__t=(window.__t||0)+50;for(const f of __q.splice(0))f(__t)}}"""
# where every fork lift, trolley and pallet stands on the floor
LOADS = """()=>[...document.querySelectorAll('[id^=mv] use')].map(u=>{if(u.getAttribute('visibility')==='hidden'||!u.getAttribute('href'))return null;
const [a,b]=u.getAttribute('transform').match(/-?[\\d.]+/g).map(Number),X=a/(.866*16),Y=b/8;return [(X+Y)/2,(Y-X)/2]})"""

# department names that cover each other in the overview, by more than 4 pixels both ways
CLASH = """()=>{const q=[...document.querySelectorAll('.lab.d,.tag')].filter(e=>e.offsetParent&&!e.hidden).map(e=>[e.innerText.replace(/\\s+/g,' '),e.getBoundingClientRect()]),o=[];
q.forEach(([a,r],i)=>q.slice(i+1).forEach(([b,s])=>{if(Math.min(r.right,s.right)-Math.max(r.left,s.left)>4&&Math.min(r.bottom,s.bottom)-Math.max(r.top,s.top)>4)o.push(a+' / '+b)}));return o}"""


# links that would put a file on the visitor's disk without asking him
FORCED = """()=>[...document.querySelectorAll('a[href]')].filter(a=>a.hasAttribute('download')||(!/^https:\\/\\/github\\.com/.test(a.href)&&/\\.(zip|docx|xlsx|pptx|csv|md|ya?ml|py|eml|log|txt|json)([?#]|$)/i.test(a.href))).map(a=>'a click starts a download: '+a.getAttribute('href'))"""
ROOT = pathlib.Path(__file__).resolve().parents[2]


def there(url):
    """a link to the repository on GitHub leads to a folder or a file that exists in it"""
    m = re.match(r'https://github\.com/Kanonym/extrurhein/(tree|blob)/main/(.+)$', urllib.parse.unquote(url))
    return bool(m) and ((ROOT / m[2]).is_dir() if m[1] == 'tree' else (ROOT / m[2]).is_file())


def tests(b, say):
    """tests.html: every folder of the four tests, its page, its answer, its steps, in every window size"""
    url, mess, n = PAGE.replace('factory.html', 'tests.html'), [], dict(folders=0, pages=0, answers=0, steps=0, links=0)
    for w, h in SIZES + [(1024, 600), (320, 640)]:
        c = b.new_context(viewport={'width': w, 'height': h}, color_scheme='dark' if w == 1366 else 'light', reduced_motion='reduce')
        p = c.new_page()
        p.on('pageerror', lambda e: mess.append(f'{w}: {e}'))
        p.goto(CASES)
        p.wait_for_timeout(250)
        goes = p.evaluate("[...document.querySelectorAll('.gt a.ti')].map(a=>a.getAttribute('href').split('#')[1])")
        len(goes) == 12 or mess.append(f'{w}: {len(goes)} fields on the start page')
        mess += [f'{w}, start page: {x}' for x in p.evaluate(FORCED)]
        for k in goes:
            p.goto(url + '#' + k)
            p.wait_for_timeout(120)
            n['folders'] += 1
            p.evaluate("document.querySelector('.tiles [aria-current]').getAttribute('href')").endswith('#' + k) or mess.append(f'{w}, {k}: another folder is open')
            for v in ('page', 'ans', 'stp'):
                p.evaluate(f"document.querySelector('[data-v={v}]').click()")
                p.wait_for_timeout(250 if v == 'page' else 40)
                if v == 'page':
                    f = p.frame_locator('#v iframe').locator('body')
                    len(f.inner_text()) > 1500 and (n.__setitem__('pages', n['pages'] + 1) or True) or mess.append(f'{w}, {k}: the page of Claude is empty')
                elif v == 'ans':
                    ok = p.evaluate("()=>{const i=document.querySelector('#v img');return document.querySelector('#v .term').innerText.length>1500&&(!i||i.complete&&i.naturalWidth>900)}")
                    n['answers'] += bool(ok)
                    ok or mess.append(f'{w}, {k}: its answer')
                else:
                    s = p.locator('#v li').count()
                    n['steps'] += s
                    s >= 5 or mess.append(f'{w}, {k}: {s} steps')
                p.evaluate('document.documentElement.scrollWidth>innerWidth') and mess.append(f'{w}x{h}, {k}, {v}: wider than the window')
            small = p.evaluate("[...document.querySelectorAll('main *')].filter(e=>e.offsetParent&&[...e.childNodes].some(t=>t.nodeType===3&&t.data.trim())&&parseFloat(getComputedStyle(e).fontSize)<12.4).map(e=>e.textContent.slice(0,30))")
            small and mess.append(f'{w}, {k}: too small to read: {small[:3]}')
            g = p.evaluate("[...document.querySelectorAll('a[href*=\"github.com/Kanonym\"]')].map(a=>a.href)")
            n['links'] += len(g)
            mess += [f'{w}, {k}: {u} leads nowhere' for u in g if not there(u)] + [f'{w}, {k}: {x}' for x in p.evaluate(FORCED)]
        c.close()
    say(not mess, f'the four tests: {n} in {len(SIZES) + 2} window sizes: {mess[:8]}')


def page(browser, w=1440, h=900, clock=False, dark=False):
    c = browser.new_context(viewport={'width': w, 'height': h}, color_scheme='dark' if dark else 'light')
    c.route('**/*googleapis*', lambda r: r.abort())
    p = c.new_page()
    p.errs = []
    p.on('pageerror', lambda e: p.errs.append(str(e)))
    if clock:
        p.add_init_script(CLOCK)
    p.goto(PAGE)
    p.wait_for_timeout(300)
    return p


def settle(p):
    """waits until the picture has stopped moving"""
    last = None
    for _ in range(60):
        p.wait_for_timeout(250)
        now = p.get_attribute('#svg', 'viewBox')
        if now == last:
            return
        last = now


def replay(p, say, settle, title):
    """the recorded run: play it, move the slider, open every step and every document"""
    p.evaluate('__go(4,-1)')
    settle(p)
    n = lambda: sum(int(x) for x in p.locator('.lab.d:visible i').all_inner_texts())
    first = n()
    p.click('#pl')
    p.wait_for_timeout(7000)
    ran = p.inner_text('#ck')
    p.click('#pl')
    half = n()
    p.evaluate("(e=>{e.value=e.max;e.oninput({target:e})})(document.querySelector('#sl'))")
    full = n()
    say(title().startswith('Claude at work') and first == 0 < half < full and ran != '0:00', f'the recorded run plays: {ran} on the clock after seven seconds, {half} files opened, {full} at the end')
    pages = papers = 0
    while p.inner_text('#next') != 'Next view':
        p.click('#next')
        settle(p)
        pages += 1
        for i in range(p.locator('#pan [data-doc]').count()):
            p.locator('#pan [data-doc]').nth(i).click()
            p.wait_for_function("!document.querySelector('#ex').innerText.startsWith('Loading')")
            papers += len(p.inner_text('#ex .dc')) > 300
            p.click('#back')
    say(pages == p.evaluate('__steps') + 2 and papers > 3 and not p.errs, f'{pages} pages of the run and {papers} documents open')


# speech bubbles and labels of the page "Two ways to start" that cover each other or stick out of their picture
MESS = """()=>{const o=[];document.querySelectorAll('.pic').forEach(e=>{const f=e.getBoundingClientRect(),q=[...e.querySelectorAll('.bub,.tag')].map(x=>[x.innerText,x.getBoundingClientRect()]);
q.forEach(([a,r],i)=>{if(r.left<f.left-1||r.right>f.right+1||r.top<f.top-1||r.bottom>f.bottom+1)o.push(a+' sticks out');q.slice(i+1).forEach(([b,s])=>{if(Math.min(r.right,s.right)-Math.max(r.left,s.left)>3&&Math.min(r.bottom,s.bottom)-Math.max(r.top,s.top)>3)o.push(a+' / '+b)})})});return o}"""


def ways(b, say):
    """two_ways.html: every step, every answer, the copy buttons, the film, small screens"""
    url = PAGE.replace('factory.html', 'two_ways.html')
    mess, wide = [], []
    for w, h in SIZES:
        c = b.new_context(viewport={'width': w, 'height': h})
        c.route('**/*googleapis*', lambda r: r.abort())
        p = c.new_page()
        p.errs = []
        p.on('pageerror', lambda e: p.errs.append(str(e)))
        p.goto(url)
        n = papers = 0
        while True:
            n += 1
            p.wait_for_timeout(1400)
            mess += [f'{w}: {n}: {x}' for x in p.evaluate(MESS)]
            if w == 1440:
                for i in range(p.locator('.say [data-doc]').count()):
                    p.locator('.say [data-doc]').nth(i).click()
                    papers += len(p.inner_text('#dt')) > 1000
                    p.click('#dx')
            if p.inner_text('#next') != 'Next':
                break
            p.click('#next')
        wide += [w] * (p.evaluate('document.documentElement.scrollWidth-innerWidth') > 0)
        if w == 1440:
            say(n == 7 and papers == 5 and not p.errs, f'two ways to start: {n} steps, {papers} whole answers open, script errors: {p.errs}')
            q = p.locator('#do blockquote').count()
            say(q == p.locator('#do blockquote button').count() == 5 and all(there(u) for u in p.evaluate("[...document.querySelectorAll('.dl a')].map(a=>a.href)")) and p.locator('.dl a').count() == 3 and not p.evaluate(FORCED) and p.locator('.pl_ .n').count() == 9, f'its guide has {q} texts to copy, 3 links to folders and a plan of nine steps')
            p.go_back()
            p.wait_for_timeout(300)
            say(p.locator('.steps [aria-current]').inner_text().startswith('6'), 'the back button of the browser goes one step back')
        c.close()
    say(not mess, f'its labels are free in {len(SIZES)} window sizes: {mess}')
    say(not wide, f'and nothing is wider than the window: {wide}')
    p = page(b)
    p.goto(url + '#film-1-play')
    p.wait_for_timeout(10800)
    say(p.locator('#next').is_hidden() and p.locator('.steps [aria-current]').inner_text().startswith('2'), 'as a film it goes on by itself, without buttons')
    mess = []                                                                     # the film as it is recorded, lying and upright
    for w, h in ((1920, 1080), (1080, 1920)):
        c = b.new_context(viewport={'width': w, 'height': h})
        c.route('**/*googleapis*', lambda r: r.abort())
        p = c.new_page()
        p.goto(url + '#film-1')
        for n in range(1, 8):
            p.wait_for_timeout(1300)
            mess += [f'{w}: {n}: {x}' for x in p.evaluate(MESS)]
            m = p.evaluate("(()=>{const r=document.querySelector('main').getBoundingClientRect(),n=document.querySelector('#note').getBoundingClientRect(),d=document.documentElement;return[r.left,r.top,r.right-innerWidth,r.bottom-innerHeight,n.bottom-innerHeight,d.scrollWidth-innerWidth,d.scrollHeight-innerHeight]})()")
            mess += [f'{w}: {n}: does not fit {m}'] * (min(m[:2]) < -1 or max(m[2:]) > 1)
            p.keyboard.press('ArrowRight')
        c.close()
    say(not mess, f'and it fits a lying and an upright screen: {mess}')


def lift(b, say):
    """lift.html: the lift that waits. Every screen in every window size, the four lists, the time line, the way back"""
    mess, seen = [], []
    for w, h in SIZES:
        c = b.new_context(viewport={'width': w, 'height': h}, color_scheme='dark' if w == SIZES[1][0] else 'light', reduced_motion='reduce' if w == 1280 else 'no-preference')      # one window without motion: a loop without waiting would freeze the page
        p = c.new_page()
        p.on('pageerror', lambda e: mess.append(f'{w}: {e}'))
        p.goto(START)
        p.wait_for_timeout(400)
        n = 0
        while True:
            n += 1
            p.wait_for_timeout(260)
            q = p.evaluate("""()=>{const P=document.querySelector('#pan'),M=document.querySelector('#map').getBoundingClientRect(),d=document.documentElement,o=[];
                if(d.scrollWidth>innerWidth)o.push('wider than the window');if(innerWidth>=1000&&P.scrollHeight>P.clientHeight+2)o.push('the text does not fit');const B=document.querySelector('#big');if(!B.hidden&&B.scrollHeight>B.clientHeight+2&&innerWidth>=1000)o.push('the picture does not fit');if(!B.hidden&&innerWidth<1000&&B.scrollWidth>B.clientWidth+1)o.push('the picture is too wide');
                document.querySelectorAll('.lab,.ck,#got').forEach(e=>{const r=e.getBoundingClientRect();if(!e.hidden&&r.width&&(r.left<M.left-2||r.right>M.right+2||r.top<M.top-2||r.bottom>M.bottom+2))o.push('outside: '+e.innerText)});return o}""")
            mess += [f'{w}x{h}, {p.inner_text("h2")}: {x}' for x in q]
            if p.inner_text('#next') == 'Try it yourself':
                break
            p.click('#next')
        seen.append(n)
        if w == 1440:
            p.go_back()
            p.wait_for_timeout(200)
            say(p.inner_text('h2') == 'What still needs people', 'the lift: the back button of the browser goes one screen back')
            p.click('#ch li:nth-child(3) button')
            p.wait_for_timeout(200)
            say(p.locator('.g4 .pp').count() == 4 and p.locator('.g4 .tick, .g4 .v').count() == 4, 'the lift: four lists, and each says fine')
            p.goto(START + '#two-clocks')
            p.wait_for_timeout(300)
            move = lambda v: (p.evaluate("v=>{const s=document.querySelector('#sl');s.value=v;s.dispatchEvent(new Event('input'))}", v), p.wait_for_timeout(60), p.inner_text('#msg'))[2]
            a, z, f = move(60), move(330), move(246)
            say('cannot be' in a and 'Too far' in z and '4 minutes 10 seconds' in f and p.locator('#fit.ok').count() == 1, 'the lift: the list slides until all three pairs fit')
            p.goto('about:blank')
            p.goto(START + '#the-answer')
            p.wait_for_timeout(400)
            said = ' '.join((pathlib.Path(__file__).resolve().parents[2] / 'runs/2026-12-28_lift/reply_1.md').read_text(encoding='utf-8').split('Details:')[0].replace('**', '').split())
            small = p.locator('.pg img').bounding_box()['width']
            p.click('.pg')
            large = p.locator('.pg img').bounding_box()['width']
            p.click('.pg')
            say(' '.join(p.inner_text('.an .ty').replace('Claude answers', '').split()) == said and p.evaluate("document.querySelector('.pg img').naturalWidth") == 910 and large > 1.8 * small, "the lift: Claude's answer stands there word for word, and a press makes its report large enough to read")
            for old, new in (('story-3', 'index.html'), ('begin', 'index.html'), ('holes', 'factory.html#holes'), ('run', 'factory.html#run')):
                p.goto('about:blank')
                p.goto((START if new.startswith('factory') else PAGE) + '#' + old)
                p.wait_for_timeout(500)
                if new not in p.url:
                    mess.append(f'{old} leads to {p.url}')
            p.goto('about:blank')
            p.goto(START)
            p.wait_for_timeout(200)
            p.evaluate('__lift.go(14)')
            p.click('#next')
            p.wait_for_selector('#try .six')
            say('index.html#try' in p.url and p.locator('#try .six li').count() == 6, 'the lift: the last screen leads on to the six folders')
        c.close()
    say(set(seen) == {15} and not mess, f'the lift: {seen[0]} screens in {len(SIZES)} window sizes: {mess[:6]}')


def cases(b, say):
    """index.html: six recorded runs. Every step, every proof, every file behind it, every document, in every window size"""
    mess, ids, opened, docs = [], [], 0, 0
    for w, h in SIZES + [(1024, 600), (320, 640)]:
        c = b.new_context(viewport={'width': w, 'height': h}, color_scheme='dark' if w == SIZES[1][0] else 'light', reduced_motion='reduce')
        p = c.new_page()
        p.on('pageerror', lambda e: mess.append(f'{w}: {e}'))
        p.goto(CASES)
        p.wait_for_timeout(300)
        wide = lambda what: mess.append(f'{w}x{h}, {what}: wider than the window') if p.evaluate('document.documentElement.scrollWidth>innerWidth') else None
        wide('first page')
        ids = p.evaluate("[...document.querySelectorAll('.cards a')].map(a=>a.hash.slice(1))")
        p.goto(CASES + '#try')
        p.wait_for_timeout(120)
        wide('try it yourself')
        went = p.evaluate("[...document.querySelectorAll('#try .six a.bt:not(.n)')].map(a=>a.href)")
        len(went) == 6 and all(there(u) for u in went) or mess.append(f'{w}, try it yourself: {went}')
        mess += [f'{w}, try it yourself: {x}' for x in p.evaluate(FORCED)]
        for k in ids:
            p.goto(CASES + '#' + k)
            p.wait_for_selector(f'.tabs [aria-current][href="#{k}"]')
            wide(k)
            n = p.locator('#tl button').count()
            for i in range(n):
                p.evaluate("document.querySelector('#fw').click()")
                p.wait_for_timeout(30)
                q = p.evaluate("""()=>{const o=[],T=document.querySelector('#term'),t=T.getBoundingClientRect(),l=[...document.querySelectorAll('#term .st:not([hidden])')].pop(),r=l.getBoundingClientRect();
                    if(T.scrollWidth>T.clientWidth+1)o.push('the terminal is too narrow for a line');if(r.top>t.bottom-20||r.bottom<t.top+20)o.push('the step is out of sight');['#fold','#out'].forEach(s=>{const e=document.querySelector(s);if(e.scrollWidth>e.clientWidth+1)o.push(s+' is too narrow')});return o}""")
                mess += [f'{w}x{h}, {k}, step {i + 1}: {x}' for x in q]
            if w >= 1000 and p.evaluate("[...document.querySelectorAll('.pf>li')].filter(l=>!l.querySelector('.ln').hidden).length") != 1:
                mess.append(f'{w}, {k}: the first proof is not open')
            if p.locator('.re').count() != 1 or p.locator('.pf>li').count() < 3 or p.locator('#res .fi:not([hidden])').count() < 1:
                mess.append(f'{w}, {k}: no answer at the end')
            wide(k + ', the answer')
            if w not in (1440, 390):
                continue
            for i in range(p.locator('.pf>li').count()):
                p.evaluate(f"document.querySelectorAll('.pf>li>button')[{i}].click()")
                for j in range(p.locator(f'.pf>li:nth-child({i + 1}) [data-o]').count()):
                    p.evaluate(f"document.querySelectorAll('.pf>li:nth-child({i + 1}) [data-o]')[{j}].click()")
                    p.wait_for_timeout(40)
                    ok = p.evaluate("()=>{const b=document.querySelector('#file .bd'),h=b&&b.querySelector('.hi');if(!h)return 0;const r=h.getBoundingClientRect(),q=b.getBoundingClientRect();return r.top<q.bottom&&r.bottom>q.top&&r.width>4}")
                    opened += bool(ok)
                    ok or mess.append(f'{w}, {k}: proof {i + 1}, line {j + 1} is not marked in its file')
                    p.evaluate("document.querySelector('#x').click()")
            for i in range(p.locator('#res .fi').count()):
                p.evaluate(f"document.querySelectorAll('#res .fi')[{i}].click()")
                p.wait_for_timeout(300)
                ok = p.evaluate("()=>{const i=[...document.querySelectorAll('#file img')];return i.length?i[0].complete&&i[0].naturalWidth>300:document.querySelector('#file .bd').innerText.length>200}")
                docs += bool(ok)
                ok or mess.append(f'{w}, {k}: document {i + 1} does not open')
                p.evaluate("document.querySelector('#x').click()")
            for i in range(p.locator('.pf [data-s]').count()):
                p.evaluate(f"document.querySelectorAll('.pf [data-s]')[{i}].click()")
                p.locator('#term .hitst').count() == 1 or mess.append(f'{w}, {k}: proof {i + 1} does not lead back to its step')
            for i in range(p.locator('#fold .sq button').count()):
                if i % 9 == 0:
                    p.evaluate(f"document.querySelectorAll('#fold .sq button')[{i}].click()")
                    len(p.inner_text('#file .bd')) > 200 or p.locator('#file svg').count() or mess.append(f'{w}, {k}: square {i + 1} does not open')
                    p.evaluate("document.querySelector('#x').click()")
            for i in range(p.locator('#term [data-src]').count()):
                p.evaluate(f"document.querySelectorAll('#term [data-src]')[{i}].click()")
                len(p.inner_text('#file pre')) > 60 or mess.append(f'{w}, {k}: program {i + 1} does not open')
                p.evaluate("document.querySelector('#x').click()")
        if w == 1440:
            p.goto(CASES + '#the-answer')
            p.wait_for_timeout(500)
            say(p.url.endswith('lift.html#the-answer'), 'an old address of the start page still leads to the story of the lift')
        c.close()
    say(len(ids) == 6 and not mess, f'the six cases: every step in {len(SIZES) + 2} window sizes, {opened} proofs marked in their files, {docs} documents open: {mess[:8]}')
    c = b.new_context(viewport={'width': 1366, 'height': 768})
    p = c.new_page()
    p.goto(CASES + '#offers')
    p.wait_for_selector('#g1')
    p.click('#g1')
    p.wait_for_timeout(15000)
    a = p.locator('#term .st:not([hidden])').count()
    p.click('#play')
    p.wait_for_timeout(9000)
    say(3 <= a <= 6 and p.locator('#term .st:not([hidden])').count() == a, f'a case plays by itself: {a - 1} steps in 15 seconds, and it stops when told')
    shown = "[...document.querySelectorAll('#term [data-i]:not([hidden]) :is(.cm span,[data-l],.op,.no)')].filter(e=>e.offsetParent).map(e=>e.textContent)"
    p.goto(CASES + '#lift')
    p.wait_for_selector('#g2')
    p.wait_for_timeout(300)
    p.click('#g2')
    n = 0
    while p.locator('#nx').is_visible() and n < 60:                              # quick presses must not cut a line or a command
        p.click('#nx')
        p.wait_for_timeout(70)
        n += 1
    p.wait_for_timeout(5000)
    a = p.evaluate(shown)
    p.reload()
    p.wait_for_selector('#g1')
    p.wait_for_timeout(300)
    p.click('#end')
    p.wait_for_timeout(300)
    say(n > 12 and a == p.evaluate(shown), f'step by step with {n} quick presses: every line and every command stands there in full')
    c.close()


def stages(b, say, name, files):
    """stages.html and stages_lift.html: every department, every answer, every report, every mark, in every window size"""
    url, mess, n = PAGE.replace('factory.html', name), [], dict(files=0, answers=0, reports=0, marks=0)
    for w, h in SIZES + [(1024, 600), (320, 640)]:
        c = b.new_context(viewport={'width': w, 'height': h}, color_scheme='dark' if w == 1366 else 'light', reduced_motion='reduce')
        p = c.new_page()
        p.on('pageerror', lambda e: mess.append(f'{w}: {e}'))
        p.goto(url)
        p.wait_for_timeout(300)
        wide = lambda what: mess.append(f'{w}x{h}, {what}: wider than the window') if p.evaluate('document.documentElement.scrollWidth>innerWidth') else None
        wide('page')
        p.evaluate("""()=>{const o=[...document.querySelectorAll('#ch svg')].filter(s=>s.getBoundingClientRect().width>0);if(o.length!==1)return 'there are '+o.length+' charts';const s=o[0],b=s.getBoundingClientRect(),T=[...s.querySelectorAll('text')].map(t=>t.getBoundingClientRect());
            if(T.some(t=>t.left<b.left-1||t.right>b.right+1))return 'a word leaves the chart';for(let i=0;i<T.length;i++)for(let j=0;j<i;j++)if(Math.min(T[i].right,T[j].right)-Math.max(T[i].left,T[j].left)>1&&Math.min(T[i].bottom,T[j].bottom)-Math.max(T[i].top,T[j].top)>3)return 'two words of the chart cover each other';
            return T.some(t=>t.height<13.5)?'the chart is too small to read':''}""") and mess.append(f'{w}x{h}: ' + p.evaluate("document.querySelector('#ch').innerText.slice(0,0)") + 'the chart')
        p.evaluate("[...document.querySelectorAll('#ex a')].map(a=>a.getAttribute('href')+(a.ariaCurrent?'*':'')).join()") in ('stages.html*,stages_lift.html', 'stages.html,stages_lift.html*') or mess.append(f'{w}: the switch between the examples')
        small = p.evaluate("[...document.querySelectorAll('main *')].filter(e=>e.offsetParent&&[...e.childNodes].some(t=>t.nodeType===3&&t.data.trim())&&parseFloat(getComputedStyle(e).fontSize)<12.4).map(e=>e.textContent.slice(0,30))")
        small and mess.append(f'{w}: too small to read: {small[:3]}')
        if p.evaluate("[...document.querySelectorAll('.dep .sq')].reduce((a,e)=>a+e.children.length,0)") != files:
            mess.append(f'{w}: the squares do not count the files')
        went = p.evaluate("[...document.querySelectorAll('#self a.bt')].map(a=>a.href)")
        len(went) == 3 and all(there(u) for u in went) or mess.append(f'{w}: the folders on GitHub {went}')
        mess += [f'{w}: {x}' for x in p.evaluate(FORCED)]
        few = w not in (1440, 390)                        # all of it in two sizes, a part of it in the others
        for sel, key in (('[data-d]', 'files'), ('[data-a]', 'answers'), ('[data-r]', 'reports'), ('[data-x]', 'answers'), ('[data-y]', 'reports'), ('[data-q]', None)):
            for i in range(p.locator(sel).count()):
                if few and i % 5:
                    continue
                p.evaluate(f"document.querySelectorAll('{sel}')[{i}].click()")
                p.wait_for_timeout(60)
                if key == 'reports' and p.locator('#sh .tg').count():
                    p.evaluate("document.querySelectorAll('#sh .tg button')[0].click()")
                    p.wait_for_timeout(150)
                    p.evaluate("()=>{const i=document.querySelector('#sh img');return i.complete&&i.naturalWidth>300}") or mess.append(f'{w}: report {i + 1} has no picture')
                    p.evaluate("document.querySelectorAll('#sh .tg button')[1].click()")
                t = p.inner_text('#sh .bd')
                ok = len(t) > (900 if key in ('answers', 'reports') else 60) and 'undefined' not in t and '/srv/' not in t and '**' not in t
                ok or mess.append(f'{w}: {sel} {i + 1} shows {len(t)} letters {t[:60]!r}')
                q = p.evaluate("()=>{const e=document.querySelector('#sh .bd'),x=[...document.querySelectorAll('#sh img')];return [e.scrollWidth>e.clientWidth+1,x.length?x[0].complete&&x[0].naturalWidth>200:true]}")
                q[0] and mess.append(f'{w}: {sel} {i + 1} is wider than its window')
                q[1] or mess.append(f'{w}: {sel} {i + 1}: a picture is missing')
                if key:
                    n[key] += 1
                p.keyboard.press('Escape')
                p.locator('#sh').is_hidden() or mess.append(f'{w}: {sel} {i + 1} does not close')
        for k in (0, 1):
            p.evaluate(f"document.querySelectorAll('[data-t]')[{k}].click()")
            m = p.locator('[data-p]').count()
            m == 30 or mess.append(f'{w}: {m} marks')
            p.evaluate("document.querySelectorAll('[data-p]').forEach(e=>e.click())")
            n['marks'] += p.evaluate("[...document.querySelectorAll('[data-p] .qs')].filter(q=>!q.hidden&&q.innerText.length>12).length")
            wide(f'marks of question {k + 1}')
        c.close()
    say(not mess, f'{name}: {n} in {len(SIZES) + 2} window sizes: {mess[:8]}')


def together(state):
    v = [x for x in state if x]
    return sum(max(abs(a[0] - q[0]), abs(a[1] - q[1])) < 1.25 for i, a in enumerate(v) for q in v[i + 1:])


with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--no-sandbox'])
    bad = 0

    def say(ok, text):
        global bad
        bad += not ok
        print('ok  ' if ok else 'BAD ', text)

    if os.environ.get('ONLY') in (None, 'tests'):
        tests(b, say)
    if os.environ.get('ONLY') == 'tests':
        sys.exit(bad)
    if os.environ.get('ONLY') != 'cases':
        stages(b, say, 'stages.html', 23 + 31 + 194)
        stages(b, say, 'stages_lift.html', 2 + 13 + 21)
    if os.environ.get('ONLY') == 'stages':
        sys.exit(bad)
    cases(b, say)
    if os.environ.get('ONLY') == 'cases':
        sys.exit(bad)
    lift(b, say)
    p = page(b, clock=True)                                                       # traffic
    hits = longest = 0
    wait, last = {}, None
    for _ in range(2400):
        p.evaluate('__run(.5)')
        st = p.evaluate(LOADS)
        hits += together(st)
        for i, (a, q) in enumerate(zip(last or st, st)):
            wait[i] = wait.get(i, 0) + .5 if last and a and a == q else 0
        longest, last = max(longest, *wait.values()), st
    say(not hits, f'20 minutes of traffic: {hits} times two loads in one place')
    say(longest < 30, f'longest wait of a load: {longest:.1f} s')
    for f in range(5):                                                            # loads queue up behind a fault, but never in one another
        p.evaluate(f'__go(1,{f})')
        n = 0
        for _ in range(240):
            p.evaluate('__run(.5)')
            n += together(p.evaluate(LOADS))
        say(not n, f'fault {f + 1}, two minutes: {n} times two loads in one place')
    p.evaluate('__go(0,-1)')
    p.evaluate('__run(60)')
    a = p.evaluate(LOADS)
    p.evaluate('__run(40)')
    stuck = sum(1 for x, y in zip(a, p.evaluate(LOADS)) if x and x == y)
    say(not stuck, f'loads still standing after the faults: {stuck}')
    say(not p.errs, f'script errors: {p.errs}')

    p = page(b)                                                                   # clicks and keys
    title = lambda: p.inner_text('#pan h2').replace('\n', ' ')
    locks = lambda: p.locator('.lab.k:visible').count()
    paths = lambda: p.locator('#way .sel .w').count()
    p.click('button[data-m="0"]')
    say(p.locator('.lab:visible').count() >= 18, 'the factory shows its 18 stations')
    p.click('#next')
    n = 1
    while p.inner_text('#next') == 'Next':
        p.click('#next')
        n += 1
    say(n == 18, f'the tour has {n} stations')
    p.click('#next')
    say(title().startswith('Five things'), 'the last station leads on to the faults')
    p.keyboard.press('ArrowRight')
    say(p.locator('.fs [aria-pressed=true]').count() == 1, 'arrow key opens a fault')
    p.keyboard.press('Escape')
    p.click('button[data-m="0"]')
    p.click('button.lab:has-text("Bore")')
    p.click('#pan summary')
    say(p.locator('#pan pre span').count() > 0, 'the lines in the file open at Bore')
    p.click('#pan .go')
    say('Part' in p.inner_text('.fs [aria-pressed=true]'), 'the link at Bore opens its fault')
    p.evaluate('__go(1,4)')
    say(p.inner_text('#next') == 'To the lift' and p.locator('#pan a.go[href="lift.html"]').count() == 1, 'the last fault is the lift, and it leads to its story')
    p.click('button[data-m="2"]')                                                 # who knows what
    settle(p)                                                                     # names outside the picture stay hidden while it moves
    lines = lambda: p.locator('#way .all .w').count()
    say(lines() == 6 and p.locator('.lab.d:visible').count() == 15, 'the files lie in 15 departments, the order sheet goes to 6 of them')
    legend = {b.get_attribute('data-h'): int(b.inner_text().split()[-1]) for b in p.locator('#how button').all()}
    drawn = {}
    for k in legend:
        p.click(f'#how [data-h={k}]')
        drawn[k] = lines()
    say(drawn == legend, f'every kind of file way draws as many lines as it counts: {drawn}')
    p.click('#next')
    say(p.inner_text('.sheet:visible h2').startswith('Order sheet') and p.locator('.sheet:visible tr').count() == 31, 'the order sheet opens with 31 fields')
    p.click('#next')
    p.wait_for_selector('.sheet .sites')
    say(p.locator('.sheet:visible .sites').first.locator('button').count() == 19, 'then 19 SharePoint sites')
    seen = []
    while len(seen) < 15:
        p.click('#next')
        seen.append(title())
        if p.locator('.lab.d.on').count() != 1 or p.locator('.hit').count() < 1:
            seen.append('no area')
    say(len(seen) == 15 and seen[0].startswith('1Sales') and seen[-1].startswith('15Management'), f'then {len(seen)} departments, each with its area')
    names = []
    p.click('button[data-m="2"]')
    settle(p)
    for k, (x, y) in p.evaluate("""()=>{const o={},m=document.querySelector('#svg').getScreenCTM();
        document.querySelectorAll('.zn,.rm').forEach(e=>{const b=(e.querySelector('.fl')||e).getBBox();o[e.dataset.k]??=[m.a*(b.x+b.width/2)+m.e,m.d*(b.y+b.height/2)+m.f]});return Object.entries(o)}"""):
        p.click('button[data-m="2"]')
        settle(p)
        p.mouse.click(x, y)
        hit = p.evaluate("document.querySelector('.zn.hit,.rm.hit')?.dataset.k")
        names.append(hit == k or print(f'     {k}: a click in its middle opens {hit}'))
    say(len(names) == 15 and all(names), f'a click on an area opens its department: {sum(names)} of {len(names)}')
    p.click('button[data-m="2"]')
    p.click('.lab.d:has-text("Purchasing")')
    p.click('#pan [data-o]')
    say(p.locator('#paper').is_visible(), 'the link at Purchasing opens the order sheet')
    p.evaluate('__go(4,-1)')                                                      # five more questions
    p.click('#q5')
    settle(p)
    say(title().startswith('Five more questions') and (locks(), paths(), p.locator('.q4 button').count()) == (6, 7, 5), 'the recorded run leads on to five more questions, with seven missing files in six departments')
    MARK = "document.querySelectorAll('#ex mark,#ex .kl,#ex .pg rect[fill-opacity]').length"
    opened = 0
    for q in range(5):
        p.click('#next')
        settle(p)
        for free in (0, 1) if 0 < q < 4 else (0,):
            if free:
                p.click('#next')
                settle(p)
            n = p.locator('[data-d_]').count() if q < 4 else 4                     # the last question has no doors, but four departments that were asked
            if (locks(), paths()) != (n, n - (free and q == 3)):      # one door of the fourth question stays closed, nobody needed it
                print(f'     question {q + 1}: {n} doors in the text, {locks()} locks, {paths()} lines')
                bad += 1
            for i in range(p.locator('.drs button').count()):
                p.locator('.drs button').nth(i).click()
                p.wait_for_function("!document.querySelector('#ex').innerText.startsWith('Loading')")
                hit = p.evaluate(MARK)
                opened += 1
                if not hit or not p.locator('.en').count():
                    print(f'     question {q + 1}, line {i + 1}: {hit} marked places in {p.inner_text("#ex h2")}')
                    bad += 1
                p.click('#back')
    say(opened == 26, f'{opened} files behind the questions open, each with its line marked and in English')
    say(p.inner_text('#next') == 'Next view', 'after the last question the next view')
    replay(p, say, settle, title)
    p.evaluate("__go(2,16)")                                                      # every file of the company
    p.wait_for_function('__names().length>0')
    names = p.evaluate('__names()')
    empty = p.evaluate("""async L=>{const bad=[],E=document.querySelector('#ex');for(const f of L){__at(f);for(let i=0;i<400&&E.innerText.startsWith('Loading');i++)await new Promise(r=>setTimeout(r,5));if(!E.querySelector('.dc')||E.querySelector('.dc').textContent.trim().length<8&&!E.querySelector('img'))bad.push(f)}return bad}""", names)
    say(not empty and not p.errs, f'{len(names) - len(empty)} of {len(names)} files open, empty: {empty[:3]}')
    p.goto(PAGE + '#files')
    p.reload()
    p.wait_for_selector('.sheet .sites')
    say(p.locator('#ex .no').count() == 17, 'the files open as Purchasing sees them: 17 of 19 sites are closed')
    p.fill('#find', '26-111')
    few = int(p.inner_text('#ex h2').split()[0])
    p.select_option('#who', '')
    p.fill('#find', '26-111')
    many = int(p.inner_text('#ex h2').split()[0])
    say(0 < few < many and 'more belong' in p.inner_text('#ex p'), f"search for 26-111: {many} files, Purchasing sees {few} of them. {p.inner_text('#ex p b')}")
    p.goto(PAGE + '#holes')
    p.reload()
    p.wait_for_timeout(300)
    say(title().startswith('4Why are the holes'), 'an address with #holes opens the fourth question')
    say(not p.errs, f'script errors: {p.errs}')

    for w, h in SIZES:                                                            # window sizes
        for dark in (False, True) if (w, h) in ((1440, 900), (390, 844)) else (False,):
            p = page(b, w, h, dark=dark)
            wide, spots = 0, set()
            for m, k in [(0, -1)] + [(0, i) for i in range(18)] + [(1, -1)] + [(1, i) for i in range(5)] + [(2, i) for i in range(-1, 17)] + [(3, i) for i in range(-1, 5)] + [(4, i) for i in range(-1, p.evaluate('__steps') + 2)]:
                p.evaluate(f'__go({m},{k})')
                p.wait_for_timeout(60)
                wide = max(wide, p.evaluate('document.documentElement.scrollWidth-innerWidth'))
                spots.add(p.evaluate("(()=>{const r=document.querySelector('#next').getBoundingClientRect();return r.width?Math.round(r.right)+','+Math.round(r.top):''})()"))
                if (m, k) == (2, -1):
                    settle(p)
                    over = p.evaluate(CLASH)
                if OUT and (w, h) in ((1440, 900), (390, 844)):
                    OUT.mkdir(parents=True, exist_ok=True)
                    p.screenshot(path=str(OUT / f"{w}{'_dark' if dark else ''}_{VIEW[m]}_{k + 1:02d}.png"), full_page=w < 1000)
            spots.discard('')
            say(wide <= 0 and not p.errs and not over and len(spots) == 1, f"{w} x {h}{' dark' if dark else ''}: sideways scroll {max(wide, 0)} px, errors {len(p.errs)}, department names on top of each other {over or 0}, places of the main button {len(spots)}")
    ways(b, say)
    b.close()
    sys.exit(1 if bad else 0)
