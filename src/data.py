"""Veri yükleme: MovieLens (ml-latest-small) indirme ve okuma."""
import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

from .config import DATA_DIR

URL = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"


def download(dest=DATA_DIR):
    """Veri setini indirir (zaten varsa tekrar indirmez); klasör yolunu döndürür."""
    dest = Path(dest)
    dest.mkdir(exist_ok=True)
    folder = dest / "ml-latest-small"
    if (folder / "ratings.csv").exists():
        return folder
    print("MovieLens indiriliyor...")
    with urllib.request.urlopen(URL) as resp:
        zipfile.ZipFile(io.BytesIO(resp.read())).extractall(dest)
    return folder


def load_movielens(folder):
    folder = Path(folder)
    if not (folder / "ratings.csv").exists() and (folder / "ml-latest-small").exists():
        folder = folder / "ml-latest-small"
    ratings = pd.read_csv(folder / "ratings.csv")
    movies = pd.read_csv(folder / "movies.csv")
    return ratings, movies


def load_data(data_dir=None, synthetic=False):
    """(ratings, movies) DataFrame çifti döndürür."""
    if synthetic:
        from .synthetic import make_synthetic
        return make_synthetic()
    folder = Path(data_dir) if data_dir else download()
    return load_movielens(folder)
