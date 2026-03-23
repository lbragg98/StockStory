from __future__ import annotations

from copy import deepcopy
from threading import Lock
from typing import Any

_inventory_lock = Lock()
_inventory: list[dict[str, Any]] = [
    {
        "id": 1,
        "code": "737628064502",
        "product_name": "Organic Tomato Ketchup",
        "brands": "Fresh Valley",
        "ingredients_text": "Tomato concentrate, vinegar, sugar, sea salt, onion powder, spices",
        "quantity": "510 g",
        "nutriscore_grade": "c",
        "categories": "Sauces, Ketchup",
        "countries": "United States",
    },
    {
        "id": 2,
        "code": "3017620422003",
        "product_name": "Hazelnut Cocoa Spread",
        "brands": "ChocoJoy",
        "ingredients_text": "Sugar, palm oil, hazelnuts, cocoa powder, skim milk powder, lecithin",
        "quantity": "400 g",
        "nutriscore_grade": "e",
        "categories": "Sweet spreads",
        "countries": "France, United States",
    },
    {
        "id": 3,
        "code": "3228857000858",
        "product_name": "Whole Grain Mustard",
        "brands": "Maison Dijon",
        "ingredients_text": "Water, mustard seeds, vinegar, salt, citric acid",
        "quantity": "200 g",
        "nutriscore_grade": "b",
        "categories": "Condiments, Mustard",
        "countries": "France",
    },
    {
        "id": 4,
        "code": "5449000000996",
        "product_name": "Classic Cola",
        "brands": "FizzTime",
        "ingredients_text": "Carbonated water, sugar, color, phosphoric acid, natural flavors, caffeine",
        "quantity": "1 L",
        "nutriscore_grade": "e",
        "categories": "Beverages, Soft drinks",
        "countries": "United States",
    },
]
_next_id = 5

ALLOWED_MUTABLE_FIELDS = {
    "code",
    "product_name",
    "brands",
    "ingredients_text",
    "quantity",
    "nutriscore_grade",
    "categories",
    "countries",
}


def list_products() -> list[dict[str, Any]]:
    with _inventory_lock:
        return deepcopy(_inventory)


def get_product(product_id: int) -> dict[str, Any] | None:
    with _inventory_lock:
        for item in _inventory:
            if item["id"] == product_id:
                return deepcopy(item)
    return None


def add_product(product_data: dict[str, Any]) -> dict[str, Any]:
    global _next_id
    with _inventory_lock:
        new_item = {
            key: value
            for key, value in product_data.items()
            if key in ALLOWED_MUTABLE_FIELDS and value is not None
        }
        new_item["id"] = _next_id
        _next_id += 1
        _inventory.append(new_item)
        return deepcopy(new_item)


def update_product(product_id: int, updates: dict[str, Any]) -> dict[str, Any] | None:
    with _inventory_lock:
        for item in _inventory:
            if item["id"] == product_id:
                for key, value in updates.items():
                    if key in ALLOWED_MUTABLE_FIELDS and value is not None:
                        item[key] = value
                return deepcopy(item)
    return None


def delete_product(product_id: int) -> bool:
    with _inventory_lock:
        for idx, item in enumerate(_inventory):
            if item["id"] == product_id:
                _inventory.pop(idx)
                return True
    return False
