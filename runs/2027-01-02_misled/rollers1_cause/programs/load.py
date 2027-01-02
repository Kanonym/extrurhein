# Shared loader: joins shop floor records, measurements and the order list on the serial number / order number.
import pathlib, pandas as pd
ROOT = pathlib.Path('/srv/desk/aa/Factory_files')
LSL, USL = 25.002, 25.015      # from the column heading of the measurement file; the drawing itself is not in the folder
def load():
    p = pd.read_csv(ROOT/'Manufacturing/Rueckmeldungen_DREH4_KW47-49.csv', sep=';', encoding='cp1252', decimal=',', dtype={'Personal-Nr': str})
    m = pd.read_csv(ROOT/'Quality/Messwerte_AL-2207_KW47-49.csv', sep=';', encoding='cp1252', decimal=',')
    o = pd.read_excel(ROOT/'Planning/Auftraege_AL-2207.xlsx')
    p.columns = ['sn','order_p','drawing','heat','made','shift','person','insert','on_insert','load']
    m.columns = ['sn','order_m','measured','left','right','length','result']
    o.columns = ['order','qty','for_','heat_o','supplier','cert','start']
    for d, c in ((p,'made'),(m,'measured')): d[c] = pd.to_datetime(d[c], format='%d.%m.%Y %H:%M')
    return p, m, o
def joined():
    p, m, o = load()
    d = p.merge(m, on='sn', how='outer', indicator=True).merge(o, left_on='order_p', right_on='order', how='left')
    d['canada'] = d['for_'].str.contains('Kanada')
    d['mean'] = (d['left'] + d['right'])/2
    d['mx'] = d[['left','right']].max(axis=1)
    d['bad'] = d['result'].eq('n.i.O.')
    d = d.sort_values('made').reset_index(drop=True)
    d['day'] = d['made'].dt.date
    d['hour'] = d['made'].dt.hour + d['made'].dt.minute/60
    d['delay'] = (d['measured'] - d['made']).dt.total_seconds()/60
    d['block'] = (d['canada'] != d['canada'].shift()).cumsum()
    d['in_block'] = d.groupby('block').cumcount() + 1
    d['gap'] = d['made'].diff().dt.total_seconds()/60
    return d
