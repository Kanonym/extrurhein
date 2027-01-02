"""Step 1: load every file, check the data itself before drawing anything from it.

Run:  python3 01_load_and_check.py | tee 01_load_and_check.txt
"""
import pandas as pd
import openpyxl

BASE = "/srv/desk/ai/Factory_files/"
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)
pd.set_option("display.max_rows", 400)


def read(path):
    return pd.read_csv(BASE + path, sep=";", decimal=",", encoding="cp1252", dtype=None)


prod = read("Manufacturing/Rueckmeldungen_DREH4_KW47-49.csv")
meas = read("Quality/Messwerte_AL-2207_KW47-49.csv")
print("production columns :", list(prod.columns))
print("measuring columns  :", list(meas.columns))
print("rows production / measuring:", len(prod), len(meas))
print(prod.dtypes, "\n", meas.dtypes)

prod.columns = ["sn", "order", "drawing", "heat", "made", "shift", "person", "insert", "n_insert", "load"]
meas.columns = ["sn", "order_m", "measured", "left", "right", "length", "result"]
prod["made"] = pd.to_datetime(prod["made"], format="%d.%m.%Y %H:%M")
meas["measured"] = pd.to_datetime(meas["measured"], format="%d.%m.%Y %H:%M")

print("\n--- empty cells")
print(prod.isna().sum().to_dict(), meas.isna().sum().to_dict())
print("--- duplicate serial numbers:", prod.sn.duplicated().sum(), meas.sn.duplicated().sum())
only_p = sorted(set(prod.sn) - set(meas.sn))
only_m = sorted(set(meas.sn) - set(prod.sn))
print("--- made but not measured:", only_p)
print("--- measured but not made:", only_m)

df = prod.merge(meas, on="sn", how="outer", indicator=True)
print("--- join:", df._merge.value_counts().to_dict())
print("--- order differs between the two files:", (df.order != df.order_m).sum())
print("--- drawings:", df.drawing.unique(), " heats:", df.heat.unique(), " shifts:", df["shift"].unique(),
      " persons:", sorted(df.person.unique()), " inserts:", df["insert"].unique())
print("--- results used:", df.result.value_counts().to_dict())

# planning
wb = openpyxl.load_workbook(BASE + "Planning/Auftraege_AL-2207.xlsx")
rows = list(wb.active.iter_rows(values_only=True))
plan = pd.DataFrame(rows[1:], columns=["order", "qty", "for_", "heat_plan", "steel_from", "cert", "start"])
plan["start"] = pd.to_datetime(plan["start"], format="%d.%m.%Y")
agg = df.groupby("order").agg(n=("sn", "size"), heat=("heat", lambda s: "/".join(sorted(set(s)))),
                              first=("made", "min"), last=("made", "max"),
                              first_m=("measured", "min"), last_m=("measured", "max"),
                              sn_first=("sn", "min"), sn_last=("sn", "max"),
                              nok=("result", lambda s: (s != "i.O.").sum())).reset_index()
p = plan.merge(agg, on="order", how="outer")
p["open"] = p.qty - p.n
p["heat_ok"] = p.heat == p.heat_plan
p["start_ok"] = p["first"].dt.normalize() == p.start
print("\n--- planning against what was reported")
print(p.to_string())
print("ordered / reported / open:", p.qty.sum(), p.n.sum(), p.open.sum())
print("Canada ordered / reported / open:", p[p.for_.str.contains("Kanada")].qty.sum(),
      p[p.for_.str.contains("Kanada")].n.sum(), p[p.for_.str.contains("Kanada")].open.sum())

# result column against the limits printed in the header
LO, HI = 25.002, 25.015
LLO, LHI = 117.9, 118.1
df["seat_hi"] = (df.left > HI + 1e-9) | (df.right > HI + 1e-9)
df["seat_lo"] = (df.left < LO - 1e-9) | (df.right < LO - 1e-9)
df["len_bad"] = (df.length > LHI + 1e-9) | (df.length < LLO - 1e-9)
df["nok_calc"] = df.seat_hi | df.seat_lo | df.len_bad
df["nok_file"] = df.result != "i.O."
print("\n--- result column against the limits in the header")
print(pd.crosstab(df.nok_file, df.nok_calc))
print("seat too big:", df.seat_hi.sum(), " seat too small:", df.seat_lo.sum(), " length out:", df.len_bad.sum())
print(df[df.nok_file != df.nok_calc][["sn", "order", "left", "right", "length", "result"]].to_string())
print("--- length out of tolerance:")
print(df[df.len_bad][["sn", "order", "length", "result"]].to_string())

# clocks
df["wait_min"] = (df.measured - df.made).dt.total_seconds() / 60
print("\n--- minutes from 'made' to 'measured'")
print(df.groupby(df.order.isin(["FA-210206", "FA-210207", "FA-210208", "FA-210209"]))["wait_min"].describe().round(1).to_string())
print("measured before made:", (df.wait_min < 0).sum())

# times in range, shifts
df["hour"] = df.made.dt.hour + df.made.dt.minute / 60
print(df.groupby("shift").hour.agg(["min", "max", "size"]).round(2).to_string())
print("--- parts per day and order group")
df["canada"] = df.order.isin(plan[plan.for_.str.contains("Kanada")].order)
print(df.groupby([df.made.dt.date, "canada"]).agg(n=("sn", "size"), nok=("nok_file", "sum")).unstack(fill_value=0).to_string())
print("--- decimals in the values:", df.left.map(lambda v: len(repr(v).split('.')[-1])).max())
df.to_pickle("/srv/desk/ai/scratch/joined.pkl")
plan.to_pickle("/srv/desk/ai/scratch/plan.pkl")
