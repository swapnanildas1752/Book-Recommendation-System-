"""Request optional covers from a locally running Stable Diffusion WebUI."""
import argparse
import base64
from io import BytesIO
from pathlib import Path

from PIL import Image
import requests

from catalog import RANKED, WITH_COVERS, read_books, write_books

ENDPOINT = "http://127.0.0.1:7860/sdapi/v1/txt2img"


def generate(prompt, output):
    payload = {
        "prompt": prompt,
        "negative_prompt": "low quality, blurry, distorted text, watermark",
        "steps": 30, "cfg_scale": 8, "width": 768, "height": 1152,
        "sampler_name": "DPM++ 2M Karras", "seed": -1,
    }
    response = requests.post(ENDPOINT, json=payload, timeout=(5, 300))
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, dict) or not isinstance(data.get("images"), list) or not data["images"]:
        raise ValueError("The local server did not return any images.")
    encoded = data["images"][0]
    if not isinstance(encoded, str):
        raise ValueError("Expected a base64 image from the local server.")
    contents = base64.b64decode(encoded.split(",", 1)[-1], validate=True)
    with Image.open(BytesIO(contents)) as image:
        output.parent.mkdir(parents=True, exist_ok=True)
        image.save(output, format="PNG")


def generate_covers(source, output, limit):
    if source.resolve() == output.resolve():
        raise ValueError("Choose a new output file for the cover paths.")
    books = read_books(source)
    for book in books[:limit]:
        target = Path("generated_covers") / (book["Id"] + ".png")
        topic = book.get("keywords") or book.get("Description") or book["Name"]
        prompt = f"Painted book cover for {book['Name']}. {topic[:300]}. Portrait format."
        generate(prompt, output.parent / target)
        book["image_path"] = target.as_posix()
        print(f"Saved {target}")
    write_books(books, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=RANKED)
    parser.add_argument("--output", type=Path, default=WITH_COVERS)
    parser.add_argument("--limit", type=int, default=1, help="Number of covers to request.")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    try:
        generate_covers(args.csv, args.output, args.limit)
    except (OSError, ValueError, requests.RequestException) as exc:
        parser.error(str(exc))
