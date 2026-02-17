# App Workflow (Step by Step)

This document explains how the app ingests data, builds the index, stores metadata, and serves search results.

## 1) Prepare the dataset

- Images live on disk (e.g., `product-search/data/fashion_dataset_1/images/images/*.jpg`).
- Product metadata lives in a JSON file (e.g., `product-search/data/fashion_dataset_1/farfetch_fashion_dataset_images_crawlfeeds.json`).

The JSON file is an array of objects with fields like `title`, `brand`, `price`, `images`, and `image_file`.

## 2) Configure environment

Set the paths and MongoDB connection via environment variables:

- `PRODUCT_SEARCH_DATASET_DIR`: images root folder
- `PRODUCT_SEARCH_DATASET_JSON`: metadata JSON file
- `PRODUCT_SEARCH_MONGO_URI`: MongoDB connection string
- `PRODUCT_SEARCH_MONGO_DB`: database name
- `PRODUCT_SEARCH_MONGO_COLLECTION`: image-level collection name (default `images`)
- `PRODUCT_SEARCH_MONGO_PRODUCTS_COLLECTION`: product-level collection name (default `products`)

## 3) Build the index (offline step)

Command:

```bash
python product-search/scripts/build_index.py
```

This performs the following:

1. Reads `PRODUCT_SEARCH_DATASET_JSON`.
2. Splits the `image_file` field into individual image paths.
3. Resolves each image path on disk.
4. Creates one **product** document (unique by `uniq_id` or `item_id` or `sku`) and stores it in MongoDB `products`.
5. Creates one **image** document per image and stores it in MongoDB `images`.
6. Loads OpenCLIP and encodes every image into an embedding vector.
7. Builds a FAISS index from all vectors and saves it to disk.

Output artifacts:

- FAISS index file: `PRODUCT_SEARCH_INDEX_PATH` (default `product-search/data/faiss.index`)
- MongoDB:
  - `products` collection: one document per product
  - `images` collection: one document per image

## 4) Start the API server

Command:

```bash
uvicorn product-search.app.main:app --reload
```

On startup, the server:

1. Loads OpenCLIP.
2. Loads the FAISS index from disk.
3. Connects to MongoDB.

## 5) Search (runtime step)

### Text search

`GET /search?query=red+scarf&top_k=5`

Steps:

1. Encode the text query with OpenCLIP.
2. Search FAISS for the nearest vectors.
3. Fetch matching image documents from MongoDB `images`.
4. Fetch corresponding product documents from `products` using `product_key`.
5. Return results with image path, score, and product metadata.

### Image search

`POST /search/image` (multipart file `file`)

Steps:

1. Encode the uploaded image with OpenCLIP.
2. Search FAISS for the nearest vectors.
3. Fetch image docs from MongoDB `images`.
4. Join product metadata from `products`.
5. Return results with full metadata.

## 6) Frontend flow

The frontend:

1. Sends a text or image query to the API.
2. Renders result cards with image preview and key product fields.
3. Uses a popup modal to show extra product details without expanding the card layout.

## 7) Reindexing

`POST /reindex`

This re-runs the full indexing pipeline (step 3), replacing existing MongoDB collections and the FAISS index.
