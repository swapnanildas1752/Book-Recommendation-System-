"""Record the catalog used to build each research notebook's similarity matrix."""
from hashlib import sha256
from pathlib import Path

import numpy as np


def read_similarity_catalog(path="preprocess_book.csv"):
    import pandas as pd

    catalog = pd.read_csv(path, nrows=5000, dtype={"Id": str})
    if catalog.empty or catalog["Id"].isna().any() or not catalog["Id"].is_unique:
        raise ValueError("Expected a nonempty catalog with a unique Id per book.")
    content = catalog.to_csv(index=False, lineterminator="\n").encode("utf-8")
    return catalog, sha256(content).hexdigest()


def save_similarity(path, matrix, catalog_signature):
    path = Path(path)
    signature = path.with_suffix(".sha256")
    # An interrupted export leaves the matrix without a signature.
    signature.unlink(missing_ok=True)
    np.save(path, matrix, allow_pickle=False)
    signature.write_text(catalog_signature + "\n", encoding="ascii")


def load_similarity(path, catalog_signature, size):
    path = Path(path)
    signature = path.with_suffix(".sha256")
    if not signature.is_file() or signature.read_text(encoding="ascii").strip() != catalog_signature:
        raise ValueError(f"Rebuild {path.name} from the current preprocessed catalog.")
    matrix = np.load(path, mmap_mode="r", allow_pickle=False)
    if matrix.shape != (size, size):
        raise ValueError(f"Unexpected dimensions in {path.name}. Rebuild the matrix.")
    return matrix
