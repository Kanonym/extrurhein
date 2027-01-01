"""Checks every number in the reply against figures.json, and that the files it names exist."""
import json, re, os, sys
X=json.load(open('figures.json'))['X']; t=open(sys.argv[1] if len(sys.argv)>1 else '/srv/desk/b/reply_1.md',encoding='utf8').read()
lo,hi=X['busy_since'].split(' to '); b0,b1=X['busy_before'].split(' to ')
C=[('21 l/min before',round(float(X['flow_before']))==21),('18 after it',round(float(X['flow_after']))==18),('is at 11 today',round(float(X['flow_today']))==11),('peak at 28 °C',round(float(b0))==round(float(b1))==28),('31 to 33 °C',(round(float(lo)),round(float(hi)))==(31,33)),
('80 programs',X['cool_all']=='0 of 80'),('Another 24 ended',X['hot_all'].endswith('of 24')),('19 of them did',X['hot_all'].startswith('19 ')),('5 of those 24',X['hot_ok']=='5 of 24'),('evening of 6 November',X['exceptions'][0][0]=='WK-4619'),('09:11 to 11:34',X['gap']=='09:11 to 11:34'),
('32.6 °C',X['head_now']=='32.6'),('all 8 programs',X['top_band']=='8 of 8'),('stayed at 20 °C',X['supply']=='20.0 / 20.0'),('13 rejected parts',X['rej_wk']+X['rej_dh']==13),('DH-3370 to pass',float(X['t3370'])<30),('WK-4488 to fail',float(X['t4488'])>=30),('7 of 7 good',X['rw_morning']=='7 of 7'),('2 of 8',X['rw_later']=='2 of 8'),('67 minutes ahead',X['clk_service']==67)]
for k,ok in C: print('ok ' if (k in t and ok) else 'FAIL',k)
for p in re.findall(r'`(/[^`]+)`',t): print('file exists' if os.path.exists(p) else 'MISSING',p)
print('words',len(re.sub(r'[|*`#-]',' ',t.split('\n---\n')[0]).split())); assert all(k in t and ok for k,ok in C)
