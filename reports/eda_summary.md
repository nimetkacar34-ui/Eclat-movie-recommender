# Keşifsel Veri Analizi (EDA)

## Veri özeti

| Metrik | Değer |
|---|---|
| n_ratings | 100836 |
| n_users | 610 |
| n_movies_catalog | 9742 |
| n_movies_rated | 9724 |
| missing_values | 0 |
| duplicate_pairs | 0 |
| rating_min | 0.5 |
| rating_max | 5 |
| rating_mean | 3.502 |
| rating_median | 3.5 |
| rating_std | 1.043 |
| like_ratio | 0.4818 |
| ratings_per_user_min | 20 |
| ratings_per_user_median | 70.5 |
| ratings_per_user_max | 2698 |
| ratings_per_movie_median | 3 |
| movies_lt5_ratings | 6074 |
| top1pct_share | 0.1571 |
| sparsity | 0.983 |
| date_start | 1996-03-29 |
| date_end | 2018-09-24 |
| basket_size_median | 40 |
| basket_size_max | 1227 |

## Gözlemler

- Matris çok seyrek: kullanıcı-film hücrelerinin %98.3'i boş. Seyreklik arttıkça sık kümeler yalnızca popüler filmler arasında bulunabilir; bu yüzden minimum destek eşiği düşük (yüzde birkaç) tutulur.
- Puan ortalaması 3.50, medyan 3.5. Beğeni eşiği ≥ 4.0 için puanların %48.2'i 'beğeni' sayılır.
- Uzun kuyruk belirgin: en popüler %1 film tüm puanların %15.7'ini alıyor. Popülerlik baseline'ı bu yüzden güçlü bir rakiptir; lift gibi popülerlikten arındıran metrikler önem kazanır.
- 6074 filmin 5'ten az puanı var; istatistiği güvenilmez olduğu için ön işlemede çıkarılır.
- Kullanıcı başına puan sayısı 20 ile 2698 arasında (medyan 70).
- Az sayıda çok yoğun kullanıcı var; bunlar kuralları kendi zevklerine doğru çekebilir.
- Beğeni sepetinin medyan boyutu 40, en büyüğü 1227 film. Sepet boyutu arttıkça aday küme sayısı üstel büyür; bu yüzden sık küme uzunluğu 3 ile sınırlandı.
- Veri kalitesi: eksik değer ve tekrar eden (kullanıcı, film) çifti yok.

## Grafikler

![01_rating_distribution](figures/01_rating_distribution.png)
![02_ratings_per_user_movie](figures/02_ratings_per_user_movie.png)
![03_long_tail](figures/03_long_tail.png)
![04_genres](figures/04_genres.png)
![05_basket_size](figures/05_basket_size.png)
![06_top_movies](figures/06_top_movies.png)
![07_ratings_over_time](figures/07_ratings_over_time.png)

## En çok puanlanan 10 film

| Film | Puan sayısı | Ort. puan |
|---|---|---|
| Forrest Gump (1994) | 329 | 4.164 |
| Shawshank Redemption, The (1994) | 317 | 4.429 |
| Pulp Fiction (1994) | 307 | 4.197 |
| Silence of the Lambs, The (1991) | 279 | 4.161 |
| Matrix, The (1999) | 278 | 4.192 |
| Star Wars: Episode IV - A New Hope (1977) | 251 | 4.231 |
| Jurassic Park (1993) | 238 | 3.750 |
| Braveheart (1995) | 237 | 4.032 |
| Terminator 2: Judgment Day (1991) | 224 | 3.971 |
| Schindler's List (1993) | 220 | 4.225 |

## Türlere göre

| Tür | Puan sayısı | Ort. puan |
|---|---|---|
| Drama | 41928 | 3.656 |
| Comedy | 39053 | 3.385 |
| Action | 30635 | 3.448 |
| Thriller | 26452 | 3.494 |
| Adventure | 24161 | 3.509 |
| Romance | 18124 | 3.507 |
| Sci-Fi | 17243 | 3.456 |
| Crime | 16681 | 3.658 |
| Fantasy | 11834 | 3.491 |
| Children | 9208 | 3.413 |
| Mystery | 7674 | 3.632 |
| Horror | 7291 | 3.258 |
| Animation | 6988 | 3.630 |
| War | 4859 | 3.808 |
| IMAX | 4145 | 3.618 |
| Musical | 4138 | 3.564 |
| Western | 1930 | 3.584 |
| Documentary | 1219 | 3.798 |
| Film-Noir | 870 | 3.920 |
| (no genres listed) | 47 | 3.489 |
