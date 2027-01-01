# CNC 1: were the parts that were on the machine during the four clamping stops still finished by their SAP due date?
import csv, datetime as dt
B='/srv/desk/f/Factory_files/Factory management/SAP/'; D=lambda s:dt.datetime.strptime(s,'%d.%m.%Y')
o={r['Auftrag'].lstrip('0'):r for r in csv.DictReader(open(B+'COOIS_FAUF_EXPORT.csv',encoding='latin1'),delimiter=';')}
c=list(csv.DictReader(open(B+'CO_Rueckmeldungen.csv',encoding='latin1'),delimiter=';'))
for stop,fa in (('05.11.','204779'),('10.11.','204823'),('13.11.','205467'),('19.11.','204882')):
    last=max(D(r['Buchungsdatum']) for r in c if r['Auftrag'].lstrip('0')==fa)
    print('stop',stop,o[fa]['Zeichnung'],o[fa]['Kundenauftrag'],'due',o[fa]['Eckendtermin'],'last confirmation',last.strftime('%d.%m.%Y'),'status',o[fa]['Systemstatus'],'on time' if last<=D(o[fa]['Eckendtermin']) else 'LATE')
