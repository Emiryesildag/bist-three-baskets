"""
ÖZELLEŞTİRİLMİŞ ALGORİTMA (Emir'in tasarımı) + ABLATION VERSİYONLARI

v0  Temel: dolar bazlı BIST > 200 gün ortalama -> %100 BIST, değilse %100 USD
v1  + Kademeli pozisyon: 100 ve 200 günlük ortalama -> %100 / %50 / %0 BIST, kalan USD
v2  + Kur stresi filtresi: stres varsa %0 BIST, %100 USD
v3  + Sığınak çıkış sebebine göre: stres -> USD, stres yoksa BIST dışı kısım TL para piyasası fonu
v4  + Haftalık karar: ağırlıklar sadece haftanın son işlem günü güncellenir
v5  + Faiz rejimi: TL taşıma getirisi (PPF faizi - 12 aylık kur artışı) > 10 puan ise BIST ağırlığı yarıya
v6  Akıllı sığınak (günlük): v2 + faiz rejimi; BIST dışı para, taşıma getirisi pozitifse PPF'de,
    negatifse veya kur stresi varsa dolarda bekler

Kur stresi: son 63 işlem günündeki (≈3 ay) kur artışı, önceki bir yılın 3 aylık ortalama
temposunu 8 puandan fazla aşıyorsa. (Yüksek enflasyonda istikrarlı kur artışı 'normal' sayılır.)

Maliyet: hisse tarafı (komisyon + slippage) BIST ağırlığındaki değişim başına %0.10,
TL<->USD çevirme makası USD ağırlığındaki değişim başına %0.20.
(v0'da BIST <-> USD geçişi toplam %0.30 eder, ilk versiyonla aynı.)
"""
import numpy as np
import pandas as pd

C_STOCK, C_FX = 0.001, 0.002
STRESS_LOOKBACK, STRESS_THRESHOLD = 63, 0.08


def fx_stress(df: pd.DataFrame, lookback=STRESS_LOOKBACK, threshold=STRESS_THRESHOLD) -> pd.Series:
    fx = df["usdtry"]
    recent = fx.pct_change(lookback)
    normal_pace = fx.pct_change(252).shift(lookback) * lookback / 252
    s = (recent - normal_pace) > threshold
    s[normal_pace.isna()] = False
    return s


CARRY_THRESHOLD = 0.10


def carry(df: pd.DataFrame, rate: pd.Series) -> pd.Series:
    """TL taşıma getirisi: PPF faizi (ücret sonrası) - son 12 ayda dolar/TL artışı."""
    return rate - df["usdtry"].pct_change(252)


def weights(df: pd.DataFrame, version: str, lag: int = 1, rate: pd.Series = None,
            carry_threshold: float = CARRY_THRESHOLD, stress_threshold: float = STRESS_THRESHOLD) -> pd.DataFrame:
    """Her gün kapanışta hedef ağırlıklar (bist, usd, try). lag gün sonra uygulanır."""
    p = df["xu100_usd"]
    ma100, ma200 = p.rolling(100).mean(), p.rolling(200).mean()
    above200 = (p > ma200).astype(float)
    score = ((p > ma100).astype(float) + above200) / 2          # 0, 0.5, 1
    stress = fx_stress(df, threshold=stress_threshold)

    if version == "v2w":
        version_core = "v2"
    else:
        version_core = version
    if version_core == "v0":
        bist = above200
    elif version_core == "v1":
        bist = score
    else:
        bist = score.where(~stress, 0.0)
    if version in ("v5", "v6"):
        high_carry = carry(df, rate) > carry_threshold
        bist = bist.where(~high_carry, bist * 0.5)
    w = pd.DataFrame({"bist": bist}, index=df.index)
    if version == "v6":
        tl_ok = (carry(df, rate) > 0) & ~stress
        w["usd"] = np.where(tl_ok, 0.0, 1 - w["bist"])
        w["try"] = 1 - w["bist"] - w["usd"]
    elif version in ("v3", "v4", "v5"):
        w["usd"] = np.where(stress, 1.0, 0.0)
        w["try"] = 1 - w["bist"] - w["usd"]
    else:
        w["usd"] = 1 - w["bist"]
        w["try"] = 0.0
    w.loc[ma200.isna()] = np.nan
    w["stress"] = stress.astype(float)
    if version in ("v4", "v5", "v2w"):
        week = df.index.to_series().dt.to_period("W")
        last_of_week = week != week.shift(-1)
        w.loc[~last_of_week.values] = np.nan
        w = w.ffill()
        w.loc[ma200.isna()] = np.nan
    return w.shift(lag)


def run_v2(df: pd.DataFrame, version: str, ppf: pd.Series = None, lag: int = 1, rate: pd.Series = None,
           **kw) -> pd.DataFrame:
    w = weights(df, version, lag, rate=rate, **kw)
    out = w.copy()
    out["bist_usd_ret"] = df["xu100_usd"].pct_change()
    fx_r = df["usdtry"].pct_change()
    if version in ("v3", "v4", "v5", "v6"):
        out["ppf_try"] = ppf
        out["ppf_usd"] = (1 + ppf) / (1 + fx_r) - 1            # TL faizinin dolar karşılığı
    else:
        out["ppf_usd"] = 0.0
    out = out.dropna(subset=["bist", "bist_usd_ret", "ppf_usd"])
    cost = out["bist"].diff().abs().fillna(0) * C_STOCK + out["usd"].diff().abs().fillna(0) * C_FX
    out["cost"] = cost
    out["ret_usd"] = (out["bist"] * out["bist_usd_ret"] + out["try"] * out["ppf_usd"]) - cost
    fx_r = fx_r.reindex(out.index).fillna(0)
    out["ret_try"] = (1 + out["ret_usd"]) * (1 + fx_r) - 1
    out["bh_usd"] = out["bist_usd_ret"]
    out["bh_try"] = (1 + out["bh_usd"]) * (1 + fx_r) - 1
    return out
