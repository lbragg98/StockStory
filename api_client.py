from __future__ import annotations

from typing import Any

import requests

OPEN_FOOD_FACTS_BASE_URL = "https://world.openfoodfacts.org"
DEFAULT_HEADERS = {"User-Agent": "InventoryLab/1.0 (learning project)"}


class OpenFoodFactsError(Exception):
    pass


def _request_json(path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    url = f"{OPEN_FOOD_FACTS_BASE_URL}{path}"
    try:
        response = requests.get(url, params=params, timeout=12, headers=DEFAULT_HEADERS)
    except requests.RequestException as exc:
        raise OpenFoodFactsError(f"Network error while calling OpenFoodFacts: {exc}") from exc

    if response.status_code == 429:
        raise OpenFoodFactsError("Rate limit hit at OpenFoodFacts. Please try again in a moment.")
    if response.status_code >= 400:
        raise OpenFoodFactsError(
            f"OpenFoodFacts returned status {response.status_code} for {url}"
        )

    try:
        return response.json()
    except ValueError as exc:
        raise OpenFoodFactsError("OpenFoodFacts returned invalid JSON.") from exc


def _normalize_product(product: dict[str, Any]) -> dict[str, Any]:
    return {
        "code": product.get("code"),
        "product_name": product.get("product_name"),
        "brands": product.get("brands"),
        "ingredients_text": product.get("ingredients_text"),
        "quantity": product.get("quantity"),
        "nutriscore_grade": product.get("nutriscore_grade"),
        "categories": product.get("categories"),
        "countries": product.get("countries"),
    }


def fetch_product_by_barcode(barcode: str) -> dict[str, Any]:
    payload = _request_json(f"/api/v2/product/{barcode}.json")
    if payload.get("status") != 1:
        raise OpenFoodFactsError(f"No product found for barcode '{barcode}'.")

    product = payload.get("product")
    if not isinstance(product, dict):
        raise OpenFoodFactsError("Malformed response from OpenFoodFacts product endpoint.")
    return _normalize_product(product)


def search_products_by_name(name: str, page_size: int = 5) -> list[dict[str, Any]]:
    params = {
        "search_terms": name,
        "search_simple": 1,
        "action": "process",
        "json": 1,
        "page_size": page_size,
    }
    payload = _request_json("/cgi/search.pl", params=params)
    products = payload.get("products", [])
    if not isinstance(products, list):
        raise OpenFoodFactsError("Malformed response from OpenFoodFacts search endpoint.")
    return [_normalize_product(product) for product in products if isinstance(product, dict)]
