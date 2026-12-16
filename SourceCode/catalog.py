"""Shared paths and CSV handling for the book project."""
import csv
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
CATALOG = ROOT / "catalog.csv"
DATA = ROOT / "data"
DEMO_RANKED = DATA / "catalog_recommendations.csv"
RANKED = DATA / "keywords_final.csv"
WITH_COVERS = DATA / "keywords_final_with_images.csv"
RENAMED = DATA / "keywords_last_with_renamed_images.csv"


def read_books(source):
    with source.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not {"Id", "Name"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV must include Id and Name.")
        books = []
        seen = set()
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"Wrong number of fields on row {reader.line_num}")
            key = row["Id"].strip()
            if not re.fullmatch(r"[A-Za-z0-9_-]+", key) or key in seen:
                raise ValueError(f"Invalid or duplicate Id on row {reader.line_num}")
            if not row["Name"].strip():
                raise ValueError(f"Missing name on row {reader.line_num}")
            row["Id"] = key
            seen.add(key)
            books.append(row)
    if not books:
        raise ValueError("The catalog is empty.")
    return books


def write_books(books, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    fields = list(dict.fromkeys(key for book in books for key in book))
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(books)
