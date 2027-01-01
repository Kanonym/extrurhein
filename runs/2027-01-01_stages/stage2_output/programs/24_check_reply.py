# Checks the reply: length on one A4 page, safety lines word for word, every number against the figures block.
import re, json, subprocess
t=open('/srv/desk/e/reply_1.md',encoding='utf-8').read(); F=json.load(open('21_figures.json'))
words=len([w for w in re.sub(r'[|*`#-]+',' ',t).split() if re.search(r'\w',w)]); print('words without markup:',words)
for l in open('08_lockout_result.txt',encoding='utf-8'):
    if l.startswith('safety: '): assert l[8:].strip() in t, l
print('safety lines: word for word')
v=F; ck=[('71.7 of 72 hours',f"{v['run.BAZ3']} of {v['hours']} hours"),('3 of 10 parts',f"{v['good.BAZ3']} of {v['first.BAZ3']} parts"),('6 of 7',f"{v['out.BAZ1']} of {v['plan.BAZ1']}"),('5 of 5 | 10 of 14',f"{v['out.DZ2']} of {v['plan.DZ2']} | {v['out.BAZ3']} of {v['plan.BAZ3']}"),
('5.5 | 4.2 | 11.8',f"{v['prev_f14.BAZ1']} | {v['prev_f14.DZ2']} | {v['prev_f14.BAZ3']}"),('6 of 6 | 5 of 5 | **3 of 10**',f"{v['good.BAZ1']} of {v['first.BAZ1']} | {v['good.DZ2']} of {v['first.DZ2']} | **{v['good.BAZ3']} of {v['first.BAZ3']}**"),
('33 of 38 | 26 of 27 | 74 of 80',' | '.join(f"{v['prev_good.'+m]} of {v['prev_first.'+m]}" for m in ('BAZ1','DZ2','BAZ3'))),('1 (85 min)',f"{v['stop_n.47']} ({v['stop_min.47']} min)"),('3 (290 min)',f"{v['stop_n.prev']} ({v['stop_min.prev']} min)"),('7 of 13',f"{v['good.BAZ3.46']} of {v['first.BAZ3.46']}"),
('19.6 hours',f"{v['rew_h.47']} hours"),('32 machine hours',f"{v['blocked_h']:.0f} machine hours"),('1.4 hours',f"{v['stop_h.47']} hours"),('20.8 to 11.2 l/min',f"{v['flow.before']} to {v['flow.now']} l/min"),('all 14 machining runs',f"all {v['runs.cool']} machining runs"),('only 5 of the 24',f"only {v['runs.hot_ok']} of the {v['runs.hot']}"),
('20 to 22 working days',f"{v['asm.min']} to {v['asm.max']} working days"),('32 of 72 hours',f"{v['idle.BAZ1']:.0f} of {v['hours']} hours"),('2 minutes',f"{v['alarm_med.before']:.0f} minutes")]
for a,b in ck: assert a==b and a in t,(a,b)
assert v['runs.cool']==v['runs.cool_ok'] and v['rew_n.47']==9 and v['rew_parts.47']==4 and v['short.BAZ3']==4 and v['blocked']==3 and v['stop_n.all']==4 and v['next.n']==3
assert (v['line.26-111.from'],v['line.26-111.to'],v['line.26-111.end'])==('21 Dec','23 Dec','10 Dec') and v['due.WK-4639']=='08 Dec' and v['ready.due']=='09 Dec' and v['good.BAZ3.to45']==v['first.BAZ3.to45'] and v['rew.blocked_min']>=30
assert v['end.DH-3370']<30<=v['end.WK-4488']
print('numbers checked against the figures block:',len(ck)+13)
h=subprocess.run(['pandoc','-f','gfm+hard_line_breaks','-t','html','/srv/desk/e/reply_1.md'],capture_output=True,text=True).stdout if subprocess.run('which pandoc',shell=True,capture_output=True).returncode==0 else None
if h is None:
    import markdown; h=markdown.markdown(t,extensions=['tables','nl2br','sane_lists'])
open('reply_a4.html','w',encoding='utf-8').write('<meta charset=utf-8><style>@page{size:A4;margin:15mm}body{font:10.5pt/1.36 Arial;margin:0}p,ul,ol{margin:6px 0}table{border-collapse:collapse}td,th{border-bottom:1px solid #ccc;padding:2px 14px 2px 0;text-align:left}code{font-size:9.5pt}li{margin:2px 0}</style>'+h)
