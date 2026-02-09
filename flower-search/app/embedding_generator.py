from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List

import numpy as np
import open_clip
import torch
from PIL import Image


@dataclass
class ClipComponents:
    model: torch.nn.Module
    preprocess: callable
    tokenizer: callable
    device: torch.device


def load_clip(model_name: str, pretrained: str, device: str) -> ClipComponents:
    model, _, preprocess = open_clip.create_model_and_transforms(
        model_name,
        pretrained=pretrained,
    )
    tokenizer = open_clip.get_tokenizer(model_name)
    device_obj = torch.device(device)
    model.to(device_obj)
    model.eval()
    return ClipComponents(model=model, preprocess=preprocess, tokenizer=tokenizer, device=device_obj)


def _normalize(embeddings: torch.Tensor) -> torch.Tensor:
    return embeddings / embeddings.norm(dim=-1, keepdim=True)


def encode_images(
    components: ClipComponents,
    image_paths: Iterable[Path],
    batch_size: int = 32,
) -> np.ndarray:
    images: List[torch.Tensor] = []
    all_embeddings: List[torch.Tensor] = []

    with torch.no_grad():
        for path in image_paths:
            image = Image.open(path).convert("RGB")
            images.append(components.preprocess(image))
            if len(images) >= batch_size:
                batch = torch.stack(images).to(components.device)
                emb = components.model.encode_image(batch)
                emb = _normalize(emb)
                all_embeddings.append(emb.cpu())
                images = []

        if images:
            batch = torch.stack(images).to(components.device)
            emb = components.model.encode_image(batch)
            emb = _normalize(emb)
            all_embeddings.append(emb.cpu())

    if not all_embeddings:
        return np.empty((0, 0), dtype=np.float32)

    embeddings = torch.cat(all_embeddings, dim=0).numpy().astype(np.float32)
    return embeddings


def encode_pil_image(components: ClipComponents, image: Image.Image) -> np.ndarray:
    with torch.no_grad():
        tensor = components.preprocess(image).unsqueeze(0).to(components.device)
        emb = components.model.encode_image(tensor)
        emb = _normalize(emb)
        return emb.cpu().numpy().astype(np.float32)


def encode_texts(
    components: ClipComponents,
    texts: Iterable[str],
) -> np.ndarray:
    text_list = list(texts)
    if not text_list:
        return np.empty((0, 0), dtype=np.float32)

    with torch.no_grad():
        tokens = components.tokenizer(text_list)
        tokens = tokens.to(components.device)
        emb = components.model.encode_text(tokens)
        emb = _normalize(emb)
        return emb.cpu().numpy().astype(np.float32)
