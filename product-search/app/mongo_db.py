from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List

from pymongo import ASCENDING, MongoClient
from pymongo.collection import Collection


@dataclass(frozen=True)
class MongoConfig:
    uri: str
    database: str
    collection: str


def get_collection(config: MongoConfig) -> Collection:
    client = MongoClient(config.uri)
    return client[config.database][config.collection]


def init_collection(collection: Collection) -> None:
    collection.create_index([("vector_id", ASCENDING)], unique=True)
    collection.create_index([("image_path", ASCENDING)], unique=True)
    collection.create_index([("product.item_id", ASCENDING)])
    collection.create_index([("product_key", ASCENDING)])


def init_products_collection(collection: Collection) -> None:
    collection.create_index([("product_key", ASCENDING)], unique=True)
    collection.create_index([("item_id", ASCENDING)])


def replace_all(collection: Collection, docs: List[dict]) -> None:
    collection.delete_many({})
    if docs:
        collection.insert_many(docs, ordered=False)


def fetch_by_vector_ids(collection: Collection, vector_ids: Iterable[int]) -> List[dict]:
    ids = list(vector_ids)
    if not ids:
        return []
    cursor = collection.find({"vector_id": {"$in": ids}})
    return list(cursor)


def fetch_products_by_keys(collection: Collection, keys: Iterable[str]) -> List[dict]:
    key_list = list(keys)
    if not key_list:
        return []
    cursor = collection.find({"product_key": {"$in": key_list}})
    return list(cursor)
