# Sonuçlar ve Metrik Yorumları

## 1. Veri hazırlama özeti

- Ham puan: 100,836 → temizlik sonrası 100,836 (eksik: 0, tekrar: 0, aralık dışı: 0, katalog dışı: 0)
- Seyrek film filtresi: 10,562 puan çıkarıldı
- Beğeni eşiği: puan ≥ 4.0 → 602 kullanıcı, 3399 film; sepet boyutu medyan 39, ort. 74.3
- Kullanıcı bazlı bölme: eğitim 421, doğrulama 90, test 91 (modelin test kullanıcılarını hiç görmediği garanti edilir)

## 2. Hiperparametre araması (doğrulama kümesi)

Izgara: min_support ∈ [0.05, 0.07, 0.1, 0.15], min_confidence ∈ [0.4, 0.5, 0.6, 0.7], max_len=3. Seçim ölçütü NDCG@10.

| min_support | min_confidence | n_rules | mining_sec | precision@10 | recall@10 | hit_rate@10 | ndcg@10 | user_coverage | item_coverage |
|---|---|---|---|---|---|---|---|---|---|
| 0.050 | 0.400 | 28604 | 0.226 | 0.149 | 0.148 | 0.744 | 0.217 | 0.989 | 0.020 |
| 0.050 | 0.500 | 23520 | 0.226 | 0.148 | 0.149 | 0.733 | 0.216 | 0.989 | 0.019 |
| 0.050 | 0.600 | 16959 | 0.226 | 0.144 | 0.143 | 0.733 | 0.213 | 0.989 | 0.019 |
| 0.050 | 0.700 | 10019 | 0.226 | 0.143 | 0.132 | 0.744 | 0.210 | 0.989 | 0.017 |
| 0.070 | 0.600 | 4461 | 0.061 | 0.142 | 0.134 | 0.700 | 0.199 | 0.989 | 0.014 |
| 0.070 | 0.500 | 6156 | 0.061 | 0.139 | 0.129 | 0.678 | 0.197 | 0.989 | 0.014 |
| 0.100 | 0.500 | 1012 | 0.016 | 0.134 | 0.129 | 0.644 | 0.197 | 0.967 | 0.011 |
| 0.070 | 0.700 | 2675 | 0.061 | 0.134 | 0.118 | 0.678 | 0.196 | 0.967 | 0.014 |
| 0.070 | 0.400 | 7400 | 0.061 | 0.136 | 0.124 | 0.656 | 0.196 | 0.989 | 0.015 |
| 0.100 | 0.400 | 1216 | 0.016 | 0.134 | 0.130 | 0.656 | 0.196 | 0.967 | 0.012 |

**Seçilen:** min_support=0.05, min_confidence=0.4 (28604 kural).

> ⚠ En iyi min_support ızgaranın kenarında; daha geniş bir aralık denenmeli (EvalConfig.support_grid).
> ⚠ En iyi min_confidence ızgaranın kenarında; daha geniş bir aralık denenmeli (EvalConfig.confidence_grid).

## 3. Test sonuçları (eğitim+doğrulama ile yeniden eğitilmiş model)

| Model | precision@10 | recall@10 | hit_rate@10 | ndcg@10 | user_coverage | item_coverage |
|---|---|---|---|---|---|---|
| Popülerlik (baseline) | 0.125 | 0.103 | 0.593 | 0.158 | 1.000 | 0.009 |
| Eclat kuralları | 0.149 | 0.134 | 0.637 | 0.202 | 0.989 | 0.018 |
| Eclat + popülerlik (hibrit) | 0.149 | 0.134 | 0.637 | 0.202 | 1.000 | 0.018 |

### Yorum (otomatik)

- Saf Eclat kuralları NDCG@10 bakımından popülerlik baseline'ının üstünde (0.202 vs 0.158, oran 1.28).
- Eclat'ın kullanıcı kapsaması %98.9: kullanıcıların %1.1'i için hiçbir kural tetiklenmedi (soğuk başlangıç). Hibrit model bu kullanıcıları popülerlikle tamamlar.
- Katalog kapsaması: Eclat %1.8, popülerlik %0.9. Kurallar kişiselleştirme sayesinde daha çeşitli film öneriyor.
- 27800 kuralın medyan lift'i 2.48 (en yüksek 9.12). Lift > 1 olduğu için bu ilişkiler popülerlikten bağımsız bir birliktelik taşır; ancak düşük destekli, yüksek lift'li kurallar az kişiye dayandığından temkinle yorumlanmalıdır.

> Not: Bu otomatik yorumların yanına kendi değerlendirmeni ekle (hangi model neden iyi/kötü, hangi eşik neden seçildi).

## 4. En güçlü kurallar (lift'e göre)

| Öncül (A) | Sonuç (B) | Destek | Güven | Lift | Leverage | Conviction |
|---|---|---|---|---|---|---|
| Spider-Man 2 (2004) | Spider-Man (2002) | 0.051 | 0.839 | 9.119 | 0.045 | 5.630 |
| Spider-Man (2002) | Spider-Man 2 (2004) | 0.051 | 0.553 | 9.119 | 0.045 | 2.102 |
| Harry Potter and the Chamber of Secrets (2002) | Harry Potter and the Sorcerer's Stone (a.k.a. Harry Potter and the Philosopher's Stone) (2001) | 0.055 | 0.737 | 8.965 | 0.049 | 3.488 |
| Harry Potter and the Sorcerer's Stone (a.k.a. Harry Potter and the Philosopher's Stone) (2001) | Harry Potter and the Chamber of Secrets (2002) | 0.055 | 0.667 | 8.965 | 0.049 | 2.777 |
| Star Wars: Episode VI - Return of the Jedi (1983) + Kill Bill: Vol. 1 (2003) | Kill Bill: Vol. 2 (2004) | 0.055 | 0.933 | 8.084 | 0.048 | 13.268 |
| Harry Potter and the Chamber of Secrets (2002) | Harry Potter and the Prisoner of Azkaban (2004) | 0.055 | 0.737 | 8.011 | 0.048 | 3.450 |
| Harry Potter and the Prisoner of Azkaban (2004) | Harry Potter and the Chamber of Secrets (2002) | 0.055 | 0.596 | 8.011 | 0.048 | 2.290 |
| Star Wars: Episode V - The Empire Strikes Back (1980) + Kill Bill: Vol. 1 (2003) | Kill Bill: Vol. 2 (2004) | 0.061 | 0.912 | 7.897 | 0.053 | 10.025 |
| Star Wars: Episode IV - A New Hope (1977) + Kill Bill: Vol. 1 (2003) | Kill Bill: Vol. 2 (2004) | 0.057 | 0.906 | 7.849 | 0.050 | 9.435 |
| Memento (2000) + Kill Bill: Vol. 1 (2003) | Kill Bill: Vol. 2 (2004) | 0.068 | 0.897 | 7.773 | 0.060 | 8.624 |
| Kill Bill: Vol. 1 (2003) + Incredibles, The (2004) | Kill Bill: Vol. 2 (2004) | 0.051 | 0.897 | 7.765 | 0.044 | 8.551 |
| Ocean's Eleven (2001) + Kill Bill: Vol. 1 (2003) | Kill Bill: Vol. 2 (2004) | 0.051 | 0.897 | 7.765 | 0.044 | 8.551 |
| Alien (1979) + Kill Bill: Vol. 1 (2003) | Kill Bill: Vol. 2 (2004) | 0.051 | 0.897 | 7.765 | 0.044 | 8.551 |
| Donnie Darko (2001) + Kill Bill: Vol. 1 (2003) | Kill Bill: Vol. 2 (2004) | 0.055 | 0.875 | 7.578 | 0.048 | 7.076 |
| Kill Bill: Vol. 1 (2003) + Lord of the Rings: The Return of the King, The (2003) | Kill Bill: Vol. 2 (2004) | 0.068 | 0.854 | 7.394 | 0.059 | 6.044 |

### Örnek kural yorumları

- **Spider-Man 2 (2004)** beğenenlerin **Spider-Man (2002)** beğenme olasılığı %84; bu, rastgele bir kullanıcıya göre 9.12 kat fazla (destek %5.1).
- **Spider-Man (2002)** beğenenlerin **Spider-Man 2 (2004)** beğenme olasılığı %55; bu, rastgele bir kullanıcıya göre 9.12 kat fazla (destek %5.1).
- **Harry Potter and the Chamber of Secrets (2002)** beğenenlerin **Harry Potter and the Sorcerer's Stone (a.k.a. Harry Potter and the Philosopher's Stone) (2001)** beğenme olasılığı %74; bu, rastgele bir kullanıcıya göre 8.96 kat fazla (destek %5.5).
- **Harry Potter and the Sorcerer's Stone (a.k.a. Harry Potter and the Philosopher's Stone) (2001)** beğenenlerin **Harry Potter and the Chamber of Secrets (2002)** beğenme olasılığı %67; bu, rastgele bir kullanıcıya göre 8.96 kat fazla (destek %5.5).
- **Star Wars: Episode VI - Return of the Jedi (1983) + Kill Bill: Vol. 1 (2003)** beğenenlerin **Kill Bill: Vol. 2 (2004)** beğenme olasılığı %93; bu, rastgele bir kullanıcıya göre 8.08 kat fazla (destek %5.5).

## 5. Metrik rehberi

| Metrik | Ne ölçer? | Nasıl okunur? |
|---|---|---|
| Destek (support) | Kuralın geçtiği kullanıcı oranı P(A ∪ B) | Düşükse kural az kişiyi kapsar, rastlantı olabilir |
| Güven (confidence) | A'yı beğenenlerin B'yi de beğenme olasılığı P(B\|A) | Yüksek olması tek başına yetmez; B zaten popülerse güven şişer |
| Lift | Güven / P(B) | 1: bağımsız, >1: pozitif ilişki, <1: negatif ilişki. Popülerlik etkisini arındırır |
| Leverage | P(A ∪ B) − P(A)P(B) | 0'dan ne kadar büyükse beklenenin üstünde birliktelik var |
| Conviction | (1 − P(B)) / (1 − güven) | 1: bağımsız; büyüdükçe kural "yanlış çıkma" ihtimali azalır |
| Precision@k | Önerilen k filmin kaçı gizli beğenilerden | Öneri listesinin isabeti |
| Recall@k | Gizli beğenilerin kaçı ilk k içinde bulundu | Kapsama; k küçükken doğası gereği düşüktür |
| Hit rate@k | En az bir isabet alan kullanıcı oranı | "Hiç mi doğru önermedi?" sorusunun cevabı |
| NDCG@k | Sıra duyarlı kalite (üst sıradaki isabet daha değerli) | 1'e yaklaştıkça iyi |
| User coverage | Öneri alabilen kullanıcı oranı | Kural tabanlı sistemde soğuk başlangıç göstergesi |
| Item coverage | Önerilen farklı film / katalog | Düşükse sistem hep aynı popüler filmleri öneriyor |
