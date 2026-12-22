"""
SON TEST — v7 kuralı Brezilya'da, HİÇBİR parametre değiştirilmeden, BİR kez.
Sepetler: Bovespa (^BVSP), dolar, Selic (yerel para piyasası).
Main result uses the RAW BRL=X series (no cleaning), so no future data can enter the test.
Sensitivity only (CLEAN_FX=1): isolated bad prints (>2% from a 5-day CENTRED median) are replaced by the
previous value. A centred window uses the next two days, so it is reported as a sensitivity check, never
as the headline. A past-only (trailing) window was tried and rejected: it flags 778 days, i.e. it
removes genuine FX moves, not just bad prints. FX data starts 2006-03-24.
"""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from momentum_v7 import run_v7
from backtest import metrics

raw = pd.read_csv("data/raw/brazil.csv", index_col=0, parse_dates=True).sort_index()
raw.columns = ["fx", "bvsp", "selic_pct"]

# Selic: iş günü başına yüzde -> kümülatif endeks
sel = raw["selic_pct"].dropna() / 100
sel_idx = (1 + sel).cumprod()

df = raw[["fx", "bvsp"]].dropna(subset=["bvsp"]).copy()
df["fx"] = df["fx"].ffill()
df = df[df.index >= "2006-03-24"].dropna()

CLEAN_FX = os.environ.get("CLEAN_FX") == "1"
med = df["fx"].rolling(5, center=True, min_periods=3).median()
bad = (df["fx"] / med - 1).abs() > 0.02
if CLEAN_FX:  # sensitivity check only (uses a centred window, see docstring)
    print(f"Temizlenen hatalı kur günü: {int(bad.sum())}")
    df.loc[bad, "fx"] = np.nan
    df["fx"] = df["fx"].ffill()

df["idx_usd"] = df["bvsp"] / df["fx"]
mm = sel_idx.reindex(df.index.union(sel_idx.index)).ffill().reindex(df.index).pct_change()

o = run_v7(df["idx_usd"], df["fx"], mm).dropna()
print(f"Dönem: {o.index[0].date()} -> {o.index[-1].date()}")

def row(x, label):
    mu, mb = metrics(x.ret_usd), metrics(x.bh_usd)
    tr = (x[["bist", "usd", "try"]].diff().abs().sum(axis=1) > 0).sum() / (len(x) / 252)
    print(f"{label}: v7 Sharpe {mu['Sharpe']:.3f} CAGR {mu['CAGR']:+.3f} DD {mu['MaxDrawdown']:.3f} geçiş/yıl {tr:.1f} "
          f"| hisse %{x.bist.mean()*100:.0f} USD %{x.usd.mean()*100:.0f} faiz %{x['try'].mean()*100:.0f} "
          f"|| Bovespa al-tut Sharpe {mb['Sharpe']:.3f} CAGR {mb['CAGR']:+.3f} DD {mb['MaxDrawdown']:.3f}")
    return {"v7": mu, "bh": mb, "switches_per_year": float(tr)}

res = {"period": [str(o.index[0].date()), str(o.index[-1].date())], "fx_cleaned": CLEAN_FX,
       "fx_bad_days_cleaned": int(bad.sum()) if CLEAN_FX else 0}
res["2006_2015"] = row(o[o.index < "2016"], "2006-15")
res["2016_2025"] = row(o[o.index >= "2016"], "2016-25")
res["full"] = row(o, "Tümü  ")
y = pd.DataFrame({"v7": (1 + o.ret_usd).resample("YE").prod() - 1, "Bovespa": (1 + o.bh_usd).resample("YE").prod() - 1})
y.index = y.index.year
print((y * 100).round(0).to_string())
res["yearly"] = {int(k): {c: float(v) for c, v in r.items()} for k, r in y.iterrows()}
eq = pd.DataFrame({"v7": (1 + o.ret_usd).cumprod(), "Bovespa al-tut": (1 + o.bh_usd).cumprod()}).resample("W-FRI").last()
res["weekly"] = {"date": [d.strftime("%Y-%m-%d") for d in eq.index], **{c: [round(float(v), 4) for v in eq[c]] for c in eq}}
out = "results/brazil_test_cleaned_sensitivity.json" if CLEAN_FX else "results/brazil_test.json"
json.dump(res, open(out, "w"), ensure_ascii=False, indent=1, default=float)
