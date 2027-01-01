"""FLS bookings of the 13 listed orders and of every order on BAZ3 from 29 Oct, in time order."""
from common import *
pd.set_option('display.width',220); pd.set_option('display.max_rows',500)
F=load_fls(); W=rework()
for fa in W['FA-Nr']:
    g=F[F['FA-Nr']==fa].sort_values('t')
    print(fa,W[W['FA-Nr']==fa].Zeichnung.iloc[0]); print('   '+'  |  '.join(f"{r.Buchung} {r.Platz} {r.Art}" for r in g.itertuples()))
print(F.Platz.value_counts()); print(F.groupby(['Platz','Terminal']).size()); print(F.Art.value_counts())
