"""Proje genelinde kullanılan yollar ve varsayılan ayarlar."""
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SEED = 42


@dataclass(frozen=True)
class PreprocessConfig:
    like_threshold: float = 4.0     # puan >= eşik ise "beğeni"
    min_movie_ratings: int = 5      # bundan az puanlanan filmler atılır
    min_user_likes: int = 5         # bundan az beğenisi olan kullanıcılar atılır
    train_frac: float = 0.70        # kullanıcı bazlı bölme: eğitim
    val_frac: float = 0.15          # doğrulama (kalan = test)
    hide_ratio: float = 0.20        # değerlendirmede gizlenen beğeni oranı


@dataclass(frozen=True)
class EvalConfig:
    k: int = 10
    support_grid: tuple = (0.05, 0.07, 0.10, 0.15)
    confidence_grid: tuple = (0.4, 0.5, 0.6, 0.7)
    max_len: int = 3                # sık küme uzunluğu üst sınırı (kural: <=2 öncül + 1 sonuç)
    min_lift: float = 1.0           # lift <= 1 olan kurallar bilgi taşımaz
