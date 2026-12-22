# Strateji Spec — BIST 100 Dolar Bazlı Trend Filtresi

*Bu sayfa kod yazılmadan ve sonuçlara bakılmadan önce yazıldı (spec before code).*

## Fikir
BIST 100'ün **dolar bazındaki** değeri son 200 işlem gününün ortalamasının üstündeyse BIST 100'de kal.
Altına inerse BIST'ten çık ve parayı **dolarda** tut.

## Neden çalışmalı? (logic)
1. **Türk yatırımcısının gerçek alternatifi dolardır.** TL bazında BIST, enflasyon yüzünden
   neredeyse hep yükseliyor görünür. Bu yüzden TL grafiğindeki trend yanıltıcıdır. Asıl soru
   şudur: "BIST'te durmak dolarda durmaktan iyi mi?" Bu yüzden sinyali dolar bazında kuruyoruz.
2. **Türkiye'deki büyük düşüşler aylara yayılır.** 2008, 2013 ve 2018 gibi dönemlerde hem
   endeks düşer hem TL değer kaybeder. Dolar bazında kayıp bu iki etkinin toplamıdır ve trend
   uzun süre aşağı gider. Trend filtresi bu dönemlerin büyük kısmında yatırımcıyı piyasa dışında tutar.
3. **Neye yatırım yapılmayacağı:** Strateji "en iyi hisse hangisi?" sorusuna cevap aramıyor.
   "Ne zaman Türk hisse piyasasında **olmamalıyım**?" sorusuna cevap arıyor.

## Önceden yazılan tahminler
- Getiri buy-and-hold'a yakın ya da biraz düşük olabilir. Asıl beklenti **daha küçük max
  drawdown** ve **daha yüksek Sharpe**.
- 2008, 2018 kur krizi gibi uzun düşüşlerde strateji daha az kaybetmeli.
- 2020 Mart gibi ani ve hızlı toparlanan çöküşlerde işe yaramayabilir. Filtre geç çıkar, geç girer.
- Yatay ve testere gibi giden piyasalarda yanlış sinyaller (whipsaw) ve maliyet strateji aleyhine çalışır.

## Veri
| Seri | Kaynak | Not |
|---|---|---|
| BIST 100 (XU100.IS) | Yahoo Finance / yfinance | 27.07.2020'deki sıfır atma (÷100) kontrol edilip düzeltilir |
| USD/TRY (USDTRY=X) | Yahoo Finance / yfinance | BIST'in açık olduğu günlere hizalanır |

Survivorship bias: Endeksin kendisi kullanıldığı için yok. Yatırım aracı olarak BIST 100 endeks
fonu ya da ETF'i varsayılıyor.

## Başarı tanımı ve benchmark
- **Benchmark:** BIST 100 buy-and-hold, dolar bazında.
- **Başarı:** Out-of-sample dönemde (2016–2025) ve maliyetler dahil, **Sharpe ≥ buy-and-hold** ve
  **max drawdown belirgin şekilde daha küçük**. Sadece daha yüksek getiri başarı sayılmaz.

## Test planı
- In-sample: veri başlangıcı → 2015. Out-of-sample: 2016–2025. Out-of-sample dönem ayar yapmak için kullanılmaz.
- Ana ayarlar (veri görülmeden sabitlendi): 200 gün, işlem başına %0.30 maliyet (hisse komisyonu,
  TL/USD makası ve slippage), sinyal dolar bazında, 1 gün gecikme.
- Robustness: pencere 100–300, maliyet %0–%1, sinyal TL bazında, 2 gün gecikme.
- Tüm denemeler sayılır ve raporda belirtilir.
