"""
TÜM ANALİZ  (Milestone 2 + 3 + Final)
  1) Ana sonuç: in-sample (2005-2015) ve out-of-sample (2016-2025), dolar ve TL bazında
  2) Robustness: ortalama penceresi, maliyet, sinyal para birimi, işlem gecikmesi
  3) Kriz dönemleri: strateji büyük düşüşlerde ne yaptı?
  4) Grafikler + results/results.json (dashboard ve rapor bunu kullanır)

Çalıştır:  python src/pipeline.py  &&  python src/run_all.py
"""
import json
import os
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(__file__))
from backtest import run, metrics, summary, make_position  # noqa: E402

WINDOW, COST, BASIS, LAG = 200, 0.003, "usd", 1    # spec'te SABİTLENEN ana ayarlar
SPLIT = "2016-01-01"
CRISES = {   # spec'te önceden yazılan stres dönemleri
    "2008 küresel kriz": ("2008-01-01", "2009-03-31"),
    "2013 Gezi + Fed taper": ("2013-05-01", "2014-01-31"),
    "2018 kur krizi": ("2018-01-01", "2018-12-31"),
    "2020 Covid": ("2020-02-15", "2020-04-30"),
}
os.makedirs("results", exist_ok=True)
df = pd.read_csv("data/clean.csv", index_col=0, parse_dates=True)
n_configs = 0


def split(out):
    return out[out.index < SPLIT], out[out.index >= SPLIT]


def fmt(tbl):
    t = tbl.copy().astype(object)
    for r in t.index:
        for c in t.columns:
            v = tbl.loc[r, c]
            if pd.isna(v): t.loc[r, c] = "-"
            elif r in ("Sharpe", "YillikIslem"): t.loc[r, c] = f"{v:.2f}"
            else: t.loc[r, c] = f"{v:.1%}"
    return t


# ---------- 1) ANA SONUÇ ----------
main = run(df, WINDOW, COST, BASIS, LAG); n_configs += 1
ins, oos = split(main)
res = {"settings": {"window": WINDOW, "cost": COST, "basis": BASIS, "lag": LAG, "split": SPLIT,
                    "start": str(main.index[0].date()), "end": str(main.index[-1].date())},
       "main": {}}
for name, part in [("in_sample", ins), ("out_of_sample", oos), ("full", main)]:
    res["main"][name] = {}
    for ccy in ["usd", "try"]:
        tbl = summary(part, ccy)
        res["main"][name][ccy] = tbl.to_dict()
        print(f"\n===== {name.upper()} | {ccy.upper()} bazında | "
              f"{part.index[0].date()} -> {part.index[-1].date()} =====")
        print(fmt(tbl).fillna("-"))

# maliyetsiz versiyon (maliyetin etkisini görmek için)
res["main"]["oos_gross_usd"] = metrics(oos["strat_gross_usd"], oos["pos"])

# ---------- 2) ROBUSTNESS (hepsi out-of-sample, dolar bazında) ----------
def oos_metrics(**kw):
    global n_configs
    n_configs += 1
    o = run(df, **kw)
    o = o[o.index >= SPLIT]
    s, b = metrics(o["strat_usd"], o["pos"]), metrics(o["bh_usd"])
    return {"Sharpe": s["Sharpe"], "MaxDrawdown": s["MaxDrawdown"], "CAGR": s["CAGR"],
            "BH_Sharpe": b["Sharpe"], "BH_MaxDrawdown": b["MaxDrawdown"], "BH_CAGR": b["CAGR"],
            "YillikIslem": s["YillikIslem"]}

rob = {}
rob["window"] = {w: oos_metrics(window=w, cost=COST, basis=BASIS, lag=LAG) for w in [100, 150, 200, 250, 300]}
rob["cost"] = {c: oos_metrics(window=WINDOW, cost=c, basis=BASIS, lag=LAG) for c in [0, 0.0015, 0.003, 0.006, 0.01]}
rob["basis"] = {b: oos_metrics(window=WINDOW, cost=COST, basis=b, lag=LAG) for b in ["usd", "try"]}
rob["lag"] = {l: oos_metrics(window=WINDOW, cost=COST, basis=BASIS, lag=l) for l in [1, 2]}
res["robustness"] = {k: {str(kk): vv for kk, vv in v.items()} for k, v in rob.items()}
for k, v in rob.items():
    print(f"\n--- Robustness: {k} (out-of-sample, USD) ---")
    print(pd.DataFrame(v).T[["Sharpe", "BH_Sharpe", "MaxDrawdown", "BH_MaxDrawdown", "CAGR", "BH_CAGR", "YillikIslem"]].round(3))

# ---------- 3) KRİZ DÖNEMLERİ ----------
crisis = {}
for name, (a, b) in CRISES.items():
    p = main.loc[a:b]
    if len(p) < 5:
        continue
    crisis[name] = {"BH": float((1 + p["bh_usd"]).prod() - 1),
                    "Strateji": float((1 + p["strat_usd"]).prod() - 1),
                    "PiyasadaKalma": float(p["pos"].mean())}
res["crises"] = crisis
print("\n--- Kriz dönemleri (USD toplam getiri) ---")
print(pd.DataFrame(crisis).T.round(3))

res["n_configs_tested"] = n_configs
print(f"\nToplam denenen ayar sayısı: {n_configs} (raporda belirtilecek)")

# ---------- 4) ZAMAN SERİLERİ (dashboard için haftalık) ----------
eq = pd.DataFrame({
    "bh_usd": (1 + main["bh_usd"]).cumprod(), "strat_usd": (1 + main["strat_usd"]).cumprod(),
    "bh_try": (1 + main["bh_try"]).cumprod(), "strat_try": (1 + main["strat_try"]).cumprod(),
})
dd = eq / eq.cummax() - 1
sig = df[["xu100_usd"]].copy()
sig["ma"] = sig["xu100_usd"].rolling(WINDOW).mean()
sig["pos"] = main["pos"]
wk = pd.concat([eq, dd.add_suffix("_dd"), sig], axis=1, sort=True).loc[main.index].resample("W-FRI").last().dropna()
res["weekly"] = {"date": [d.strftime("%Y-%m-%d") for d in wk.index],
                 **{c: [round(float(x), 5) for x in wk[c]] for c in wk.columns}}

with open("results/results.json", "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1, default=float)

# ---------- 5) GRAFİKLER ----------
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
C_BH, C_S = "#8a8f98", "#1f6feb"

fig, ax = plt.subplots(figsize=(11, 4.2))
ax.plot(sig.index, sig["xu100_usd"], color="#333", lw=1, label="BIST 100 (dolar bazında)")
ax.plot(sig.index, sig["ma"], color="#e3a008", lw=1.6, label=f"{WINDOW} günlük ortalama")
out_mkt = (main["pos"] == 0)
ymin, ymax = sig["xu100_usd"].min(), sig["xu100_usd"].max()
ax.fill_between(main.index, ymin, ymax, where=out_mkt, color="#d1242f", alpha=0.12, lw=0, label="Dolarda (piyasa dışı)")
ax.set_yscale("log"); ax.legend(loc="upper left", frameon=False); ax.set_title("Sinyal: dolar bazında BIST 100 ve 200 günlük ortalama")
plt.tight_layout(); plt.savefig("results/fig_signal.png", dpi=150); plt.close()

fig, ax = plt.subplots(2, 1, figsize=(11, 7), sharex=True, gridspec_kw={"height_ratios": [2, 1]})
ax[0].plot(eq.index, eq["bh_usd"], color=C_BH, label="Buy & Hold BIST 100")
ax[0].plot(eq.index, eq["strat_usd"], color=C_S, label="Strateji (maliyetli)")
ax[0].set_yscale("log"); ax[0].set_title("1 doların büyümesi (log ölçek)")
ax[1].plot(dd.index, dd["bh_usd"], color=C_BH); ax[1].plot(dd.index, dd["strat_usd"], color=C_S)
ax[1].set_title("Drawdown (zirveden düşüş), dolar bazında")
for a in ax: a.axvline(pd.Timestamp(SPLIT), color="#555", ls="--", lw=1)
ax[0].text(pd.Timestamp(SPLIT), ax[0].get_ylim()[1], "  out-of-sample →", va="top", color="#555")
ax[0].legend(frameon=False)
plt.tight_layout(); plt.savefig("results/fig_equity_drawdown.png", dpi=150); plt.close()

fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
w = rob["window"]; ks = list(w.keys())
ax[0].bar([str(k) for k in ks], [w[k]["Sharpe"] for k in ks], color=[C_S if k == WINDOW else "#9ec1f7" for k in ks])
ax[0].axhline(w[WINDOW]["BH_Sharpe"], color=C_BH, ls="--", label="Buy & Hold")
ax[0].set_title("Out-of-sample Sharpe: ortalama penceresi"); ax[0].set_xlabel("gün"); ax[0].legend(frameon=False)
c = rob["cost"]; ks = list(c.keys())
ax[1].bar([f"%{k*100:.2f}" for k in ks], [c[k]["Sharpe"] for k in ks], color=[C_S if k == COST else "#9ec1f7" for k in ks])
ax[1].axhline(c[COST]["BH_Sharpe"], color=C_BH, ls="--")
ax[1].set_title("Out-of-sample Sharpe: işlem maliyeti"); ax[1].set_xlabel("işlem başına maliyet")
plt.tight_layout(); plt.savefig("results/fig_robustness.png", dpi=150); plt.close()
print("\nGrafikler ve results/results.json kaydedildi.")
