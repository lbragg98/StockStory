from __future__ import annotations

from typing import Any

from flask import Flask, jsonify, redirect, render_template, request, url_for

from api_client import OpenFoodFactsError, fetch_product_by_barcode
from data import add_product, delete_product, get_product, list_products, update_product


def create_app() -> Flask:
    app = Flask(__name__)

    def wants_html() -> bool:
        if request.args.get("view") == "html":
            return True
        accept = request.headers.get("Accept", "")
        user_agent = request.headers.get("User-Agent", "").lower()
        return "text/html" in accept and "application/json" not in accept and "curl" not in user_agent

    def _payload_from_request() -> dict[str, Any]:
        if request.is_json:
            payload = request.get_json(silent=True)
            if isinstance(payload, dict):
                return payload
            return {}
        return {k: v for k, v in request.form.items()}

    @app.route("/")
    def home() -> Any:
        return redirect(url_for("inventory_collection", view="html"))

    @app.route("/add")
    def add_page() -> Any:
        return render_template("add.html")

    @app.get("/inventory")
    def inventory_collection() -> Any:
        products = list_products()
        if wants_html():
            return render_template("index.html", products=products)
        return jsonify(products)

    @app.post("/inventory")
    def create_inventory_item() -> Any:
        payload = _payload_from_request()
        barcode = payload.get("barcode")
        use_off_data = str(payload.get("use_openfoodfacts", "")).lower() in {"1", "true", "yes", "on"}
        product_data: dict[str, Any] = {}

        if barcode and use_off_data:
            try:
                product_data = fetch_product_by_barcode(str(barcode))
            except OpenFoodFactsError as exc:
                return jsonify({"error": str(exc)}), 400

        for key in (
            "code",
            "product_name",
            "brands",
            "ingredients_text",
            "quantity",
            "nutriscore_grade",
            "categories",
            "countries",
        ):
            value = payload.get(key)
            if value:
                product_data[key] = value

        if barcode and "code" not in product_data:
            product_data["code"] = str(barcode)
        if not product_data.get("product_name"):
            return jsonify({"error": "product_name is required (or fetch by barcode)."}), 400

        created = add_product(product_data)
        return jsonify(created), 201

    @app.get("/inventory/<int:product_id>")
    def inventory_item(product_id: int) -> Any:
        product = get_product(product_id)
        if not product:
            return jsonify({"error": "Product not found."}), 404
        if wants_html():
            return render_template("item.html", product=product)
        return jsonify(product)

    @app.patch("/inventory/<int:product_id>")
    def patch_inventory_item(product_id: int) -> Any:
        payload = _payload_from_request()
        barcode = payload.get("barcode")
        use_off_data = str(payload.get("use_openfoodfacts", "")).lower() in {"1", "true", "yes", "on"}
        updates: dict[str, Any] = {}

        if barcode and use_off_data:
            try:
                updates = fetch_product_by_barcode(str(barcode))
            except OpenFoodFactsError as exc:
                return jsonify({"error": str(exc)}), 400

        for key in (
            "code",
            "product_name",
            "brands",
            "ingredients_text",
            "quantity",
            "nutriscore_grade",
            "categories",
            "countries",
        ):
            value = payload.get(key)
            if value is not None and value != "":
                updates[key] = value

        if not updates:
            return jsonify({"error": "No updates provided."}), 400

        updated = update_product(product_id, updates)
        if not updated:
            return jsonify({"error": "Product not found."}), 404
        return jsonify(updated)

    @app.delete("/inventory/<int:product_id>")
    def remove_inventory_item(product_id: int) -> Any:
        deleted = delete_product(product_id)
        if not deleted:
            return jsonify({"error": "Product not found."}), 404
        return jsonify({"message": f"Product {product_id} deleted."})

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
