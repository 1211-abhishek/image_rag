# Flower Image Search

Local semantic image retrieval for the Flowers Recognition dataset (5 classes).

## Setup

1. Create a venv and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Ensure dataset exists at `data/flowers/` or set `FLOWER_SEARCH_DATASET_DIR`.

3. Build index:

```bash
python scripts/build_index.py
```

4. Run API:

```bash
uvicorn app.main:app --reload
```

## Environment Variables

- `FLOWER_SEARCH_ROOT`: project root path
- `FLOWER_SEARCH_DATA_DIR`: data directory
- `FLOWER_SEARCH_DATASET_DIR`: dataset directory
- `FLOWER_SEARCH_INDEX_PATH`: faiss index path
- `FLOWER_SEARCH_DB_PATH`: sqlite db path
- `FLOWER_SEARCH_MODEL_NAME`: OpenCLIP model name (default: `ViT-B-32`)
- `FLOWER_SEARCH_MODEL_PRETRAINED`: pretrained tag (default: `openai`)
- `FLOWER_SEARCH_DEVICE`: `cpu` or `cuda`
- `FLOWER_SEARCH_TOP_K_MAX`: max allowed `top_k`

## API

- `GET /health`
- `GET /search?query=rose&top_k=5`
- `POST /search/image?top_k=5` (multipart file field `file`)
- `GET /image?path=<absolute_path_to_image>`
- `POST /reindex`

Example image search:

```bash
curl -X POST "http://127.0.0.1:8000/search/image?top_k=5" \
  -F "file=@path\\to\\flower.jpg"
```
