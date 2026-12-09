# Eclat ile Film Öneri Sistemi

![CI](https://github.com/KULLANICI_ADIN/eclat-movie-recommender/actions/workflows/ci.yml/badge.svg)

MovieLens verisinde **Eclat** algoritmasıyla birliktelik kuralları çıkarıp
"X ve Y filmlerini beğenenler Z'yi de beğeniyor" tarzı öneriler üreten, kullanıcı
bazlı hold-out ile değerlendirilen bir veri madenciliği projesi.

## Gereksinimlerin karşılandığı yerler

| # | Gereksinim | Nerede? |
|---|---|---|
| 1 | **EDA** | `src/eda.py` → `reports/eda_summary.md`, `reports/figures/` |
| 2 | **Veri seti ve ön işleme** | `src/data.py`, `src/preprocessing.py` |
| 3 | **Model eğitimi ve doğru uygulama** | `src/eclat.py`, `src/recommend.py`, `src/tuning.py`, `src/pipeline.py` |
| 4 | **Model değerlendirme ve metrik yorumlama** | `src/evaluate.py`, `src/report.py` → `reports/results.md` |
| 5 | **GitHub teslimi ve kod düzeni** | `.github/workflows/ci.yml`, `tests/`, `docs/git_workflow.md`, bu README |

## Problem tanımı
Bir kullanıcının beğendiği filmler bilindiğinde, henüz görmediği hangi filmleri
beğenebileceği tahmin edilir. Her kullanıcı bir **işlem (sepet)**, beğendiği filmler
**öğeler** kabul edilir; sık birlikte beğenilen film kümelerinden kurallar çıkarılır.

## Veri seti
[MovieLens `ml-latest-small`](https://grouplens.org/datasets/movielens/latest/):
~100 bin puan, ~600 kullanıcı, ~9 bin film (`ratings.csv`, `movies.csv`).
İlk çalıştırmada otomatik indirilir (`data/` altına, repoya girmez).

## Yöntem

```
ham puanlar ─► temizleme ─► seyrek film filtresi ─► beğeni sepetleri (puan ≥ 4)
                                                        │
                                  kullanıcı bazlı bölme ▼  (sızıntı yok)
                         eğitim %70 │ doğrulama %15 │ test %15
                              │            │             │
                       kural çıkarma   ayar (ızgara)   tek seferlik
                       (Eclat)         NDCG@10 ile     nihai test
                                       seçim
```

### 1) EDA
Puan dağılımı, kullanıcı/film başına puan (uzun kuyruk), tür dağılımı ve ortalama puanlar,
sepet boyutu, zaman içindeki puan sayısı, eksik/tekrar kontrolleri. Her çalıştırmada veriye
bağlı **otomatik gözlemler** üretilir (seyreklik, popülerlik yoğunlaşması vb.).

### 2) Ön işleme
- Eksik değer, tekrar eden (kullanıcı, film) çifti (son puan geçerli), aralık dışı puan ve katalog dışı film temizliği
- Çok az puanlanan filmlerin (< 5) çıkarılması
- **İkili dönüşüm:** puan ≥ 4.0 → "beğeni"; az beğenisi olan kullanıcılar (< 5) çıkarılır
- **Kullanıcı bazlı bölme** (seed sabit, tekrarlanabilir): eğitim / doğrulama / test

### 3) Model eğitimi ve doğru uygulama
- **Eclat** dikey formatta, bitset (tamsayı bitmask) kesişimiyle çalışır; `max_len=3`
- Kurallar: `A → c` (tek öğeli sonuç); destek, güven, lift, leverage, conviction hesaplanır; `lift ≤ 1` kurallar elenir
- **Öneri skoru:** öncülü kullanıcının beğenilerinde bulunan kuralların `güven × lift` toplamı
- **Baseline:** popülerlik; **hibrit:** kural tetiklenmezse popülerlikle tamamlama
- **Sızıntı önlemi:** kurallar yalnızca eğitim kullanıcılarından çıkar; ayar doğrulama kümesinde yapılır; test kümesine sadece nihai modelle bir kez bakılır
- **Doğruluk güvencesi:** Eclat çıktısı kaba kuvvet ve Apriori ile testlerde karşılaştırılır
- Hiperparametre ızgarası: `min_support × min_confidence` (`src/config.py`)

### 4) Değerlendirme
Her val/test kullanıcısının beğenilerinin %20'si gizlenir; model kalanlardan 10 film önerir.
Metrikler: Precision@10, Recall@10, Hit rate@10, NDCG@10, kullanıcı kapsaması, film kapsaması.
Eclat, popülerlik baseline'ı ve hibrit model karşılaştırılır. Metriklerin nasıl
okunacağı `reports/results.md` içindeki **Metrik rehberi** bölümünde anlatılır.

## Kurulum ve çalıştırma
Python 3.10+ gerekir.

```bash
python -m venv .venv
.venv\Scripts\activate           # Windows   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt

python main.py run               # tüm akış: EDA → ön işleme → ayar → test → rapor
python main.py eda               # yalnızca EDA
python main.py benchmark         # Eclat vs Apriori (doğruluk + süre)
python main.py recommend "Matrix, The" "Toy Story" --top 10
```

İnternet yoksa ya da hızlı deneme için: `python main.py run --synthetic`
(çıktılar `demo_output/` klasörüne gider, gerçek sonuçlara karışmaz).

Testler:
```bash
python -m unittest discover -s tests -t . -v
```

### VS Code ile
1. **File > Open Folder** ile klasörü aç, önerilen eklentileri (Python, Debugpy, GitLens) kur.
2. `Ctrl+Shift+P` → *Python: Select Interpreter* → `.venv` seç.
3. **Run and Debug** (Ctrl+Shift+D) panelinden hazır yapılandırmaları çalıştır; testler **Testing** panelinde görünür.

## Çıktılar
| Dosya | İçerik |
|---|---|
| `reports/eda_summary.md`, `reports/figures/` | EDA özeti, gözlemler, grafikler |
| `reports/tuning_results.csv` | Izgara arama sonuçları (doğrulama) |
| `reports/test_metrics.csv` | Test metrikleri (3 model) |
| `reports/results.md` | Yorumlu sonuç raporu |
| `reports/rules_top500.csv` | En güçlü 500 kural (film adlarıyla) |
| `reports/benchmark.csv`, `figures/08_*.png` | Eclat/Apriori kıyası |
| `models/eclat_model.pkl` | Eğitilmiş model (repoya girmez) |

## Sonuçlar (gerçek veri)
> **TODO:** `python main.py run` çalıştırdıktan sonra `reports/results.md` içindeki
> test tablosunu ve kendi yorumunu buraya ekle.

| Model | Precision@10 | Recall@10 | Hit rate@10 | NDCG@10 | Kullanıcı kapsaması |
|---|---|---|---|---|---|
| Popülerlik | | | | | |
| Eclat | | | | | |
| Eclat + popülerlik | | | | | |

## Kod düzeni
```
main.py                 komut satırı arayüzü
src/
  config.py             yollar, varsayılan ayarlar
  data.py               MovieLens indirme/okuma
  synthetic.py          çevrimdışı test verisi
  eda.py                keşifsel analiz + grafikler
  preprocessing.py      temizleme, ikili dönüşüm, bölme, hold-out
  eclat.py, apriori.py  frequent itemset algoritmaları + kural metrikleri
  recommend.py          Eclat öneri modeli, popülerlik baseline'ı
  evaluate.py           metrikler
  tuning.py             hiperparametre arama
  report.py             yorumlu sonuç raporu
  benchmark.py          Eclat vs Apriori
  pipeline.py           uçtan uca akış
tests/                  birim + uçtan uca testler
docs/git_workflow.md    commit planı ve GitHub iş akışı
.github/workflows/      CI (3 Python sürümünde test)
```

## Sınırlılıklar ve gelecek çalışmalar
- Beğeni zamanı dikkate alınmıyor (rastgele gizleme); zaman bazlı bölme daha gerçekçi olur
- Kural tabanlı sistemde soğuk başlangıç var; kuralı tetiklenmeyen kullanıcılar için hibrit gerekli
- Yalnızca `ml-latest-small`; `ml-25m` için bellek/süre yönetimi (düşük destek = çok kural) gerekir
- Olası eklemeler: dEclat (diffset), FP-Growth karşılaştırması, tür bilgisiyle zenginleştirme, Streamlit arayüzü

## Atıf
Veri: F. Maxwell Harper ve Joseph A. Konstan. 2015. *The MovieLens Datasets: History and Context.*
ACM Transactions on Interactive Intelligent Systems 5(4), Article 19. https://doi.org/10.1145/2827872

Lisans: MIT (`LICENSE` dosyasındaki adı kendi adınla değiştir).
