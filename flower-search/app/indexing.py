from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Iterable, List, Tuple

import numpy as np

from app.config import Settings
from app.embedding_generator import ClipComponents, encode_images, load_clip
from app.mongo_db import (
    MongoConfig,
    get_collection,
    init_collection,
    init_products_collection,
    replace_all,
)
from app.vector_store import build_index, save_index


@dataclass
class IndexingResult:
    num_images: int
    index_path: Path
    db_path: Path


def _iter_image_paths(dataset_dir: Path) -> List[Path]:
    if not dataset_dir.exists():
        raise FileNotFoundError(f"Dataset directory not found: {dataset_dir}")
    image_paths: List[Path] = []
    for ext in ("*.jpg", "*.jpeg", "*.png", "*.bmp"):
        image_paths.extend(dataset_dir.rglob(ext))
    image_paths = [p for p in image_paths if p.is_file()]
    image_paths.sort()
    return image_paths


def _label_for_path(path: Path) -> str:
    return path.parent.name


def _split_delimited(value: str, delimiter: str) -> List[str]:
    return [part.strip() for part in value.split(delimiter) if part.strip()]


def _iter_fashion_images(
    dataset_dir: Path, dataset_json: Path
) -> Tuple[List[dict], List[Tuple[Path, dict]]]:
    if not dataset_json.exists():
        raise FileNotFoundError(f"Dataset JSON not found: {dataset_json}")
    dataset_root = dataset_dir.parent if dataset_dir.name == "images" else dataset_dir
    products: List[dict] = []
    product_keys: set[str] = set()
    entries: List[Tuple[Path, dict]] = []
    with dataset_json.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    for item in data:
        image_files = _split_delimited(str(item.get("image_file", "")), "|")
        image_urls = _split_delimited(str(item.get("images", "")), ",")
        product_key = str(item.get("uniq_id") or item.get("item_id") or item.get("sku") or "")
        if product_key and product_key not in product_keys:
            product_keys.add(product_key)
            products.append(
                {
                    "product_key": product_key,
                    "url": item.get("url"),
                    "title": item.get("title"),
                    "brand": item.get("brand"),
                    "price": item.get("price"),
                    "currency": item.get("currency"),
                    "formatted_price": item.get("formatted_price"),
                    "availability": item.get("availability"),
                    "item_id": item.get("item_id"),
                    "sku": item.get("sku"),
                    "condition": item.get("condition"),
                    "description": item.get("description"),
                    "breadcrumbs": item.get("breadcrumbs"),
                    "gender": item.get("gender"),
                    "details": item.get("details"),
                    "uniq_id": item.get("uniq_id"),
                    "scraped_at": item.get("scraped_at"),
                    "image_urls": image_urls,
                    "all_images": image_files,
                }
            )
        for idx, image_file in enumerate(image_files):
            rel_path = Path(image_file)
            if rel_path.is_absolute():
                candidates = [rel_path]
            elif rel_path.parts and rel_path.parts[0].lower() == "images":
                candidates = [
                    dataset_dir / rel_path,
                    dataset_root / rel_path,
                ]
            else:
                candidates = [
                    dataset_dir / rel_path,
                    dataset_root / rel_path,
                ]
            image_path = next((p for p in candidates if p.exists()), None)
            if image_path is None:
                continue
            entries.append(
                (
                    image_path,
                    {
                        "product_key": product_key,
                        "image_file": str(rel_path),
                        "image_index": idx,
                        "image_url": image_urls[idx] if idx < len(image_urls) else None,
                        "label": item.get("title") or item.get("brand"),
                    },
                )
            )
    entries.sort(key=lambda row: str(row[0]))
    return products, entries


def build_faiss_and_db(
    settings: Settings,
    batch_size: int = 32,
) -> IndexingResult:
    if settings.dataset_json:
        products, entries = _iter_fashion_images(settings.dataset_dir, settings.dataset_json)
        if not entries:
            raise ValueError(f"No images found in {settings.dataset_json}")
        image_paths = [entry[0] for entry in entries]
    else:
        image_paths = _iter_image_paths(settings.dataset_dir)
        if not image_paths:
            raise ValueError(f"No images found in {settings.dataset_dir}")
        entries = [(path, {"label": _label_for_path(path)}) for path in image_paths]
        products = []

    components: ClipComponents = load_clip(
        settings.model_name,
        settings.pretrained,
        settings.device,
    )

    embeddings = encode_images(components, image_paths, batch_size=batch_size)
    if embeddings.shape[0] != len(image_paths):
        raise RuntimeError("Embedding count does not match image count")

    index = build_index(embeddings)
    save_index(index, settings.index_path)

    mongo_config = MongoConfig(
        uri=settings.mongo_uri,
        database=settings.mongo_db,
        collection=settings.mongo_collection,
    )
    collection = get_collection(mongo_config)
    init_collection(collection)
    products_collection = get_collection(
        MongoConfig(
            uri=settings.mongo_uri,
            database=settings.mongo_db,
            collection=settings.mongo_products_collection,
        )
    )
    init_products_collection(products_collection)
    docs = []
    for idx, (path, meta) in enumerate(entries):
        doc = {
            "image_path": str(path),
            "vector_id": idx,
            "label": meta.get("label"),
        }
        doc.update(meta)
        docs.append(doc)
    replace_all(collection, docs)
    if products:
        replace_all(products_collection, products)

    return IndexingResult(
        num_images=len(image_paths),
        index_path=settings.index_path,
        db_path=settings.db_path,
    )
