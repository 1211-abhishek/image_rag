from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

import numpy as np
from PIL import Image

from app.config import Settings
from app.embedding_generator import encode_pil_image, encode_texts, load_clip
from app.mongo_db import MongoConfig, fetch_by_vector_ids, get_collection
from app.vector_store import load_index, search


@dataclass
class SearchItem:
    image_path: str
    score: float
    label: str | None
    metadata: Dict[str, Any]


class SearchEngine:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._components = load_clip(
            settings.model_name,
            settings.pretrained,
            settings.device,
        )
        self._index = load_index(settings.index_path)
        self._collection = get_collection(
            MongoConfig(
                uri=settings.mongo_uri,
                database=settings.mongo_db,
                collection=settings.mongo_collection,
            )
        )

    def query(self, text: str, top_k: int) -> List[SearchItem]:
        embeddings = encode_texts(self._components, [text])
        if embeddings.size == 0:
            return []
        result = search(self._index, embeddings, top_k)

        ids = result.ids.flatten().tolist()
        scores = result.scores.flatten().tolist()
        rows = fetch_by_vector_ids(self._collection, ids)

        row_map = {row["vector_id"]: row for row in rows}
        items: List[SearchItem] = []
        for vector_id, score in zip(ids, scores):
            row = row_map.get(vector_id)
            if row is None:
                continue
            items.append(
                SearchItem(
                    image_path=row["image_path"],
                    score=float(score),
                    label=row["label"],
                    metadata={k: v for k, v in row.items() if k not in {"_id"}},
                )
            )
        return items

    def query_image(self, image: Image.Image, top_k: int) -> List[SearchItem]:
        embeddings = encode_pil_image(self._components, image)
        if embeddings.size == 0:
            return []
        result = search(self._index, embeddings, top_k)

        ids = result.ids.flatten().tolist()
        scores = result.scores.flatten().tolist()
        rows = fetch_by_vector_ids(self._collection, ids)

        row_map = {row["vector_id"]: row for row in rows}
        items: List[SearchItem] = []
        for vector_id, score in zip(ids, scores):
            row = row_map.get(vector_id)
            if row is None:
                continue
            items.append(
                SearchItem(
                    image_path=row["image_path"],
                    score=float(score),
                    label=row["label"],
                    metadata={k: v for k, v in row.items() if k not in {"_id"}},
                )
            )
        return items
