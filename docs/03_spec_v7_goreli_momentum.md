# Spec — v7 Göreli Momentum (Üç Sepet)
*Sonuçlar görülmeden önce yazıldı ve donduruldu: 22.12.2026, 11:45*

## Fikir
Türk yatırımcısının üç sepeti var: **BIST 100, dolar, TL para piyasası fonu (PPF).**
Her ay sonu, son 3 ayda en çok kazandıran sepete geç.

## Kural
1. Her ayın son işlem günü kapanışında üç sepetin son 63 işlem günlük (≈3 ay) getirisini hesapla.
2. Getirisi en yüksek sepete %100 geç. Yeni ağırlık bir sonraki işlem gününden itibaren uygulanır.
3. Maliyet: BIST ağırlığındaki değişim başına %0.10, dolar ağırlığındaki değişim başına %0.20 (TL↔USD makası).
4. Başka parametre yok. Kur stresi ya da faiz rejimi filtresi eklenmez.

Sıralama para biriminden bağımsızdır: aynı kur dönüşümü üç sepete de uygulandığı için
dolar ve TL bazındaki sıralama aynıdır.

## Neden çalışmalı?
- Varlıklar arası momentum: 3–12 ay ölçeğinde kazanan varlığın bir süre daha kazanmaya
  devam etme eğilimi literatürde birçok piyasada gözlenmiştir.
- Türkiye'ye özgü yorum: "BIST'e ancak son 3 ayda hem doları hem TL faizini yendiyse gir."
  Kur krizinde dolar öne geçer, yüksek reel faiz döneminde PPF öne geçer, enflasyon rallisinde BIST öne geçer.

## Bilinen risk (Emir'in eleştirisi)
Kural son dönemde kötü gideni satıp iyi gideni alır. Trend dönüş noktalarında bu, "zirvede alıp
dipte satmak" demektir (momentum crash). Ayrıca aylık karar ani şoklarda geç kalabilir.

## Test planı ve dürüstlük
- Türkiye 2005–2025 sonuçları **geliştirme analizi** olarak etiketlenir. Bu kural, 2016–2025
  dönemi daha önceki versiyonlarda görüldükten sonra tasarlandı.
- **Son test:** Aynı kural, hiçbir parametre değiştirilmeden Brezilya'da (Bovespa, BRL cinsinden;
  dolar; Selic faizi) bir kez çalıştırılır. Sonuç ne çıkarsa çıksın raporlanır.
- Değerlendirme: getiri, Sharpe, maksimum düşüş, işlem sıklığı — benchmark BIST al-tut.
