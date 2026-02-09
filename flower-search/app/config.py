from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os


@dataclass(frozen=True)
class Settings:
    project_root: Path
    data_dir: Path
    dataset_dir: Path
    dataset_json: Path | None
    index_path: Path
    db_path: Path
    mongo_uri: str
    mongo_db: str
    mongo_collection: str
    mongo_products_collection: str
    model_name: str
    pretrained: str
    device: str
    top_k_max: int


def _get_env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _get_env_path(name: str) -> Path | None:
    value = os.getenv(name)
    if not value:
        return None
    return Path(value)


def get_settings() -> Settings:
    root = Path(os.getenv("FLOWER_SEARCH_ROOT", Path(__file__).resolve().parents[1]))
    data_dir = Path(os.getenv("FLOWER_SEARCH_DATA_DIR", root / "data"))
    dataset_dir = Path(os.getenv("FLOWER_SEARCH_DATASET_DIR", data_dir / "flowers"))
    dataset_json = _get_env_path("FLOWER_SEARCH_DATASET_JSON")
    index_path = Path(os.getenv("FLOWER_SEARCH_INDEX_PATH", data_dir / "faiss.index"))
    db_path = Path(os.getenv("FLOWER_SEARCH_DB_PATH", data_dir / "metadata.db"))

    return Settings(
        project_root=root,
        data_dir=data_dir,
        dataset_dir=dataset_dir,
        dataset_json=dataset_json,
        index_path=index_path,
        db_path=db_path,
        mongo_uri=os.getenv("FLOWER_SEARCH_MONGO_URI", "mongodb://localhost:27017"),
        mongo_db=os.getenv("FLOWER_SEARCH_MONGO_DB", "image_search"),
        mongo_collection=os.getenv("FLOWER_SEARCH_MONGO_COLLECTION", "images"),
        mongo_products_collection=os.getenv(
            "FLOWER_SEARCH_MONGO_PRODUCTS_COLLECTION", "products"
        ),
        model_name=os.getenv("FLOWER_SEARCH_MODEL_NAME", "ViT-B-32"),
        pretrained=os.getenv("FLOWER_SEARCH_MODEL_PRETRAINED", "openai"),
        device=os.getenv("FLOWER_SEARCH_DEVICE", "cpu"),
        top_k_max=_get_env_int("FLOWER_SEARCH_TOP_K_MAX", 20),
    )
