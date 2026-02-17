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
    root = Path(os.getenv("PRODUCT_SEARCH_ROOT", Path(__file__).resolve().parents[1]))
    data_dir = Path(os.getenv("PRODUCT_SEARCH_DATA_DIR", root / "data"))
    dataset_dir_env = os.getenv("PRODUCT_SEARCH_DATASET_DIR")
    if dataset_dir_env:
        dataset_dir = Path(dataset_dir_env)
    else:
        default_dir = data_dir / "products"
        fashion_dir = data_dir / "fashion_dataset_1" / "images"
        dataset_dir = fashion_dir if fashion_dir.exists() else default_dir

    dataset_json = _get_env_path("PRODUCT_SEARCH_DATASET_JSON")
    if dataset_json is None:
        default_json = data_dir / "fashion_dataset_1" / "farfetch_fashion_dataset_images_crawlfeeds.json"
        if default_json.exists():
            dataset_json = default_json
    index_path = Path(os.getenv("PRODUCT_SEARCH_INDEX_PATH", data_dir / "faiss.index"))
    db_path = Path(os.getenv("PRODUCT_SEARCH_DB_PATH", data_dir / "metadata.db"))

    return Settings(
        project_root=root,
        data_dir=data_dir,
        dataset_dir=dataset_dir,
        dataset_json=dataset_json,
        index_path=index_path,
        db_path=db_path,
        mongo_uri=os.getenv("PRODUCT_SEARCH_MONGO_URI", "mongodb://localhost:27017"),
        mongo_db=os.getenv("PRODUCT_SEARCH_MONGO_DB", "image_search"),
        mongo_collection=os.getenv("PRODUCT_SEARCH_MONGO_COLLECTION", "images"),
        mongo_products_collection=os.getenv(
            "PRODUCT_SEARCH_MONGO_PRODUCTS_COLLECTION", "products"
        ),
        model_name=os.getenv("PRODUCT_SEARCH_MODEL_NAME", "ViT-B-32"),
        pretrained=os.getenv("PRODUCT_SEARCH_MODEL_PRETRAINED", "openai"),
        device=os.getenv("PRODUCT_SEARCH_DEVICE", "cpu"),
        top_k_max=_get_env_int("PRODUCT_SEARCH_TOP_K_MAX", 20),
    )
