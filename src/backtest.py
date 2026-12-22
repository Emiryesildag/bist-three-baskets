"""
STRATEJİ + BACKTEST + MALİYET + METRİKLER  (Milestone 2 ve 3)

Kural (spec'teki gibi):
  BIST 100'ün DOLAR bazındaki değeri son N günün ortalamasının üstündeyse -> BIST 100'de kal.
  Altındaysa -> BIST'ten çık, parayı DOLARDA tut.

Bütün getiriler dolar bazında hesaplanır. TL bazındaki sonuç, dolar servetinin kurla
çarpılmasından gelir (aynı yatırımcı, iki farklı para birimiyle ölçülüyor).
"""
import numpy as np
import pandas as pd

TRADING_DAYS = 252


def make_position(df: pd.DataFrame, window: int = 200, basis: str = "usd", lag: int = 1) -> pd.Series:
    """
    signal_t   = 1 eğer fiyat_t > ortalama_t (bilgi t günü kapanışında oluşur)
    position_t = signal_{t-lag}

    lag=1: sinyali gördüğün kapanışta işlem yaptığını varsayar (t+1 günün getirisini alırsın).
    lag=2: bir gün daha geç işlem (daha muhafazakâr, robustness testi).
    lag=0 OLMAZ: o zaman bugünün getirisini bugünün kapanışını bilerek almış olursun (look-ahead).
    """
    assert lag >= 1, "lag=0 look-ahead bias demek!"
    price = df["xu100_usd"] if basis == "usd" else df["xu100_try"]
    ma = price.rolling(window).mean()
    signal = (price > ma).astype(float)
    signal[ma.isna()] = np.nan          # ortalama oluşmadan sinyal yok
    return signal.shift(lag)


def run(df: pd.DataFrame, window=200, cost=0.003, basis="usd", lag=1) -> pd.DataFrame:
    """Günlük getirileri döndürür. cost = pozisyon her değiştiğinde ödenen toplam oran
    (hisse komisyonu + TL/USD çevirme makası + slippage)."""
    out = pd.DataFrame(index=df.index)
    out["pos"] = make_position(df, window, basis, lag)
    out["bh_usd"] = df["xu100_usd"].pct_change()          # buy & hold, dolar bazında
    out = out.dropna()                                     # ortalama oluşana kadarki günler atılır
    out["trade"] = out["pos"].diff().abs().fillna(0)
    out["strat_gross_usd"] = out["pos"] * out["bh_usd"]    # nakit (dolar) getirisi = 0
    out["strat_usd"] = out["strat_gross_usd"] - out["trade"] * cost
    fx_r = df["usdtry"].pct_change().reindex(out.index).fillna(0)
    # TL bazında getiri: (1 + dolar getirisi) * (1 + kur getirisi) - 1
    for c in ["bh", "strat"]:
        out[f"{c}_try"] = (1 + out[f"{c}_usd"]) * (1 + fx_r) - 1
    return out


def metrics(ret: pd.Series, pos: pd.Series = None) -> dict:
    ret = ret.dropna()
    equity = (1 + ret).cumprod()
    years = len(ret) / TRADING_DAYS
    cagr = equity.iloc[-1] ** (1 / years) - 1
    vol = ret.std() * np.sqrt(TRADING_DAYS)
    sharpe = ret.mean() * TRADING_DAYS / vol if vol > 0 else np.nan   # risksiz faiz = 0 varsayımı
    dd = equity / equity.cummax() - 1
    m = {"CAGR": cagr, "Volatilite": vol, "Sharpe": sharpe, "MaxDrawdown": dd.min(),
         "ToplamGetiri": equity.iloc[-1] - 1}
    if pos is not None:
        pos = pos.reindex(ret.index)
        m["PiyasadaKalma"] = pos.mean()
        m["YillikIslem"] = pos.diff().abs().sum() / years
    return m


def summary(out: pd.DataFrame, ccy="usd") -> pd.DataFrame:
    return pd.DataFrame({
        "Buy & Hold": metrics(out[f"bh_{ccy}"]),
        "Strateji": metrics(out[f"strat_{ccy}"], out["pos"]),
    })
