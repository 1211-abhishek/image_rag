from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

import faiss
import numpy as np


@dataclass
class SearchResult:
    ids: np.ndarray
    scores: np.ndarray


def build_index(embeddings: np.ndarray) -> faiss.Index:
    if embeddings.dtype != np.float32:
        embeddings = embeddings.astype(np.float32)
    if embeddings.ndim != 2:
        raise ValueError("Embeddings must be a 2D array")
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)
    return index


def save_index(index: faiss.Index, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(path))


def load_index(path: Path) -> faiss.Index:
    return faiss.read_index(str(path))


def search(index: faiss.Index, query: np.ndarray, top_k: int) -> SearchResult:
    if query.dtype != np.float32:
        query = query.astype(np.float32)
    if query.ndim == 1:
        query = query.reshape(1, -1)
    scores, ids = index.search(query, top_k)
    return SearchResult(ids=ids, scores=scores)
