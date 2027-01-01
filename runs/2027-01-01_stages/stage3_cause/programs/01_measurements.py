# Parses all measuring reports and checks that nothing was lost in reading them.
from common import *
pd.set_option("display.width", 220); pd.set_option("display.max_rows", 400); pd.set_option("display.max_columns", 40)
c = load_cmm()
print("PDF files:", len(c), " unreadable fields per column:")
print(c.isna().sum().to_string())
print("\nby kind and suffix"); print(c.groupby(["kind", "suffix"]).size().unstack(fill_value=0))
print("\nfile name date = report date:", (c.pdf.str[:8] == c.tmeas.dt.strftime("%Y%m%d")).all())
print("file name part = report part:", (c.pdf.str.split("_").str[1] == c.part).all())
print("rating consistent with +-0.025 in Y:", ((c.y.abs() > 0.025) == (c.y_rating == "n.i.O.")).all(), " X:", ((c.x.abs() > 0.025) == (c.x_rating == "n.i.O.")).all())
c = c.sort_values("tmeas")
print(c[["pdf", "fa", "kind", "tmeas", "room", "insp", "x", "y", "d", "total"]].to_string(index=False))
