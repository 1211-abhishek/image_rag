from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List

import numpy as np

from app import database
from app.config import Settings
from app.embedding_generator import ClipComponents, encode_images, load_clip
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


def build_faiss_and_db(
    settings: Settings,
    batch_size: int = 32,
) -> IndexingResult:
    image_paths = _iter_image_paths(settings.dataset_dir)
    if not image_paths:
        raise ValueError(f"No images found in {settings.dataset_dir}")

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

    conn = database.connect(settings.db_path)
    database.init_db(conn)
    conn.execute("DELETE FROM images")
    rows = [
        (str(path), _label_for_path(path), idx)
        for idx, path in enumerate(image_paths)
    ]
    database.insert_images(conn, rows)
    conn.close()

    return IndexingResult(
        num_images=len(image_paths),
        index_path=settings.index_path,
        db_path=settings.db_path,
    )
