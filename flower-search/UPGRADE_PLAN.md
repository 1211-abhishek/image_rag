# Upgrade Plan (Accuracy Improvements)

This document captures the current settings, proposed changes, and rollback steps.

## Current CLIP Model

- Model name: `ViT-B-32`
- Pretrained tag: `openai`
- Source: `flower-search/app/config.py` default values.

## Proposed Changes (CPU-only friendly)

1. Switch model to `ViT-B-16` for better accuracy with modest CPU cost.
2. (Optional) Add lightweight re-ranking with multi-crop on top-K results only.

## Environment Variables

Set these before running the app:

- `FLOWER_SEARCH_MODEL_NAME=ViT-B-16`
- `FLOWER_SEARCH_MODEL_PRETRAINED=openai`
- `FLOWER_SEARCH_DEVICE=cpu`

If you want to keep the current model:

- `FLOWER_SEARCH_MODEL_NAME=ViT-B-32`
- `FLOWER_SEARCH_MODEL_PRETRAINED=openai`

## Rollback Instructions

1. Revert env variables:
   - Set `FLOWER_SEARCH_MODEL_NAME=ViT-B-32`
   - Keep `FLOWER_SEARCH_MODEL_PRETRAINED=openai`
2. Rebuild index (required when model changes):
   - `python flower-search/scripts/build_index.py`
3. Restart API:
   - `uvicorn flower-search.app.main:app --reload`

## Notes

- Changing the model **requires reindexing** (FAISS embeddings are model-specific).
- Re-ranking (if enabled later) does not require reindexing.
