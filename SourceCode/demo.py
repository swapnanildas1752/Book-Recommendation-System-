"""Try one cover prompt against the local image server."""
import argparse
from pathlib import Path

import requests

from BookCover import generate
from catalog import DATA

PROMPT = (
    "A vertical book cover in classical oil painting style, featuring a golden "
    "Christian cross intertwined with the caduceus symbol, Hebrew and Latin ancient "
    "scripts in the background, dramatic warm lighting, intricate detail."
)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", default=PROMPT)
    parser.add_argument("--output", type=Path, default=DATA / "judeochristian_book_cover.png")
    args = parser.parse_args()
    if args.output.suffix.lower() != ".png":
        parser.error("Choose a .png output file.")
    try:
        generate(args.prompt, args.output)
    except (OSError, ValueError, requests.RequestException) as exc:
        parser.error(str(exc))
    print(f"Saved {args.output}")
