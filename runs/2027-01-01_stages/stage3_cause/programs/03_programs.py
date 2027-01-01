# Lists every program in the log with its blocks of constant spindle speed.
from common import *
pd.set_option("display.width", 240); pd.set_option("display.max_rows", 2000)
d = load_log()
print("distinct programs:", d.PRG.nunique())
d["blk"] = (d.PRG != d.PRG.shift()).cumsum()
b = d[d.PRG != ""].groupby(["blk", "PRG"]).agg(start=("tm", "min"), end=("tm", "max"), n=("tm", "size"), rpm_med=("rpm", "median"), rpm_max=("rpm", "max")).reset_index()
print(b.drop(columns="blk").to_string(index=False))
