"""
v7 DONDURULDU — strateji değişmeden yapılan kontroller (yeni strateji denemesi değildir):
  1) Temettü duyarlılığı: BIST 100 fiyat endeksine yıllık %2 / %4 temettü verimi eklenirse
  2) Maliyet duyarlılığı: maliyetler x0, x2, x3
  3) Uygulama gecikmesi: 1 gün yerine 2 gün
Hepsi dolar bazında, risksiz faiz = 0 (Türkiye ve Brezilya için aynı varsayım).
"""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import momentum_v7 as m7
from rates import ppf_daily_returns
from backtest import metrics

df = pd.read_csv("data/clean.csv", index_col=0, parse_dates=True)
ppf = ppf_daily_returns(df.index)
START = "2005-10-14"

def run(idx_usd=None, lag=1, cost_mult=1.0):
    m7.C_STOCK, m7.C_FX = 0.001 * cost_mult, 0.002 * cost_mult
    o = m7.run_v7(df.xu100_usd if idx_usd is None else idx_usd, df.usdtry, ppf, lag=lag).loc[START:]
    m7.C_STOCK, m7.C_FX = 0.001, 0.002
    p = {"2005-15": o[o.index < "2016"], "2016-25": o[o.index >= "2016"], "Tümü": o}
    return {k: {"v7_Sharpe": metrics(x.ret_usd)["Sharpe"], "v7_CAGR": metrics(x.ret_usd)["CAGR"],
                "v7_MaxDD": metrics(x.ret_usd)["MaxDrawdown"], "BH_Sharpe": metrics(x.bh_usd)["Sharpe"],
                "BH_CAGR": metrics(x.bh_usd)["CAGR"], "BH_MaxDD": metrics(x.bh_usd)["MaxDrawdown"]} for k, x in p.items()}

out = {"base": run()}
t = (df.index - df.index[0]).days / 365.25
for d in [0.02, 0.04]:
    out[f"temettu_{int(d*100)}"] = run(idx_usd=df.xu100_usd * (1 + d) ** t)
for c in [0, 2, 3]:
    out[f"maliyet_x{c}"] = run(cost_mult=c)
out["gecikme_2gun"] = run(lag=2)
for k, v in out.items():
    print(f"\n--- {k} ---"); print(pd.DataFrame(v).T.round(3).to_string())
json.dump(out, open("results/v7_checks.json", "w"), ensure_ascii=False, indent=1, default=float)
