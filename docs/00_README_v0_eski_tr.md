# BIST 100 Dolar Bazlı Trend Filtresi
AD 49F — Data and Decisions, Fall 2026 · Term Project · Grup 16

**Fikir:** BIST 100 dolar bazında 200 günlük ortalamasının altındaysa piyasadan çık ve dolarda bekle.
Strateji en iyi hisseyi bulmaya değil, **ne zaman Türk hisse piyasasında olunmaması gerektiğini** bulmaya çalışıyor.

## Klasör yapısı
```
docs/01_strateji_spec.md   Milestone 1 — fikir, logic, tahminler, başarı tanımı
src/pipeline.py            Milestone 2 — veri indirme, temizleme, kontroller
src/backtest.py            Milestone 2+3 — sinyal, pozisyon, maliyet, metrikler
src/run_all.py             Final — ana sonuç, robustness, kriz analizi, grafikler
tests/test_sanity.py       Elle hesaplanan örneklerle kod doğrulama
data/raw/                  Ham veri (yfinance)
results/                   Tablolar, grafikler, results.json
```

## Çalıştırma
```
pip install yfinance pandas numpy matplotlib
python tests/test_sanity.py     # önce kodu doğrula
python src/pipeline.py          # veriyi indir/temizle
python src/run_all.py           # tüm analiz
```
Bütün işlemler simülasyondur (paper trading). Bu çalışma yatırım tavsiyesi değildir.
