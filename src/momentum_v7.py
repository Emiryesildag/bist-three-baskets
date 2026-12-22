"""
v7 GÖRELİ MOMENTUM — üç sepet (hisse endeksi, dolar, yerel para piyasası)
Spec: docs/03_spec_v7_goreli_momentum.md  (sonuçlardan önce donduruldu)

Genel yazıldı: Türkiye ve Brezilya için aynı fonksiyon kullanılır.
  df  : 'idx_usd' (hisse endeksi, dolar bazında) ve 'fx' (yerel para / dolar) sütunları
  mm  : yerel para piyasası günlük getirisi (yerel para cinsinden)
"""
import numpy as np
import pandas as pd

LOOKBACK = 63
C_STOCK, C_FX = 0.001, 0.002


def run_v7(idx_usd: pd.Series, fx: pd.Series, mm_local: pd.Series, lag: int = 1) -> pd.DataFrame:
    fx_r = fx.pct_change()
    r = pd.DataFrame({
        "stock": idx_usd.pct_change(),
        "usd": 0.0,
        "mm": (1 + mm_local) / (1 + fx_r) - 1,          # yerel faizin dolar karşılığı
    }).dropna()
    # son 63 günlük toplam getiriler (dolar bazında; sıralama para biriminden bağımsız)
    mom = (1 + r).rolling(LOOKBACK).apply(np.prod, raw=True) - 1
    month = r.index.to_series().dt.to_period("M")
    month_end = (month != month.shift(-1)).values
    valid = mom.notna().all(axis=1)
    choice = pd.Series(np.nan, index=mom.index, dtype=object)
    choice[valid] = mom[valid].idxmax(axis=1)
    w = pd.get_dummies(choice).reindex(columns=["stock", "usd", "mm"], fill_value=0).astype(float)
    w[choice.isna()] = np.nan
    w.loc[~month_end] = np.nan
    w = w.ffill().shift(lag)                              # ay sonu kararı, ertesi gün uygulanır
    out = pd.concat([w, r.add_prefix("r_")], axis=1).dropna()
    cost = out["stock"].diff().abs().fillna(0) * C_STOCK + out["usd"].diff().abs().fillna(0) * C_FX
    out["ret_usd"] = (out["stock"] * out["r_stock"] + out["mm"] * out["r_mm"]) - cost
    fxr = fx_r.reindex(out.index).fillna(0)
    out["ret_local"] = (1 + out["ret_usd"]) * (1 + fxr) - 1
    out["bh_usd"] = out["r_stock"]
    out["bh_local"] = (1 + out["bh_usd"]) * (1 + fxr) - 1
    out = out.rename(columns={"stock": "bist", "mm": "try"})   # diğer kodla uyumlu isimler
    return out
