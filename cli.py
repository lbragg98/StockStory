from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from api_client import (
    OpenFoodFactsError,
    fetch_product_by_barcode,
    search_products_by_name,
)
from data import add_product, delete_product, get_product, list_products, update_product


def _print_json(payload: Any) -> None:
    print(json.dumps(payload, indent=2))


def _collect_fields(args: argparse.Namespace) -> dict[str, Any]:
    data: dict[str, Any] = {}
    for field in (
        "code",
        "product_name",
        "brands",
        "ingredients_text",
        "quantity",
        "nutriscore_grade",
        "categories",
        "countries",
    ):
        value = getattr(args, field, None)
        if value is not None:
            data[field] = value
    return data


def cmd_list(_: argparse.Namespace) -> int:
    _print_json(list_products())
    return 0


def cmd_view(args: argparse.Namespace) -> int:
    product = get_product(args.id)
    if not product:
        print(f"Error: product with id={args.id} not found.", file=sys.stderr)
        return 1
    _print_json(product)
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    data = _collect_fields(args)
    if args.barcode:
        if args.use_openfoodfacts:
            try:
                data.update(fetch_product_by_barcode(args.barcode))
            except OpenFoodFactsError as exc:
                print(f"Error: {exc}", file=sys.stderr)
                return 1
        data.setdefault("code", args.barcode)

    if args.interactive:
        for key, prompt in (
            ("product_name", "Product name"),
            ("brands", "Brands"),
            ("ingredients_text", "Ingredients"),
            ("quantity", "Quantity"),
        ):
            if not data.get(key):
                value = input(f"{prompt}: ").strip()
                if value:
                    data[key] = value

    if not data.get("product_name"):
        print(
            "Error: product_name is required. Use --product-name, --barcode with --use-openfoodfacts, or --interactive.",
            file=sys.stderr,
        )
        return 1

    created = add_product(data)
    _print_json(created)
    return 0


def cmd_update(args: argparse.Namespace) -> int:
    existing = get_product(args.id)
    if not existing:
        print(f"Error: product with id={args.id} not found.", file=sys.stderr)
        return 1

    updates = _collect_fields(args)
    if args.barcode:
        if args.use_openfoodfacts:
            try:
                updates.update(fetch_product_by_barcode(args.barcode))
            except OpenFoodFactsError as exc:
                print(f"Error: {exc}", file=sys.stderr)
                return 1
        updates.setdefault("code", args.barcode)

    if not updates:
        print("Error: no updates provided.", file=sys.stderr)
        return 1

    updated = update_product(args.id, updates)
    if not updated:
        print(f"Error: product with id={args.id} not found.", file=sys.stderr)
        return 1
    _print_json(updated)
    return 0


def cmd_delete(args: argparse.Namespace) -> int:
    if not delete_product(args.id):
        print(f"Error: product with id={args.id} not found.", file=sys.stderr)
        return 1
    print(f"Deleted product id={args.id}")
    return 0


def cmd_find(args: argparse.Namespace) -> int:
    term = args.term.strip()
    if term.isdigit():
        try:
            product = fetch_product_by_barcode(term)
        except OpenFoodFactsError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        _print_json(product)
        return 0

    try:
        results = search_products_by_name(term, page_size=args.limit)
    except OpenFoodFactsError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if not results:
        print(f"No OpenFoodFacts products found for '{term}'.")
        return 0
    _print_json(results)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Inventory Management CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    parser_list = subparsers.add_parser("list", help="List all products")
    parser_list.set_defaults(func=cmd_list)

    parser_view = subparsers.add_parser("view", help="View one product")
    parser_view.add_argument("id", type=int)
    parser_view.set_defaults(func=cmd_view)

    parser_add = subparsers.add_parser("add", help="Add a product")
    parser_add.add_argument("--barcode", help="Product barcode")
    parser_add.add_argument("--use-openfoodfacts", action="store_true", help="Fetch product details by barcode")
    parser_add.add_argument("--interactive", action="store_true", help="Prompt for missing fields")
    _add_product_fields(parser_add)
    parser_add.set_defaults(func=cmd_add)

    parser_update = subparsers.add_parser("update", help="Update a product")
    parser_update.add_argument("id", type=int)
    parser_update.add_argument("--barcode", help="Product barcode")
    parser_update.add_argument("--use-openfoodfacts", action="store_true", help="Fetch product details by barcode")
    _add_product_fields(parser_update)
    parser_update.set_defaults(func=cmd_update)

    parser_delete = subparsers.add_parser("delete", help="Delete a product")
    parser_delete.add_argument("id", type=int)
    parser_delete.set_defaults(func=cmd_delete)

    parser_find = subparsers.add_parser("find", help="Find products in OpenFoodFacts by barcode or name")
    parser_find.add_argument("term", help="Barcode digits or product name")
    parser_find.add_argument("--limit", type=int, default=5, help="Max search results for name lookups")
    parser_find.set_defaults(func=cmd_find)

    return parser


def _add_product_fields(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--code")
    parser.add_argument("--product-name", dest="product_name")
    parser.add_argument("--brands")
    parser.add_argument("--ingredients-text", dest="ingredients_text")
    parser.add_argument("--quantity")
    parser.add_argument("--nutriscore-grade", dest="nutriscore_grade")
    parser.add_argument("--categories")
    parser.add_argument("--countries")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
