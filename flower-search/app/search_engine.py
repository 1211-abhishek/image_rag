from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

import numpy as np
from PIL import Image

from app.config import Settings
from app.embedding_generator import encode_pil_image, encode_texts, load_clip
from app.mongo_db import (
    MongoConfig,
    fetch_by_vector_ids,
    fetch_products_by_keys,
    get_collection,
)
from app.vector_store import load_index, search


@dataclass
class SearchItem:
    product: Dict[str, Any]
    matched_image: str
    other_images: List[str]
    score: float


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
        self._products = get_collection(
            MongoConfig(
                uri=settings.mongo_uri,
                database=settings.mongo_db,
                collection=settings.mongo_products_collection,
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
        product_keys = [row.get("product_key") for row in rows if row.get("product_key")]
        product_rows = fetch_products_by_keys(self._products, product_keys)
        product_map = {row["product_key"]: row for row in product_rows}

        row_map = {row["vector_id"]: row for row in rows}
        best_by_product: Dict[str, SearchItem] = {}
        for vector_id, score in zip(ids, scores):
            row = row_map.get(vector_id)
            if row is None:
                continue
            product_key = row.get("product_key") or ""
            product_raw = product_map.get(product_key, {})
            product = {k: v for k, v in product_raw.items() if k not in {"_id"}}
            matched_image = row.get("image_file") or row.get("image_path")
            all_images = list(product.get("all_images") or [])
            other_images = [img for img in all_images if img != matched_image]
            existing = best_by_product.get(product_key)
            if existing is None or float(score) > existing.score:
                best_by_product[product_key] = SearchItem(
                    product=product,
                    matched_image=matched_image,
                    other_images=other_images,
                    score=float(score),
                )
        return list(best_by_product.values())

    def query_image(self, image: Image.Image, top_k: int) -> List[SearchItem]:
        embeddings = encode_pil_image(self._components, image)
        if embeddings.size == 0:
            return []
        result = search(self._index, embeddings, top_k)

        ids = result.ids.flatten().tolist()
        scores = result.scores.flatten().tolist()
        rows = fetch_by_vector_ids(self._collection, ids)
        product_keys = [row.get("product_key") for row in rows if row.get("product_key")]
        product_rows = fetch_products_by_keys(self._products, product_keys)
        product_map = {row["product_key"]: row for row in product_rows}

        row_map = {row["vector_id"]: row for row in rows}
        best_by_product: Dict[str, SearchItem] = {}
        for vector_id, score in zip(ids, scores):
            row = row_map.get(vector_id)
            if row is None:
                continue
            product_key = row.get("product_key") or ""
            product_raw = product_map.get(product_key, {})
            product = {k: v for k, v in product_raw.items() if k not in {"_id"}}
            matched_image = row.get("image_file") or row.get("image_path")
            all_images = list(product.get("all_images") or [])
            other_images = [img for img in all_images if img != matched_image]
            existing = best_by_product.get(product_key)
            if existing is None or float(score) > existing.score:
                best_by_product[product_key] = SearchItem(
                    product=product,
                    matched_image=matched_image,
                    other_images=other_images,
                    score=float(score),
                )
        return list(best_by_product.values())
