# Git iş akışı

## Depoyu ilk kez oluşturma
GitHub'da boş bir depo aç (README / .gitignore / lisans EKLEME), sonra proje klasöründe:

```bash
git init
git branch -M main
git remote add origin https://github.com/KULLANICI_ADIN/eclat-movie-recommender.git
```

## Önerilen commit geçmişi
Tek commit yerine mantıksal adımlarla ilerle; geçmiş, projenin nasıl geliştiğini gösterir.
Commit mesajı biçimi: `tür(kapsam): kısa açıklama` (feat, fix, docs, test, chore, ci).

```bash
git add .gitignore LICENSE requirements.txt .vscode data/.gitkeep models/.gitkeep reports
git commit -m "chore: proje iskeleti, lisans, bağımlılıklar"

git add src/__init__.py src/config.py src/utils.py src/data.py src/synthetic.py
git commit -m "feat(data): MovieLens indirme/yükleme ve sentetik test verisi"

git add src/eda.py
git commit -m "feat(eda): özet istatistikler, grafikler ve otomatik gözlemler"

git add src/preprocessing.py tests/__init__.py tests/test_preprocessing.py
git commit -m "feat(preprocessing): temizleme, beğeni dönüşümü, sızıntısız kullanıcı bölmesi"

git add src/eclat.py src/apriori.py tests/test_eclat.py
git commit -m "feat(model): Eclat (bitset), Apriori ve kural metrikleri"

git add src/recommend.py tests/test_recommend.py
git commit -m "feat(recommend): kural tabanlı öneri ve popülerlik baseline"

git add src/evaluate.py src/tuning.py src/report.py src/benchmark.py tests/test_evaluate.py
git commit -m "feat(evaluation): metrikler, hiperparametre araması, rapor ve benchmark"

git add src/pipeline.py main.py tests/test_pipeline.py
git commit -m "feat(pipeline): uçtan uca akış ve komut satırı arayüzü"

git add .github
git commit -m "ci: GitHub Actions ile test ve duman testi"

# Gerçek veriyle python main.py run çalıştırdıktan sonra:
git add reports README.md docs
git commit -m "docs: gerçek veri sonuçları ve README"

git push -u origin main
```

## Sonraki değişiklikler için
```bash
git checkout -b feat/streamlit-arayuz     # her özellik ayrı dal
# ... çalış, commit et ...
git push -u origin feat/streamlit-arayuz  # GitHub'da Pull Request aç
```

## Push sırasında kimlik doğrulama
GitHub şifre kabul etmez: kişisel erişim token'ı (Settings > Developer settings >
Personal access tokens) veya SSH anahtarı kullan.
