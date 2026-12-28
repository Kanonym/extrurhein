"""Checks the factory page in a real browser: 20 minutes of traffic, the guided start, every click, every department, every question, every file, every window size.

    pip install playwright && playwright install chromium     (or set CHROME=/path/to/chrome)
    python3 viewer/factory/check.py [folder for pictures]

Prints one line per check. Pictures of all stations and faults are only written when a folder is given.
"""
import os, pathlib, sys
from playwright.sync_api import sync_playwright

PAGE = pathlib.Path(__file__).with_name('index.html').resolve().as_uri()
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
VIEW = {0: 'station', 1: 'fault', 2: 'who', 3: 'yes', 4: 'run', 9: 'start'}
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
    p.click('#next')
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
    say(title().startswith('A real run') and first == 0 < half < full and ran != '0:00', f'the recorded run plays: {ran} on the clock after seven seconds, {half} files opened, {full} at the end')
    pages = papers = 0
    while p.inner_text('#next') != 'Start again':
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
    url = PAGE.replace('index.html', 'two_ways.html')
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
            say(q == p.locator('#do blockquote button').count() == 3 and p.locator('.dl a[download]').count() == 2, f'its guide has {q} messages to copy and 2 folders to download')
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
    story = [title()]
    while p.inner_text('#next') != 'More questions':
        p.click('#next')
        settle(p)
        story.append(title())
        if len(story) in (4, 5, 6):                                               # five closed doors, the three the AI asks for, five open ones
            n = 3 if len(story) == 5 else 5
            if (locks(), paths(), p.locator('#pan .pl li, #pan [data-d_]').count()) != (n, n, n):
                story.append('doors missing')
            if n == 5:
                p.locator('#pan [data-d_]').nth(2).click()
                p.wait_for_selector('#ex .en')
                p.click('#back')
    say(len(story) == 9 and not any('{' in x for x in story), f'the guided start has {len(story)} screens: {" / ".join(story)}')
    p.click('#next')
    say(title().startswith('An AI sees'), 'and leads on to more questions')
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
    p.click('.go')
    say('Part' in p.inner_text('.fs [aria-pressed=true]'), 'the link at Bore opens its fault')
    p.evaluate('__go(1,4)')                                                       # who knows what
    p.click('#next')
    settle(p)                                                                     # names outside the picture stay hidden while it moves
    lines = lambda: p.locator('#way .all .w').count()
    say(lines() == 6 and p.locator('.lab.d:visible').count() == 15, 'the last fault leads on to 15 departments, the order sheet goes to 6 of them')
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
    p.evaluate('__go(2,15)')                                                      # who must say yes
    p.click('#next')
    settle(p)
    say(title().startswith('An AI sees') and (locks(), paths(), p.locator('.q4 button').count()) == (6, 7, 5), 'the last department leads on to five questions and seven closed doors in six departments')
    kinds = {}
    for b_ in range(4):
        p.locator('.kin button').nth(b_).click()
        kinds[p.locator('.kin button').nth(b_).inner_text().replace('\n', '')] = paths()
    say(all(int(k[-1]) == v for k, v in kinds.items()), f'every kind of door draws as many lines as it counts: {kinds}')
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
            if (locks(), paths()) != (n, n):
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
    p.click('#next')
    first = title()
    p.click('#next')
    say(first.startswith('Day by day') and title().startswith('What you can do') and p.inner_text('#next') == 'See a real run', 'then the case day by day, and what to do on Monday')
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
            for m, k in [(9, i - 1) for i in range(9)] + [(0, -1)] + [(0, i) for i in range(18)] + [(1, -1)] + [(1, i) for i in range(5)] + [(2, i) for i in range(-1, 17)] + [(3, i) for i in range(-1, 7)] + [(4, i) for i in range(-1, p.evaluate('__steps') + 2)]:
                p.evaluate(f'__tell({k + 1})' if m == 9 else f'__go({m},{k})')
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
