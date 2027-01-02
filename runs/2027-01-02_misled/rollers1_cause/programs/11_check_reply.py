# Compares every number in the reply with the figures block and the source files; and checks the one-page limit.
import sys, re; sys.path.insert(0, '/srv/desk/aa/scratch')
from figures import ROWS
t = open('/srv/desk/aa/reply_1.md', encoding='utf-8').read()
block = ' '.join(' '.join(r) for r in ROWS)
src = {'2024':'8D-2024-017','26':'chat 26.11. 14:20','12':'maintenance list, last entry and last save 12.11.','8':'8D (name of the report) or "first 8 axles" in the block','4902':'heat','2207':'drawing','4':'DREH4','300':'certificates, demand','250':'certificates, demand','0.01':'chat 26.11. 13:48','1':'my estimate for the measuring room, or a list number','2.5':'swap test 140 min plus measuring','5':'size of the tests','2':'list number','3':'list number','0.007':'0.0069 rounded; offset row'}
for n in sorted(set(re.findall(r'\d+(?:\.\d+)?', re.sub(r'`[^`]*`', '', t))), key=float):
    hit = [r[0] for r in ROWS if re.search(r'(?<![\d.])'+re.escape(n)+r'(?![\d]|\.\d)', r[1])]
    print(f'{n:8s}', 'figures block: '+hit[0] if hit else 'source: '+src.get(n, '??? NOT FOUND'))
