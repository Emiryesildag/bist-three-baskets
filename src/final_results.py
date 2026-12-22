"""
FİNAL SONUÇLAR — rapor, sunum ve dashboard bu dosyanın çıktılarını kullanır.
Son versiyon: v5 (önceden sabitlenen karar kuralına göre). v6: sonradan eklenen keşif bulgusu.
Çalıştır:  python src/final_results.py
"""
import json, os, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
from strategy_v2 import run_v2
from rates import ppf_daily_returns, policy_proxy, FEE
from backtest import metrics

SPLIT = "2016-01-01"
df = pd.read_csv("data/clean.csv", index_col=0, parse_dates=True)
ppf = ppf_daily_returns(df.index); rate = policy_proxy(df.index) - FEE
V = {"v0": "v0 Temel 200 gün", "v1": "v1 + Kademeli", "v2": "v2 + Kur stresi", "v3": "v3 + PPF sığınağı",
     "v4": "v4 + Haftalık karar", "v5": "v5 + Faiz rejimi (FİNAL)", "v6": "v6 Akıllı sığınak (keşif)"}
runs = {v: run_v2(df, v, ppf=ppf, rate=rate) for v in V}
start = max(o.index[0] for o in runs.values())
runs = {v: o.loc[start:] for v, o in runs.items()}
idx = runs["v5"].index
fx_r = df["usdtry"].pct_change().reindex(idx)
bh = pd.DataFrame({"ret_usd": runs["v5"]["bh_usd"], "bist": 1.0, "usd": 0.0, "try": 0.0})
pp = pd.DataFrame({"ret_usd": (1 + ppf.reindex(idx)) / (1 + fx_r) - 1, "bist": 0.0, "usd": 0.0, "try": 1.0})
for b in (bh, pp):
    b["ret_try"] = (1 + b["ret_usd"]) * (1 + fx_r) - 1
allr = {**{V[v]: o for v, o in runs.items()}, "BIST 100 al-tut": bh, "%100 TL para piyasası": pp}

def part(o, p):
    return o[o.index < SPLIT] if p == "is" else o[o.index >= SPLIT] if p == "oos" else o

def mm(o, ccy):
    x = metrics(o[f"ret_{ccy}"])
    x["IslemYil"] = float((o[["bist", "usd"]].diff().abs().sum(axis=1) > 0).sum() / (len(o) / 252))
    x["OrtBIST"] = float(o["bist"].mean())
    return {k: float(v) for k, v in x.items()}

R = {"period": {"start": str(start.date()), "end": str(idx[-1].date()), "split": SPLIT}, "tables": {}}
for p in ["is", "oos", "full"]:
    for c in ["usd", "try"]:
        R["tables"][f"{p}_{c}"] = {k: mm(part(o, p), c) for k, o in allr.items()}

# Kriz dönemleri (USD toplam getiri)
CR = {"2008 küresel kriz": ("2008-01-01", "2009-03-31"), "2013 Gezi + Fed": ("2013-05-01", "2014-01-31"),
      "2018 kur krizi": ("2018-01-01", "2018-12-31"), "2020 Covid": ("2020-02-15", "2020-04-30"),
      "2021 kur şoku": ("2021-09-01", "2021-12-31"), "Mart 2025 şoku": ("2025-03-17", "2025-04-30")}
R["crises"] = {n: {k: float((1 + o.loc[a:b, "ret_usd"]).prod() - 1) for k, o in
                   [("BIST al-tut", bh), ("v5 FİNAL", runs["v5"]), ("v6 keşif", runs["v6"])]} for n, (a, b) in CR.items()}
# Yıllık USD getirileri
yr = pd.DataFrame({k: (1 + o["ret_usd"]).resample("YE").prod() - 1 for k, o in
                   [("BIST al-tut", bh), ("v5 FİNAL", runs["v5"]), ("v6 keşif", runs["v6"]), ("%100 PPF", pp)]})
yr.index = yr.index.year
R["yearly_usd"] = {int(y): {k: float(v) for k, v in r.items()} for y, r in yr.iterrows()}

# 2025 simülasyonu, 100.000 TL
s25 = {}
for k, o in [("v5 FİNAL", runs["v5"]), ("v6 keşif", runs["v6"]), ("BIST al-tut", bh), ("%100 PPF", pp)]:
    x = o.loc["2025-01-02":]
    s25[k] = {"son_TL": float((1 + x["ret_try"]).prod() * 100000), "getiri_TL": float((1 + x["ret_try"]).prod() - 1),
              "getiri_USD": float((1 + x["ret_usd"]).prod() - 1),
              "maxdd_TL": float(((1 + x["ret_try"]).cumprod() / (1 + x["ret_try"]).cumprod().cummax() - 1).min())}
s25["%100 dolar"] = {"son_TL": float((1 + fx_r.loc["2025-01-02":]).prod() * 100000),
                     "getiri_TL": float((1 + fx_r.loc["2025-01-02":]).prod() - 1), "getiri_USD": 0.0, "maxdd_TL": None}
R["sim2025"] = s25

# Haftalık seriler (dashboard)
eq = pd.DataFrame({k: (1 + o["ret_usd"]).cumprod() for k, o in allr.items()})
dd = eq / eq.cummax() - 1
w = eq.resample("W-FRI").last(); wd = dd.resample("W-FRI").min()
wt = runs["v5"][["bist", "try", "usd"]].resample("W-FRI").mean()
R["weekly"] = {"date": [d.strftime("%Y-%m-%d") for d in w.index],
               "equity_usd": {c: [round(float(x), 4) for x in w[c]] for c in w},
               "drawdown_usd": {c: [round(float(x), 4) for x in wd[c]] for c in wd},
               "v5_weights": {c: [round(float(x), 3) for x in wt[c]] for c in wt}}
abl = json.load(open("results/ablation.json"))
R["robustness_v5"] = abl["robustness_v5"]
R["n_configs_total"] = 37
os.makedirs("results", exist_ok=True)
json.dump(R, open("results/final.json", "w"), ensure_ascii=False, indent=1)

# ---------- konsola özet ----------
for p in ["is", "oos"]:
    t = pd.DataFrame(R["tables"][f"{p}_usd"]).T[["CAGR", "Volatilite", "Sharpe", "MaxDrawdown", "IslemYil", "OrtBIST"]]
    print(f"\n== {p.upper()} USD ==\n", t.round(3).to_string())
print("\n== OOS TL ==\n", pd.DataFrame(R["tables"]["oos_try"]).T[["CAGR", "Sharpe", "MaxDrawdown"]].round(3).to_string())
print("\n== Krizler (USD) ==\n", pd.DataFrame(R["crises"]).T.round(3).to_string())
print("\n== 2025 ==\n", pd.DataFrame(s25).T.round(3).to_string())

# ---------- grafikler ----------
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 150})
C = {"BIST 100 al-tut": "#8a8f98", V["v5"]: "#1f6feb", V["v6"]: "#2da44e", "%100 TL para piyasası": "#bf8700"}
fig, ax = plt.subplots(2, 1, figsize=(11, 7), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
for k, c in C.items():
    ax[0].plot(eq.index, eq[k], color=c, lw=1.6 if "FİNAL" in k else 1.1, label=k)
    ax[1].plot(dd.index, dd[k], color=c, lw=1.1)
ax[0].set_yscale("log"); ax[0].set_title("1 doların büyümesi (dolar bazında, log ölçek)")
ax[1].set_title("Drawdown (zirveden düşüş)")
for a in ax: a.axvline(pd.Timestamp(SPLIT), color="#555", ls="--", lw=1)
ax[0].text(pd.Timestamp(SPLIT), ax[0].get_ylim()[1], "  out-of-sample →", va="top", color="#555")
ax[0].legend(frameon=False, fontsize=9, loc="upper left")
plt.tight_layout(); plt.savefig("results/fig_final_equity.png"); plt.close()

names = [V[v] for v in V] + ["BIST 100 al-tut"]
short = ["v0", "v1", "v2", "v3", "v4", "v5", "v6", "BIST"]
isS = [R["tables"]["is_usd"][n]["Sharpe"] for n in names]; ooS = [R["tables"]["oos_usd"][n]["Sharpe"] for n in names]
x = np.arange(len(names)); fig, ax = plt.subplots(figsize=(11, 4.2))
ax.bar(x - 0.2, isS, 0.4, color="#9ec1f7", label="In-sample 2005–2015")
ax.bar(x + 0.2, ooS, 0.4, color="#1f6feb", label="Out-of-sample 2016–2025")
ax.axhline(0, color="#333", lw=0.8); ax.set_xticks(x); ax.set_xticklabels(short)
ax.set_title("Ablation: dolar bazında Sharpe oranı"); ax.legend(frameon=False)
plt.tight_layout(); plt.savefig("results/fig_ablation_sharpe.png"); plt.close()

fig, ax = plt.subplots(figsize=(11, 4)); yy = yr.loc[2006:]
xx = np.arange(len(yy))
for i, (k, c) in enumerate([("BIST al-tut", "#8a8f98"), ("v5 FİNAL", "#1f6feb"), ("%100 PPF", "#bf8700")]):
    ax.bar(xx + (i - 1) * 0.27, yy[k] * 100, 0.27, color=c, label=k)
ax.axhline(0, color="#333", lw=0.8); ax.set_xticks(xx); ax.set_xticklabels(yy.index, rotation=45)
ax.axvline(list(yy.index).index(2016) - 0.5, color="#555", ls="--", lw=1)
ax.set_title("Yıllık getiri, dolar bazında (%)"); ax.legend(frameon=False)
plt.tight_layout(); plt.savefig("results/fig_yearly.png"); plt.close()
print("\nGrafikler kaydedildi.")
