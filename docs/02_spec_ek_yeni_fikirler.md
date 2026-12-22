# Spec Eki — Yeni Fikirler (sonuçlar görülmeden önce yazıldı, 22.12.2026)

## Neden yeni fikir?
- İlk backtest'te temel stratejinin out-of-sample döneminde çöktüğü görüldü. Sebep whipsaw:
  2016–2025'te 65 girişin 54'ü 30 günden kısa sürdü. Aynı sorun in-sample'da da vardı
  (25 girişin 15'i kısa).
- 2025 simülasyonunda kademeli pozisyonun whipsaw'u çözmediği görüldü (44 pozisyon değişikliği).
  Ayrıca 2025'in en iyi alternatifi TL para piyasası fonuydu (%+42).

**Dürüstlük notu:** Bu fikirler out-of-sample ve 2025 görüldükten sonra üretildi. Bu yüzden karar
kuralı aşağıdaki gibi sabitlendi ve tüm denemeler raporda listelenir.

## v4 — Haftalık karar
- **Kural:** Hedef ağırlıklar sadece haftanın son işlem günü kapanışında güncellenir, hafta içinde değişmez.
  (Kur stresi dahil tüm sinyaller haftalık.)
- **Mantık:** Gerçek bir yatırımcı portföyünü her gün değiştirmez. Ortalama etrafındaki günlük
  gürültü haftalık bakışta büyük ölçüde kaybolur. Yeni parametre eklemez.
- **Tahmin:** İşlem sayısı belirgin düşer, Sharpe artar. Ani çöküşlerde en fazla birkaç gün geç kalınır.

## v5 — Faiz rejimi filtresi
- **Kural:** TL taşıma getirisi = PPF faizi − son 12 ayda dolar/TL artışı.
  Bu değer **10 puandan büyükse** BIST ağırlığı yarıya iner, boşalan kısım PPF'ye gider.
- **Mantık:** TL faizi kurun gerçekleşen temposunu açık farkla geçiyorsa yatırımcı risksiz şekilde
  dolar bazında yüksek getiri alıyordur. Hisse senedinin bu çıtayı geçmesi zorlaşır, riski azaltmak mantıklıdır.
  10 puan, "açık fark" için yuvarlak ve mantıklı bir eşik olarak seçildi, veriye bakılmadı.
- **Tahmin:** Yüksek reel faiz dönemlerinde (2024–2025 gibi) faydalı olmalı. 2005–2007 gibi hem faizin
  yüksek hem hisselerin çok güçlü olduğu dönemlerde getiriden kaybettirebilir.

## Karar kuralı (önceden sabitlendi)
1. Bir eklemeyi tutmak için ölçü **in-sample (2005–2015) dolar bazlı Sharpe**'tır.
   Sharpe artmıyorsa ekleme atılır.
2. Son seçilen versiyon out-of-sample'da **bir kez** raporlanır. Sonuç ne çıkarsa çıksın yazılır.
3. Bütün versiyonlar (v0–v5) ve bütün hassasiyet testleri tablo olarak raporda yer alır.
