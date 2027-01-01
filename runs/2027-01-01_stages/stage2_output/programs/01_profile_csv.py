# Profiles the four CSV exports: columns, distinct values, date range, duplicates.
import pandas as pd
B='/srv/desk/e/Factory_files/'
files={
 'COOIS':(B+'Factory management/SAP/COOIS_FAUF_EXPORT.csv','latin1'),
 'CO':(B+'Factory management/SAP/CO_Rueckmeldungen.csv','latin1'),
 'AP':(B+'IT/MES (FLS)/FLS_Arbeitspakete.csv','latin1'),
 'BU':(B+'IT/MES (FLS)/FLS_Buchungen_20261005_20261120_ohne_Personal.csv','latin1'),
}
for k,(f,e) in files.items():
    d=pd.read_csv(f,sep=';',dtype=str,encoding=e)
    print('='*100); print(k,d.shape); print('null per column:',d.isna().sum().to_dict()); print('full duplicates:',d.duplicated().sum())
    for c in d.columns:
        n=d[c].nunique()
        print(f'  {c}: {n} distinct;', d[c].value_counts().head(40).to_dict() if n<=60 else list(d[c].head(3)))
