"""Export JPEG copies of generated covers while preserving the original images."""
import argparse
from pathlib import Path

from PIL import Image

from catalog import RENAMED, WITH_COVERS, read_books, write_books


def convert(source, output):
    if source.resolve() == output.resolve():
        raise ValueError("Choose a new output CSV.")
    books = read_books(source)
    folder = (source.parent / "generated_covers").resolve()
    for book in books:
        relative = book.get("image_path") or book.get("image path")
        if not relative or relative == "ERROR":
            continue
        image = (source.parent / relative).resolve()
        if not image.is_relative_to(folder):
            raise ValueError(f"Expected an image under {folder}")
        target = Path("cover") / (book["Id"] + ".jpg")
        destination = output.parent / target
        destination.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(image) as original:
            original.convert("RGB").save(destination, quality=92)
        book["image_path"] = target.as_posix()
    write_books(books, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=WITH_COVERS)
    parser.add_argument("--output", type=Path, default=RENAMED)
    args = parser.parse_args()
    try:
        convert(args.csv, args.output)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Saved {args.output}")
