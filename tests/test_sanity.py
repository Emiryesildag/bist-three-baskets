"""
SANITY CHECK'LER: AI'ın yazdığı finans koduna körü körüne güvenmemek için
elle hesaplanabilen küçük örneklerle kodun doğru çalıştığını kontrol ederiz.

Çalıştır:  python tests/test_sanity.py
"""
import os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from backtest import run, metrics, make_position
from pipeline import fix_redenomination

idx = pd.bdate_range("2024-01-01", periods=6)
df = pd.DataFrame({"xu100_try": [100, 110, 99, 99, 120, 132.0],
                   "usdtry": [10, 10, 10, 11, 12, 12.0]}, index=idx)
df["xu100_usd"] = df["xu100_try"] / df["usdtry"]   # 10, 11, 9.9, 9, 10, 11

# 1) Look-ahead yok: pozisyon, sinyalden 1 gün sonra başlamalı
sig_today = (df["xu100_usd"] > df["xu100_usd"].rolling(2).mean()).astype(float)
pos = make_position(df, window=2, lag=1)
assert pos.iloc[2] == sig_today.iloc[1], "Pozisyon bir gün kaydırılmamış!"
print("OK  look-ahead: pozisyon = dünkü sinyal")

# 2) Elle hesap: window=2, cost=0.01
# usd fiyat: 10, 11, 9.9, 9, 10, 11
# MA2:        -, 10.5, 10.45, 9.45, 9.5, 10.5
# sinyal:     -, 1, 0, 0, 1, 1
# pozisyon:   -, -, 1, 0, 0, 1   (gün 3-6)
out = run(df, window=2, cost=0.01, lag=1)
assert list(out["pos"]) == [1, 0, 0, 1], list(out["pos"])
# gün3: pozisyon 1, getiri 9.9/11-1 = -0.10, ilk gün işlem sayılmaz (pos.diff NaN -> 0)
# gün4: pozisyondan çık, işlem maliyeti -0.01, getiri 0
# gün6: pozisyona gir, maliyet -0.01, getiri 11/10-1 = +0.10
exp = [9.9 / 11 - 1, -0.01, 0.0, 11 / 10 - 1 - 0.01]
assert np.allclose(out["strat_usd"].values, exp), (out["strat_usd"].values, exp)
print("OK  getiri ve maliyet elle hesapla aynı")

# 3) TL getirisi = (1+USD getirisi)*(1+kur getirisi)-1 -> buy&hold TL getirisi TL fiyattan da çıkmalı
bh_try_total = (1 + out["bh_try"]).prod() - 1
assert np.isclose(bh_try_total, 132 / 110 - 1), bh_try_total
print("OK  TL bazında buy&hold = TL fiyat oranı")

# 4) Metrikler: sabit %0 getirili seride drawdown 0; bilinen seride CAGR
m = metrics(pd.Series([0.10, -0.50, 0.20]))
assert np.isclose(m["MaxDrawdown"], -0.5), m
assert np.isclose(m["ToplamGetiri"], 1.1 * 0.5 * 1.2 - 1)
print("OK  max drawdown ve toplam getiri")

# 5) Sharpe yıllıklaştırma: günlük ortalama*252 / (günlük std*sqrt(252))
r = pd.Series(np.random.default_rng(0).normal(0.001, 0.01, 1000))
assert np.isclose(metrics(r)["Sharpe"], r.mean() / r.std() * np.sqrt(252))
print("OK  Sharpe yıllıklaştırma = sqrt(252) ile")

# 6) 2020 sıfır atma düzeltmesi
s = pd.Series([150000, 152000, 1530.0, 1540], index=pd.bdate_range("2020-07-23", periods=4))
f = fix_redenomination(s.copy())
assert np.allclose(f.values, [1500, 1520, 1530, 1540])
print("OK  2020 sıfır atma düzeltmesi")
print("\nTüm sanity check'ler geçti.")
