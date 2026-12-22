"""Final figures (English) for report / slides / dashboard. v7 = final frozen strategy."""
import json, os, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
from momentum_v7 import run_v7
from rates import ppf_daily_returns
from backtest import metrics

os.makedirs("results/figures", exist_ok=True)
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 160})
BLUE, GREY, GOLD, GREEN = "#1f6feb", "#8a8f98", "#bf8700", "#2da44e"
df = pd.read_csv("data/clean.csv", index_col=0, parse_dates=True)
ppf = ppf_daily_returns(df.index)
tr = run_v7(df.xu100_usd, df.usdtry, ppf).loc["2005-10-14":]
fin = json.load(open("results/final.json")); bz = json.load(open("results/brazil_test.json"))

def eq_dd(ax1, ax2, o, title, bh_label):
    e7, eb = (1 + o.ret_usd).cumprod(), (1 + o.bh_usd).cumprod()
    ax1.plot(eb.index, eb, color=GREY, lw=1.1, label=bh_label); ax1.plot(e7.index, e7, color=BLUE, lw=1.7, label="v7 relative momentum")
    ax1.set_yscale("log"); ax1.set_title(title); ax1.legend(frameon=False, loc="upper left")
    ax2.plot(eb.index, eb / eb.cummax() - 1, color=GREY, lw=1.1); ax2.plot(e7.index, e7 / e7.cummax() - 1, color=BLUE, lw=1.5)
    ax2.set_title("Drawdown"); ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
    for a in (ax1, ax2): a.axvline(pd.Timestamp("2016-01-01"), color="#555", ls="--", lw=0.9)

fig, ax = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
eq_dd(ax[0], ax[1], tr, "Turkey: growth of $1 (USD, log scale)", "BIST 100 buy & hold")
plt.tight_layout(); plt.savefig("results/figures/tr_equity.png"); plt.close()

# Brazil re-run for series
exec(open("src/brazil_test.py").read().split("o = run_v7")[0].replace('print(f"Temizlenen', '#'))
bo = run_v7(df["idx_usd"], df["fx"], mm).dropna()
df = pd.read_csv("data/clean.csv", index_col=0, parse_dates=True)
fig, ax = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
eq_dd(ax[0], ax[1], bo, "Brazil (untouched final test): growth of $1 (USD, log scale)", "Ibovespa buy & hold")
plt.tight_layout(); plt.savefig("results/figures/br_equity.png"); plt.close()

# Strategy journey: OOS Sharpe
names = ["v0 Trend 200d", "v1 +Graded", "v2 +FX stress", "v3 +MMF refuge", "v4 +Weekly", "v5 +Rate regime", "v6 Smart refuge*", "v7 Rel. momentum", "BIST B&H"]
keys = ["v0 Temel 200 gün", "v1 + Kademeli", "v2 + Kur stresi", "v3 + PPF sığınağı", "v4 + Haftalık karar", "v5 + Faiz rejimi (FİNAL)", "v6 Akıllı sığınak (keşif)", None, "BIST 100 al-tut"]
v7is = metrics(tr[tr.index < "2016"].ret_usd)["Sharpe"]; v7oos = metrics(tr[tr.index >= "2016"].ret_usd)["Sharpe"]
isS = [fin["tables"]["is_usd"][k]["Sharpe"] if k else v7is for k in keys]
ooS = [fin["tables"]["oos_usd"][k]["Sharpe"] if k else v7oos for k in keys]
x = np.arange(len(names)); fig, ax = plt.subplots(figsize=(12, 4.6))
ax.bar(x - 0.2, isS, 0.4, color="#9ec1f7", label="2005–2015 (in-sample)")
ax.bar(x + 0.2, ooS, 0.4, color=BLUE, label="2016–2025 (out-of-sample)")
ax.axhline(0, color="#333", lw=0.8); ax.set_xticks(x); ax.set_xticklabels(names, rotation=20, ha="right")
ax.set_ylabel("Sharpe (USD)"); ax.set_title("Turkey: every version we tried (* = idea formed after seeing results)"); ax.legend(frameon=False)
plt.tight_layout(); plt.savefig("results/figures/journey_sharpe.png"); plt.close()

# Two-country Sharpe comparison
fig, ax = plt.subplots(figsize=(9, 4))
lab = ["Turkey\n2005–15", "Turkey\n2016–25", "Brazil\n2006–15", "Brazil\n2016–25"]
v7v = [v7is, v7oos, bz["2006_2015"]["v7"]["Sharpe"], bz["2016_2025"]["v7"]["Sharpe"]]
bhv = [fin["tables"]["is_usd"]["BIST 100 al-tut"]["Sharpe"], fin["tables"]["oos_usd"]["BIST 100 al-tut"]["Sharpe"],
       bz["2006_2015"]["bh"]["Sharpe"], bz["2016_2025"]["bh"]["Sharpe"]]
x = np.arange(4); ax.bar(x - 0.2, v7v, 0.4, color=BLUE, label="v7"); ax.bar(x + 0.2, bhv, 0.4, color=GREY, label="Index buy & hold")
ax.set_xticks(x); ax.set_xticklabels(lab); ax.set_ylabel("Sharpe (USD)"); ax.legend(frameon=False); ax.set_title("v7 vs buy & hold, two countries")
plt.tight_layout(); plt.savefig("results/figures/two_country.png"); plt.close()

# Allocation over time (Turkey)
al = tr[["bist", "usd", "try"]].resample("ME").mean()
fig, ax = plt.subplots(figsize=(11, 2.8))
ax.stackplot(al.index, al["bist"], al["usd"], al["try"], colors=[BLUE, GREEN, GOLD], labels=["BIST 100", "USD", "TRY money market"], alpha=0.9)
ax.set_ylim(0, 1); ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
ax.legend(frameon=False, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.25)); ax.set_title("v7 allocation (monthly average)", pad=28)
plt.tight_layout(); plt.savefig("results/figures/tr_allocation.png"); plt.close()

# 2025 simulation, 100k TRY
x25 = tr.loc["2025-01-02":]
s = pd.DataFrame({"v7": (1 + x25.ret_local).cumprod() * 100, "BIST 100 buy & hold": (1 + x25.bh_local).cumprod() * 100,
                  "TRY money market": (1 + ppf.reindex(x25.index)).cumprod() * 100,
                  "USD cash": df.usdtry.reindex(x25.index) / df.usdtry.loc[:"2024-12-31"].iloc[-1] * 100})
fig, ax = plt.subplots(figsize=(11, 4))
for c, col in zip(s.columns, [BLUE, GREY, GOLD, GREEN]): ax.plot(s.index, s[c], color=col, lw=1.7 if c == "v7" else 1.1, label=f"{c}: {s[c].iloc[-1]:.0f}k")
ax.set_ylabel("thousand TRY"); ax.set_title("2025 live-style simulation: 100,000 TRY invested on 2 Jan 2025"); ax.legend(frameon=False, loc="upper left")
plt.tight_layout(); plt.savefig("results/figures/sim2025.png"); plt.close()

out = {"tr": {p: {"v7": metrics(x.ret_usd), "bh": metrics(x.bh_usd),
                  "switches": float((x[["bist", "usd", "try"]].diff().abs().sum(axis=1) > 0).sum() / (len(x) / 252))}
              for p, x in [("2005_2015", tr[tr.index < "2016"]), ("2016_2025", tr[tr.index >= "2016"]), ("full", tr)]},
       "sim2025_end_k_try": {c: float(s[c].iloc[-1]) for c in s}, "sim2025_maxdd": {c: float((s[c] / s[c].cummax() - 1).min()) for c in s},
       "alloc_share": {c: float(tr[c].mean()) for c in ["bist", "usd", "try"]}}
json.dump(out, open("results/v7_final.json", "w"), indent=1, default=float)
print(json.dumps(out, indent=1, default=float)[:2500])
