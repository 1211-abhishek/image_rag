from __future__ import annotations

from dataclasses import dataclass
from typing import List

import numpy as np
from PIL import Image

from app import database
from app.config import Settings
from app.embedding_generator import encode_pil_image, encode_texts, load_clip
from app.vector_store import load_index, search


@dataclass
class SearchItem:
    image_path: str
    score: float
    label: str | None


class SearchEngine:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._components = load_clip(
            settings.model_name,
            settings.pretrained,
            settings.device,
        )
        self._index = load_index(settings.index_path)

    def query(self, text: str, top_k: int) -> List[SearchItem]:
        embeddings = encode_texts(self._components, [text])
        if embeddings.size == 0:
            return []
        result = search(self._index, embeddings, top_k)

        ids = result.ids.flatten().tolist()
        scores = result.scores.flatten().tolist()
        conn = database.connect(self.settings.db_path)
        rows = database.fetch_by_vector_ids(conn, ids)
        conn.close()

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
        conn = database.connect(self.settings.db_path)
        rows = database.fetch_by_vector_ids(conn, ids)
        conn.close()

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
                )
            )
        return items
