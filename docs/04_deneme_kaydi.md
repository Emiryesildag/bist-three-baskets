# Deneme Kaydı (Trial Log)

Bu projede denenen her strateji ve ayar burada listelenir. Amaç, sonuçların kaç denemenin
arasından seçildiğini göstermektir (overfitting / data snooping riskini değerlendirmek için).

| # | Tarih | Ne denendi | Ayar sayısı | Hangi veride görüldü |
|---|---|---|---|---|
| 1 | 21.12 | v0 temel 200 gün (dolar bazlı sinyal, USD nakit) | 1 | 2005–2025 (IS + OOS) |
| 2 | 21.12 | v0 robustness: pencere 100–300 (5), maliyet %0–1 (5), sinyal TL/USD (2), gecikme 1/2 (2) | 14 | OOS |
| 3 | 22.12 | v1 kademeli, v2 kur stresi, v3 PPF sığınağı (2025 simülasyonu dahil) | 3 | 2025, sonra tümü |
| 4 | 22.12 | v4 haftalık karar, v5 faiz rejimi (spec önceden yazıldı) | 2 | tümü |
| 5 | 22.12 | v5 robustness: faiz eşiği (4), kur stresi eşiği (3), gecikme (2) — bazıları v5 ile aynı | 9 | tümü |
| 6 | 22.12 | v2 + haftalık (v2w) — karar kuralı belirsizliğini gidermek için | 1 | tümü |
| 7 | 22.12 | v6 akıllı sığınak (sonuçlar görüldükten sonra üretildi — keşif) | 1 | tümü |
| 8 | 22.12 | **v7 göreli momentum** (spec önceden yazıldı ve donduruldu) | 1 | tümü |
| | | **Türkiye toplamı** | **≈ 33** (bazıları tekrar) | |
| 9 | 22.12 | **v7 Brezilya — son test, tek sefer, parametre değiştirilmedi** | 1 | Brezilya 2006–2025 |
| 10 | 22.12 | Brezilya veri temizliği duyarlılığı (temizlemesiz) | 1 | Brezilya |
| 11 | 22.12 | v7 kontrolleri: temettü %2/%4, maliyet ×0/×2/×3, gecikme 2 gün — **strateji değişmedi** | 6 | Türkiye |

## Dürüstlük notları
- 2016–2025 (out-of-sample) dönemi v0 sonucundan itibaren görüldü. v1–v7 bu dönemi bilerek tasarlandı.
  Bu yüzden Türkiye sonuçları "geliştirme analizi" sayılır. Bağımsız son test Brezilya'dır.
- v7, Brezilya sonucu görüldükten sonra **donduruldu**. Bundan sonra yapılacak her değişiklik yeni araştırmadır.
- v6 hariç bütün fikirler spec dosyalarında (docs/01–03) sonuçlardan önce yazıldı. v6 sonradan üretildi
  ve raporda keşif bulgusu olarak etiketlendi.

## Ek (22.12, teslim öncesi inceleme)

- Brezilya ana sonucu artık **ham kur verisiyle** raporlanıyor (Sharpe 0.31 vs 0.25). Önceki sürümdeki merkezi
  medyan temizliği sonraki iki günün verisini kullandığı için yalnızca duyarlılık testi olarak tutuldu (Sharpe 0.32).
- Sadece geçmişe bakan (trailing) temizlik denendi ve reddedildi: 778 günü işaretliyor, yani gerçek kur hareketlerini siliyor.
- Kural değişmedi. Bu iki çalıştırma deneme sayısına "Brezilya: 1 ana test + 2 veri temizliği duyarlılığı" olarak eklendi.
