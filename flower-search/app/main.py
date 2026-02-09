from __future__ import annotations

import io
import logging
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from PIL import Image

from app.logging_config import setup_logging
from app.config import get_settings
from app.indexing import build_faiss_and_db
from app.search_engine import SearchEngine


setup_logging()
app = FastAPI(title="Product Image Search")
settings = get_settings()
search_engine: SearchEngine | None = None
logger = logging.getLogger("app.main")


@app.on_event("startup")
def _startup() -> None:
    global search_engine
    try:
        search_engine = SearchEngine(settings)
        logger.info(
            "Search engine loaded: index=%s mongo=%s/%s",
            settings.index_path,
            settings.mongo_db,
            settings.mongo_collection,
        )
    except Exception:
        logger.exception("Failed to load search engine on startup")
        search_engine = None


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}

def _safe_image_path(path_str: str) -> Path:
    try:
        incoming = Path(path_str)
        if not incoming.is_absolute():
            incoming = settings.dataset_dir / incoming
        candidate = incoming.resolve()
    except Exception:
        logger.warning("Invalid image path: %s", path_str)
        raise HTTPException(status_code=400, detail="Invalid path")
    base = settings.dataset_dir.resolve()
    if not candidate.is_file():
        logger.warning("Image not found: %s", candidate)
        raise HTTPException(status_code=404, detail="Image not found")
    if not candidate.is_relative_to(base):
        logger.warning("Image path not allowed: %s", candidate)
        raise HTTPException(status_code=400, detail="Path not allowed")
    return candidate

@app.get("/image")
def image(path: str) -> FileResponse:
    file_path = _safe_image_path(path)
    logger.info("Serving image: %s", file_path)
    return FileResponse(file_path)


@app.get("/search")
def search(query: str, top_k: int = Query(5, ge=1)) -> dict:
    if search_engine is None:
        logger.warning("Search requested but index not loaded")
        raise HTTPException(status_code=503, detail="Index not loaded")
    if top_k > settings.top_k_max:
        logger.warning("top_k exceeds max: %s", top_k)
        raise HTTPException(status_code=400, detail="top_k exceeds max limit")

    logger.info("Text search: query=%s top_k=%s", query, top_k)
    results = search_engine.query(query, top_k)
    return {
        "query": query,
        "results": [
            {
                "product": item.product,
                "matched_image": item.matched_image,
                "other_images": item.other_images,
                "score": item.score,
            }
            for item in results
        ],
    }


@app.post("/search/image")
async def search_image(file: UploadFile = File(...), top_k: int = Query(5, ge=1)) -> dict:
    if search_engine is None:
        logger.warning("Image search requested but index not loaded")
        raise HTTPException(status_code=503, detail="Index not loaded")
    if top_k > settings.top_k_max:
        logger.warning("top_k exceeds max: %s", top_k)
        raise HTTPException(status_code=400, detail="top_k exceeds max limit")
    if not file.content_type or not file.content_type.startswith("image/"):
        logger.warning("Invalid upload content type: %s", file.content_type)
        raise HTTPException(status_code=400, detail="Invalid file type")

    try:
        data = await file.read()
        image = Image.open(io.BytesIO(data)).convert("RGB")
    except Exception:
        logger.exception("Failed to parse uploaded image")
        raise HTTPException(status_code=400, detail="Invalid image file")

    logger.info("Image search: filename=%s top_k=%s", file.filename, top_k)
    results = search_engine.query_image(image, top_k)
    return {
        "results": [
            {
                "product": item.product,
                "matched_image": item.matched_image,
                "other_images": item.other_images,
                "score": item.score,
            }
            for item in results
        ],
    }


@app.post("/reindex")
def reindex() -> dict:
    result = build_faiss_and_db(settings)
    return {
        "status": "ok",
        "num_images": result.num_images,
        "index_path": str(result.index_path),
        "mongo_db": settings.mongo_db,
        "mongo_collection": settings.mongo_collection,
    }
