"""Loads every source once, in one place. Read only. Used by all other programs in this folder."""
import pandas as pd, numpy as np, glob, os, openpyxl, re
B='/srv/desk/b/Factory_files/'
NOW=pd.Timestamp('2026-11-20 14:00')

def load_log():
    out=[]
    for f in sorted(glob.glob(B+'IT/Machine data/BAZ3_LOG_*.csv')):
        d=pd.read_csv(f,sep=';',decimal=',',encoding='latin1',dtype={'PRG':str},keep_default_na=False)
        d['file']=os.path.basename(f); out.append(d)
    L=pd.concat(out,ignore_index=True)
    L['t_raw']=pd.to_datetime(L.ZEIT,format='%d.%m.%Y %H:%M:%S')
    L=L.rename(columns={'AI_016':'rpm','AI_017':'load','AI_018':'head','AI_021':'supply','AI_022':'flow'})
    for c in ['rpm','load','head','supply','flow']: L[c]=pd.to_numeric(L[c])
    return L[['t_raw','PRG','ST','rpm','load','head','supply','flow','file']]

def load_msgs(name):
    rows=[]
    for line in open(B+f'IT/Machine data/MELDUNGEN_{name}_EXPORT.txt',encoding='latin1'):
        m=re.match(r'(\d{8}) (\d{6})\s+(\d{4})\s+(HINWEIS|WARNUNG|INFO|STOERUNG KOMMT|STOERUNG GEHT)\s*(.*)$',line.rstrip())
        if m: rows.append((pd.to_datetime(m[1]+m[2],format='%Y%m%d%H%M%S'),int(m[3]),m[4],m[5].strip()))
    return pd.DataFrame(rows,columns=['t_raw','code','cls','text'])

def load_fls():
    d=pd.read_csv(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv',sep=';',encoding='latin1',dtype=str)
    d['t']=pd.to_datetime(d.Buchung,format='%d.%m.%Y %H:%M')
    return d

def load_ap():
    return pd.read_csv(B+'IT/MES (FLS)/FLS_Arbeitspakete.csv',sep=';',encoding='latin1',dtype=str)

def load_coois():
    d=pd.read_csv(B+'Factory management/SAP/COOIS_FAUF_EXPORT.csv',sep=';',encoding='latin1',dtype=str)
    d['FA']='FA-'+d.Auftrag.str[-6:]
    return d

def load_co():
    d=pd.read_csv(B+'Factory management/SAP/CO_Rueckmeldungen.csv',sep=';',encoding='latin1',dtype=str)
    d['FA']='FA-'+d.Auftrag.str[-6:]
    d['gut']=d.Gutmenge.str.replace(',','.').astype(float); d['na']=d.Nacharbeit.str.replace(',','.').astype(float)
    d['tag']=pd.to_datetime(d.Buchungsdatum,format='%d.%m.%Y')
    return d

def sheet(path,name):
    ws=openpyxl.load_workbook(B+path,data_only=True)[name]
    rows=[[c.value for c in r] for r in ws.iter_rows()]
    return pd.DataFrame(rows[1:],columns=rows[0])

def rework():
    d=sheet('Factory management/Ausbeute_Mechanik_2026.xlsx','Nacharbeit und Sperre BAZ3')
    d['tag']=pd.to_datetime(d['Nicht gut am'],format='%d.%m.%Y'); return d

def key(z): return z.replace('-','')   # WK-4486 -> WK4486, how the log writes the drawing
