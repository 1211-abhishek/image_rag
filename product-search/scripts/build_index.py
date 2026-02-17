from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.config import get_settings
from app.indexing import build_faiss_and_db
from app.logging_config import setup_logging


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build FAISS index and metadata DB")
    parser.add_argument("--batch-size", type=int, default=32)
    return parser.parse_args()


def main() -> None:
    setup_logging()
    args = parse_args()
    settings = get_settings()
    result = build_faiss_and_db(settings, batch_size=args.batch_size)
    print(
        f"Indexed {result.num_images} images. Index: {result.index_path} DB: {result.db_path}"
    )


if __name__ == "__main__":
    main()
