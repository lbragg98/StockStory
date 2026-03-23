# Inventory Management System (Flask + CLI + OpenFoodFacts)

This project provides:

- A Flask web app with RESTful inventory endpoints.
- A lightweight web UI for listing, adding, editing, and deleting products.
- A CLI (`cli.py`) for inventory administration and OpenFoodFacts lookups.
- In-memory product storage (`data.py`) seeded with sample OpenFoodFacts-like records.

## 1. Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 2. Run the Flask app

```powershell
python app.py
```

- Web UI: `http://localhost:5000/inventory?view=html`
- JSON API list: `http://localhost:5000/inventory`

## 3. API Endpoints

- `GET /inventory` -> list all products
- `GET /inventory/<id>` -> get one product
- `POST /inventory` -> create product
- `PATCH /inventory/<id>` -> update product
- `DELETE /inventory/<id>` -> delete product

### Example curl checks

```powershell
curl http://localhost:5000/inventory
curl http://localhost:5000/inventory/1
curl -Method Post http://localhost:5000/inventory -Headers @{ "Content-Type" = "application/json" } -Body '{"product_name":"Test Item","brands":"Demo"}'
curl -Method Patch http://localhost:5000/inventory/1 -Headers @{ "Content-Type" = "application/json" } -Body '{"brands":"Updated Brand"}'
curl -Method Delete http://localhost:5000/inventory/1
```

## 4. CLI Commands

```powershell
python cli.py list
python cli.py view 1
python cli.py add --product-name "Granola Bar" --brands "TrailMix Co"
python cli.py update 2 --brands "New Brand"
python cli.py delete 3
python cli.py find 3274080005003
python cli.py find ketchup --limit 3
```

Useful add/update options:

- `--barcode <digits>`
- `--use-openfoodfacts` (enrich fields by barcode)
- `--interactive` (for `add`, prompts for missing fields)

## 5. GitHub Setup

Initialize and commit locally:

```powershell
git init
git add .
git commit -m "Initial inventory management system"
```

Then add your repository remote and push:

```powershell
git remote add origin <your-repo-url>
git branch -M main
git push -u origin main
```

## Notes

- Storage is in-memory only and resets on each process start.
- CLI and Flask run as separate processes, so they do not share state at runtime.
- OpenFoodFacts calls can fail due to network/rate limits; errors are handled in API and CLI responses.
