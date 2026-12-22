"""
VERİ PIPELINE'I  (Milestone 2)

Ne yapar?
  1) Ham veriyi okur (data/raw/bist_usdtry.csv). Dosya yoksa yfinance ile indirir.
  2) Temizler ve kontrol eder (sanity check'ler).
  3) BIST 100'ü dolara çevirir: XU100_USD = XU100 / USDTRY.
  4) Sonucu data/clean.csv olarak kaydeder.

Çalıştır:  python src/pipeline.py
"""
import os
import sys
import pandas as pd

RAW = "data/raw/bist_usdtry.csv"
CLEAN = "data/clean.csv"
START, END = "2004-01-01", "2025-12-31"
BIST, FX = "XU100.IS", "USDTRY=X"


def download():
    import yfinance as yf
    x = yf.download([BIST, FX], start=START, end=END, auto_adjust=True, progress=False)["Close"]
    os.makedirs(os.path.dirname(RAW), exist_ok=True)
    x.to_csv(RAW)


def fix_redenomination(s: pd.Series) -> pd.Series:
    """
    BIST 100 endeksi 27 Temmuz 2020'de 100'e bölündü (sondan iki sıfır atıldı).
    Bazı veri kaynaklarında bu, tek günde ~%99'luk sahte bir 'çöküş' olarak görünür.
    Böyle bir sıçrama varsa, öncesindeki değerleri 100'e bölerek seriyi birleştiririz.
    """
    r = s.pct_change()
    jumps = r[r < -0.90]
    for d in jumps.index:
        print(f"  ! {d.date()} günü %{r[d]*100:.1f} sıçrama bulundu -> öncesi 100'e bölündü "
              f"(2020 sıfır atma)")
        s.loc[s.index < d] = s.loc[s.index < d] / 100
    return s


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    raw = raw.rename(columns={BIST: "xu100_try", FX: "usdtry"})
    raw.index = pd.to_datetime(raw.index)
    raw = raw.sort_index()
    raw = raw[~raw.index.duplicated()]

    # Döviz hafta sonu ve BIST tatillerinde de işlem görür.
    # Sadece BIST'in açık olduğu günleri tutarız; o gün kur yoksa bir önceki kuru kullanırız.
    raw["usdtry"] = raw["usdtry"].ffill()
    df = raw.dropna(subset=["xu100_try"]).dropna(subset=["usdtry"]).copy()

    # Kontrol 1: pozitif fiyatlar
    assert (df[["xu100_try", "usdtry"]] > 0).all().all(), "Sıfır/negatif fiyat var!"

    # Kontrol 2: 2020 sıfır atma düzeltmesi
    df["xu100_try"] = fix_redenomination(df["xu100_try"].copy())

    # Kontrol 3: kurda saçma sıçrama var mı? (veri hatası avı)
    fx_r = df["usdtry"].pct_change().abs()
    print(f"  Kurda en büyük günlük hareket: %{fx_r.max()*100:.1f} ({fx_r.idxmax().date()})"
          f"  <- 2018 Ağustos / 2021 Aralık civarı olmalı")
    bist_r = df["xu100_try"].pct_change().abs()
    print(f"  BIST'te en büyük günlük hareket: %{bist_r.max()*100:.1f} ({bist_r.idxmax().date()})")

    # Dolar bazında endeks: 1 TL'lik endeksin kaç dolar ettiği
    df["xu100_usd"] = df["xu100_try"] / df["usdtry"]
    return df[["xu100_try", "usdtry", "xu100_usd"]]


if __name__ == "__main__":
    if not os.path.exists(RAW):
        print("Ham veri yok, yfinance ile indiriliyor...")
        download()
    raw = pd.read_csv(RAW, index_col=0, parse_dates=True)
    print(f"Ham veri: {raw.shape[0]} satır, sütunlar: {list(raw.columns)}")
    df = clean(raw)
    df.to_csv(CLEAN)
    print(f"Temiz veri: {len(df)} işlem günü, {df.index[0].date()} -> {df.index[-1].date()}")
    print(f"Kaydedildi -> {CLEAN}")
