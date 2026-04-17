import hashlib
import pickle
from pathlib import Path
from typing import Dict, List


class EmbeddingCache:
    def __init__(self, cache_dir: Path):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.cache_file = self.cache_dir / "embeddings.pkl"

        if self.cache_file.exists():
            with open(self.cache_file, "rb") as f:
                self.cache: Dict[str, List[float]] = pickle.load(f)
        else:
            self.cache = {}

    def _hash_text(self, text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def get(self, text: str):
        return self.cache.get(self._hash_text(text))

    def set(self, text: str, embedding: List[float]):
        self.cache[self._hash_text(text)] = embedding

    def persist(self):
        with open(self.cache_file, "wb") as f:
            pickle.dump(self.cache, f)
