"""
ABLATION + ROBUSTNESS (tüm dönem, PPF dahil)
Çalıştır:  python src/run_ablation.py
"""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from strategy_v2 import run_v2
from rates import ppf_daily_returns, policy_proxy, FEE
from backtest import metrics

SPLIT = "2016-01-01"
df = pd.read_csv("data/clean.csv", index_col=0, parse_dates=True)
ppf = ppf_daily_returns(df.index)
rate = policy_proxy(df.index) - FEE
NAMES = {"v0": "v0 Temel 200 gün (USD nakit)", "v1": "v1 + Kademeli", "v2": "v2 + Kur stresi",
         "v3": "v3 + PPF sığınağı", "v4": "v4 + Haftalık karar", "v5": "v5 + Faiz rejimi"}
n_configs = 0

def run(v, **kw):
    global n_configs; n_configs += 1
    return run_v2(df, v, ppf=ppf, rate=rate, **kw)

def m(o, ccy, part):
    o = o[o.index < SPLIT] if part == "is" else (o[o.index >= SPLIT] if part == "oos" else o)
    x = metrics(o[f"ret_{ccy}"])
    x["IslemYil"] = (o[["bist", "usd"]].diff().abs().sum(axis=1) > 0).sum() / (len(o) / 252)
    x["OrtBIST"] = o["bist"].mean()
    return x

runs = {v: run(v) for v in NAMES}
start = max(o.index[0] for o in runs.values())          # hepsi aynı başlangıçtan
runs = {v: o.loc[start:] for v, o in runs.items()}
base = runs["v3"]
fx_r = df["usdtry"].pct_change().reindex(base.index)
bench = pd.DataFrame(index=base.index)
bench["ret_usd"] = base["bh_usd"]; bench["bist"] = 1; bench["usd"] = 0
ppf_b = pd.DataFrame({"ret_usd": (1 + ppf.reindex(base.index)) / (1 + fx_r) - 1, "bist": 0, "usd": 0})
usd_b = pd.DataFrame({"ret_usd": 0.0, "bist": 0, "usd": 1}, index=base.index)
for b in (bench, ppf_b, usd_b):
    b["ret_try"] = (1 + b["ret_usd"]) * (1 + fx_r) - 1
allr = {**{NAMES[v]: o for v, o in runs.items()}, "BIST al-tut": bench, "%100 PPF": ppf_b, "%100 USD": usd_b}

res = {"start": str(start.date()), "tables": {}}
for part in ["is", "oos", "full"]:
    for ccy in ["usd", "try"]:
        t = pd.DataFrame({k: m(o, ccy, part) for k, o in allr.items()}).T
        res["tables"][f"{part}_{ccy}"] = t.to_dict(orient="index")
        if ccy == "usd" or part == "oos":
            print(f"\n===== {part.upper()} | {ccy.upper()} =====")
            print(t[["CAGR", "Volatilite", "Sharpe", "MaxDrawdown", "IslemYil", "OrtBIST"]].round(3).to_string())

# Karar kuralı: in-sample USD Sharpe artıyor mu?
print("\n--- Karar kuralı (in-sample USD Sharpe) ---")
prev = None
for v in NAMES:
    s = res["tables"]["is_usd"][NAMES[v]]["Sharpe"]
    print(f"{NAMES[v]:32s} Sharpe {s:.3f}" + ("" if prev is None else ("  ✓ tut" if s > prev else "  ✗ at")))
    prev = s

# Robustness (v5 ve v4)
rob = {}
def oos_is(v, **kw):
    o = run(v, **kw).loc[start:]
    return {"IS_Sharpe": m(o, "usd", "is")["Sharpe"], "OOS_Sharpe": m(o, "usd", "oos")["Sharpe"],
            "OOS_MaxDD": m(o, "usd", "oos")["MaxDrawdown"], "OOS_CAGR": m(o, "usd", "oos")["CAGR"]}
rob["carry_threshold"] = {t: oos_is("v5", carry_threshold=t) for t in [0.05, 0.10, 0.15, 0.20]}
rob["stress_threshold"] = {t: oos_is("v5", stress_threshold=t) for t in [0.05, 0.08, 0.12]}
rob["lag"] = {l: oos_is("v5", lag=l) for l in [1, 2]}
for k, v in rob.items():
    print(f"\n--- Robustness v5: {k} ---"); print(pd.DataFrame(v).T.round(3).to_string())
res["robustness_v5"] = {k: {str(a): b for a, b in v.items()} for k, v in rob.items()}
res["n_configs_tested_ablation"] = n_configs
print(f"\nBu dosyada denenen ayar sayısı: {n_configs}")

eq = pd.DataFrame({k: (1 + o["ret_usd"]).cumprod() for k, o in allr.items()})
eqt = pd.DataFrame({k: (1 + o["ret_try"]).cumprod() for k, o in allr.items()})
wk = eq.resample("W-FRI").last(); wkt = eqt.resample("W-FRI").last()
res["weekly_usd"] = {"date": [d.strftime("%Y-%m-%d") for d in wk.index], **{c: [round(float(x), 4) for x in wk[c]] for c in wk}}
res["weekly_try"] = {"date": [d.strftime("%Y-%m-%d") for d in wkt.index], **{c: [round(float(x), 4) for x in wkt[c]] for c in wkt}}
os.makedirs("results", exist_ok=True)
json.dump(res, open("results/ablation.json", "w"), ensure_ascii=False, default=float, indent=1)
