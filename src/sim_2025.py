"""
2025 SİMÜLASYONU: 2 Ocak 2025'te 100.000 TL ile başlasaydık ne olurdu?
Sinyaller 2024 ve öncesi verilerle oluşan ortalamaları da kullanır (gerçek hayattaki gibi).
Çalıştır:  python src/sim_2025.py
"""
import json, os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from strategy_v2 import run_v2, fx_stress
from rates import ppf_daily_returns

START, CAPITAL = "2025-01-02", 100_000
df = pd.read_csv("data/clean.csv", index_col=0, parse_dates=True)
ppf = ppf_daily_returns(df.index)

names = {"v0": "Temel (200 gün)", "v1": "+ Kademeli", "v2": "+ Kur stresi", "v3": "Son algoritma (+PPF sığınağı)"}
runs = {v: run_v2(df, v, ppf).loc[START:] for v in names}
idx = runs["v3"].index
fx_r = df["usdtry"].pct_change().reindex(idx)

series_try = {names[v]: (1 + runs[v]["ret_try"]).cumprod() * CAPITAL for v in names}
series_try["BIST 100 al-tut"] = (1 + runs["v3"]["bh_try"]).cumprod() * CAPITAL
series_try["%100 para piyasası fonu"] = (1 + ppf.reindex(idx)).cumprod() * CAPITAL
series_try["%100 dolar"] = (1 + fx_r).cumprod() * CAPITAL
eq = pd.DataFrame(series_try)
# gün 1 başlangıcı: ilk günün getirisini de dahil etmek için başa 100.000 satırı ekle
eq.loc[pd.Timestamp("2024-12-31")] = CAPITAL
eq = eq.sort_index()
fx_end = df["usdtry"].reindex(eq.index).ffill()
eq_usd = eq.div(fx_end, axis=0)

summary = pd.DataFrame({
    "Yıl sonu (TL)": eq.iloc[-1].round(0),
    "Getiri TL": eq.iloc[-1] / CAPITAL - 1,
    "Getiri USD": eq_usd.iloc[-1] / eq_usd.iloc[0] - 1,
    "En kötü düşüş (TL)": (eq / eq.cummax() - 1).min(),
})
print(summary.to_string(formatters={"Getiri TL": "{:+.1%}".format, "Getiri USD": "{:+.1%}".format,
                                    "En kötü düşüş (TL)": "{:.1%}".format, "Yıl sonu (TL)": "{:,.0f}".format}))

# Son algoritmanın işlem günlüğü
r3 = runs["v3"]
chg = r3[["bist", "usd", "try"]].diff().abs().sum(axis=1) > 0
chg.iloc[0] = True
log = r3.loc[chg, ["bist", "try", "usd"]].copy()
log["BIST endeks (TL)"] = df["xu100_try"].reindex(log.index).round(0)
print("\n--- Son algoritmanın pozisyon değişiklikleri (uygulandığı gün) ---")
print((log[["bist", "try", "usd"]] * 100).astype(int).astype(str).add("%").join(log["BIST endeks (TL)"]).to_string())
print(f"\nKur stresi tetiklenen gün sayısı 2025: {int(r3['stress'].sum())}")

# Mart 2025 şoku yakın plan
print("\n--- 17-28 Mart 2025 ---")
m = pd.DataFrame({"BIST TL": df["xu100_try"], "USDTRY": df["usdtry"]}).loc["2025-03-17":"2025-03-28"]
m["BIST ağırlığı"] = r3["bist"]; m["Son algoritma (TL)"] = eq[names["v3"]]; m["BIST al-tut (TL)"] = eq["BIST 100 al-tut"]
print(m.round(2).to_string())

monthly = eq.resample("ME").last()
os.makedirs("results", exist_ok=True)
monthly.round(0).to_csv("results/sim_2025_aylik.csv")
out = {"summary": summary.reset_index().rename(columns={"index": "Strateji"}).to_dict(orient="records"),
       "daily": {"date": [d.strftime("%Y-%m-%d") for d in eq.index], **{c: [round(float(x), 0) for x in eq[c]] for c in eq.columns}},
       "weights_v3": {"date": [d.strftime("%Y-%m-%d") for d in r3.index], "bist": r3["bist"].tolist(), "usd": r3["usd"].tolist(), "try": r3["try"].tolist()}}
json.dump(out, open("results/sim_2025.json", "w"), ensure_ascii=False, default=float)
