"""Export CSV/JSON files for the dashboard (v7 final, frozen)."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from momentum_v7 import run_v7
from rates import ppf_daily_returns
from backtest import metrics
os.makedirs("dashboard", exist_ok=True)
df = pd.read_csv("data/clean.csv", index_col=0, parse_dates=True)
ppf = ppf_daily_returns(df.index)
tr = run_v7(df.xu100_usd, df.usdtry, ppf).loc["2005-10-14":]
exec(open("src/brazil_test.py").read().split("o = run_v7")[0].replace('print(f"Temizlenen', '#'))
bo = run_v7(df["idx_usd"], df["fx"], mm).dropna()
df = pd.read_csv("data/clean.csv", index_col=0, parse_dates=True)

# 1 monthly growth of $1 + drawdown
rows = []
for country, o, idx in [("Turkey", tr, "BIST 100"), ("Brazil", bo, "Ibovespa")]:
    for s, col in [("v7", "ret_usd"), (idx + " buy & hold", "bh_usd")]:
        e = (1 + o[col]).cumprod(); dd = e / e.cummax() - 1
        m = pd.DataFrame({"value": e, "dd": dd}).resample("ME").last()
        for d, r in m.iterrows():
            rows.append({"date": d.strftime("%Y-%m-%d"), "country": country, "series": "v7" if s == "v7" else "Index buy & hold",
                         "growth_of_1usd": round(r.value, 4), "drawdown": round(r.dd, 4)})
pd.DataFrame(rows).to_csv("dashboard/growth_monthly.csv", index=False)

# 2 summary metrics
bz = json.load(open("results/brazil_test.json"))
summ = []
for p, a, b in [("2005–2015", None, "2016"), ("2016–2025", "2016", None), ("Full period", None, None)]:
    x = tr.loc[a:] if a else tr; x = x[x.index < b] if b else x
    m7, mb = metrics(x.ret_usd), metrics(x.bh_usd)
    summ.append({"country": "Turkey", "period": p, "v7_sharpe": m7["Sharpe"], "index_sharpe": mb["Sharpe"], "v7_cagr": m7["CAGR"],
                 "index_cagr": mb["CAGR"], "v7_maxdd": m7["MaxDrawdown"], "index_maxdd": mb["MaxDrawdown"]})
for p, k in [("2006–2015", "2006_2015"), ("2016–2025", "2016_2025"), ("Full period", "full")]:
    v, b = bz[k]["v7"], bz[k]["bh"]
    summ.append({"country": "Brazil", "period": p, "v7_sharpe": v["Sharpe"], "index_sharpe": b["Sharpe"], "v7_cagr": v["CAGR"],
                 "index_cagr": b["CAGR"], "v7_maxdd": v["MaxDrawdown"], "index_maxdd": b["MaxDrawdown"]})
pd.DataFrame(summ).round(4).to_csv("dashboard/summary.csv", index=False)

# 3 versions journey (Turkey, USD Sharpe)
fin = json.load(open("results/final.json"))
names = [("v0", "200-day trend, USD cash", "v0 Temel 200 gün"), ("v1", "+ graded position", "v1 + Kademeli"),
         ("v2", "+ FX-stress filter", "v2 + Kur stresi"), ("v3", "+ money-market refuge", "v3 + PPF sığınağı"),
         ("v4", "+ weekly decision", "v4 + Haftalık karar"), ("v5", "+ rate regime", "v5 + Faiz rejimi (FİNAL)"),
         ("v6*", "smart refuge (idea formed after seeing results)", "v6 Akıllı sığınak (keşif)"), ("v7", "relative momentum (final)", None),
         ("BIST", "BIST 100 buy & hold", "BIST 100 al-tut")]
ver = []
for v, desc, k in names:
    if k:
        i, o = fin["tables"]["is_usd"][k], fin["tables"]["oos_usd"][k]
    else:
        i, o = metrics(tr[tr.index < "2016"].ret_usd), metrics(tr[tr.index >= "2016"].ret_usd)
    ver.append({"version": v, "idea": desc, "sharpe_2005_2015": i["Sharpe"], "sharpe_2016_2025": o["Sharpe"], "maxdd_2016_2025": o["MaxDrawdown"]})
pd.DataFrame(ver).round(4).to_csv("dashboard/versions.csv", index=False)

# 4 crises & rallies, v7 vs BIST (USD)
ep = [("2008 global crisis", "2008-01-01", "2009-03-31", "crisis"), ("2013 taper / Gezi", "2013-05-01", "2014-01-31", "crisis"),
      ("2018 FX crisis", "2018-01-01", "2018-12-31", "crisis"), ("Covid 2020", "2020-02-15", "2020-04-30", "crisis"),
      ("2021 FX shock", "2021-09-01", "2021-12-31", "crisis"), ("March 2025 shock", "2025-03-17", "2025-04-30", "crisis"),
      ("2009", "2009-01-01", "2009-12-31", "rally"), ("2012", "2012-01-01", "2012-12-31", "rally"), ("2022", "2022-01-01", "2022-12-31", "rally")]
cr = []
for n, a, b, kind in ep:
    x = tr.loc[a:b]
    cr.append({"episode": n, "kind": kind, "start": a, "end": b, "v7_return": (1 + x.ret_usd).prod() - 1, "bist_return": (1 + x.bh_usd).prod() - 1})
pd.DataFrame(cr).round(4).to_csv("dashboard/episodes.csv", index=False)

# 5 2025 simulation (daily, thousand TRY)
x25 = tr.loc["2025-01-02":]
s = pd.DataFrame({"v7": (1 + x25.ret_local).cumprod() * 100, "BIST 100 buy & hold": (1 + x25.bh_local).cumprod() * 100,
                  "TRY money market": (1 + ppf.reindex(x25.index)).cumprod() * 100,
                  "USD cash": df.usdtry.reindex(x25.index) / df.usdtry.loc[:"2024-12-31"].iloc[-1] * 100})
s.index.name = "date"; s.index = s.index.strftime("%Y-%m-%d")
s.round(3).to_csv("dashboard/sim2025.csv")

# 6 allocation by year
al = tr[["bist", "usd", "try"]].groupby(tr.index.year).mean().round(4)
al.index.name = "year"; al.columns = ["bist_share", "usd_share", "try_mm_share"]
al.to_csv("dashboard/allocation_yearly.csv")
print(pd.read_csv("dashboard/episodes.csv").to_string()); print(pd.read_csv("dashboard/summary.csv").to_string())
print(s.tail(1)); print(pd.read_csv("dashboard/versions.csv").to_string())
