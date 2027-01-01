# What is in the log files: rows, windows, gaps, duplicates, odd values, everything in the "Meldung" columns.
from common import *
d = load_fls(); s = load_st()
print("FLS rows per file:\n", d.groupby("file").size())
for f, g in d.groupby("file"):
    print(f, "sent", g.sent.min(), "->", g.sent.max(), "| done", g.done.min(), "->", g.done.max())
print("duplicate order numbers:", d.Auftrag.duplicated().sum())
print("order number sorted:", d.Auftrag.str[3:].astype(int).is_monotonic_increasing)
print("empty fields:", {c: int((d[c+'_raw']=="").sum()) for c in ["Start ab","Gesendet","Angenommen","Fertig gemeldet"] if c+'_raw' in d})
print("\nMeldung values:\n", d.Meldung.value_counts())
print("\nrows with a Meldung:\n", d[d.Meldung != ""][["file","line","Auftrag","Kassette","Von","Nach","start_ab","sent","acc","done","Meldung"]].to_string())
print("\nVon/Nach pairs:\n", d.groupby(["Von","Nach"]).size())
print("\nKassette format lengths:", d.Kassette.str.len().value_counts().to_dict(), "n cassettes", d.Kassette.nunique(), sorted(d.Kassette.unique()))
print("\nrows without 'Fertig gemeldet':\n", d[d.done.isna()][["file","line","Auftrag","Kassette","Von","Nach","start_ab","sent","acc"]].to_string())
print("\nstation rows per file:\n", s.groupby(["station","file"]).size())
for (k, f), g in s.groupby(["station","file"]):
    print(k, f, g.t.min(), "->", g.t.max(), "sorted:", g.t.is_monotonic_increasing)
s["kind"] = s.Meldung.str.replace(r"FA-\d+", "FA-*", regex=True)
print("\nstation messages:\n", s.groupby(["station","kind"]).size().unstack(0))
print("\nodd station rows:\n", s[~s.kind.isin(["Kassette eingezogen","Start FA-*","Fertig FA-*","Kassette ausgeschoben","Platz frei"])].to_string())
print("\nPlatz column vs file:", (s.Platz == s.station).all())
print("\norders per day and hour (sent):")
print(d.groupby([d.sent.dt.date, d.sent.dt.hour]).size().unstack(1).fillna(0).astype(int).to_string())
