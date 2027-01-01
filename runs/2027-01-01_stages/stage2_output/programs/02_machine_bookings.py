# Lists every FLS booking on the three machines and the measuring room, in order.
import pandas as pd
f='/srv/desk/e/Factory_files/IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv'
d=pd.read_csv(f,sep=';',dtype=str,encoding='latin1'); d['t']=pd.to_datetime(d['Buchung'],format='%d.%m.%Y %H:%M')
d['line']=d.index+2
print('first/last booking', d.t.min(), d.t.max()); print('file order sorted by time?', d.t.is_monotonic_increasing)
for m in ['BAZ1','DZ2','BAZ3']:
    x=d[d.Platz==m].sort_values(['t','line'])
    print('='*80); print(m,len(x), x.Art.value_counts().to_dict(), x.Terminal.value_counts().to_dict(), x.Bezeichnung.value_counts().to_dict())
    print(x[['line','Buchung','FA-Nr','Bezeichnung','Art','Terminal']].to_string(index=False))
