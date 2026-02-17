# Product Image Search

Local semantic image retrieval for product images (e.g., Farfetch fashion dataset).

## Setup

1. Create a venv and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Ensure dataset exists at `data/fashion_dataset_1/images/` and metadata JSON exists at
   `data/fashion_dataset_1/farfetch_fashion_dataset_images_crawlfeeds.json`, or set
   `PRODUCT_SEARCH_DATASET_DIR` and `PRODUCT_SEARCH_DATASET_JSON`.

3. Build index:

```bash
python scripts/build_index.py
```

4. Run API:

```bash
uvicorn app.main:app --reload
```

## Environment Variables

- `PRODUCT_SEARCH_ROOT`: project root path
- `PRODUCT_SEARCH_DATA_DIR`: data directory
- `PRODUCT_SEARCH_DATASET_DIR`: dataset directory
- `PRODUCT_SEARCH_DATASET_JSON`: product metadata JSON (optional)
- `PRODUCT_SEARCH_INDEX_PATH`: faiss index path
- `PRODUCT_SEARCH_MONGO_URI`: MongoDB connection string (default: `mongodb://localhost:27017`)
- `PRODUCT_SEARCH_MONGO_DB`: MongoDB database name (default: `image_search`)
- `PRODUCT_SEARCH_MONGO_COLLECTION`: MongoDB collection (default: `images`)
- `PRODUCT_SEARCH_MONGO_PRODUCTS_COLLECTION`: MongoDB products collection (default: `products`)
- `PRODUCT_SEARCH_MODEL_NAME`: OpenCLIP model name (default: `ViT-B-32`)
- `PRODUCT_SEARCH_MODEL_PRETRAINED`: pretrained tag (default: `openai`)
- `PRODUCT_SEARCH_DEVICE`: `cpu` or `cuda`
- `PRODUCT_SEARCH_TOP_K_MAX`: max allowed `top_k`

## API

- `GET /health`
- `GET /search?query=red+scarf&top_k=5`
- `POST /search/image?top_k=5` (multipart file field `file`)
- `GET /image?path=<absolute_path_to_image>`
- `POST /reindex`

Example image search:

```bash
curl -X POST "http://127.0.0.1:8001/search/image?top_k=5" \
  -F "file=@path\\to\\product.jpg"
```
