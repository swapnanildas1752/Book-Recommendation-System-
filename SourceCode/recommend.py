"""Rank similar books using title text and any supplied descriptions or keywords."""
import argparse
import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer

from catalog import CATALOG, DEMO_RANKED, read_books, write_books


class Recommender:
    def __init__(self, books):
        self.books = books
        documents = [" ".join(book.get(field, "") for field in ("Name", "Description", "keywords"))
                     for book in books]
        self.matrix = TfidfVectorizer(stop_words="english", strip_accents="unicode").fit_transform(documents)

    def lookup(self, query):
        text = query.strip().casefold()
        for i, book in enumerate(self.books):
            if book["Id"] == query.strip():
                return i
        matches = [i for i, b in enumerate(self.books) if b["Name"].strip().casefold() == text]
        if not matches:
            raise ValueError(f"No matching title or ID for {query!r}. Check the input CSV.")
        if len(matches) > 1:
            ids = ", ".join(self.books[i]["Id"] for i in matches)
            raise ValueError(f"Multiple editions. Choose an ID from {ids}.")
        return matches[0]

    def similar(self, index, count=5):
        scores = (self.matrix[index] @ self.matrix.T).tocsr()
        hits = [(int(j), float(s)) for j, s in zip(scores.indices, scores.data) if j != index and s > 0]
        return sorted(hits, key=lambda pair: (-pair[1], pair[0]))[:count]

    def export(self, destination, count):
        result = []
        for i, book in enumerate(self.books):
            ids = [self.books[j]["Id"] for j, _ in self.similar(i, count)]
            result.append(dict(book, recommended_ids=json.dumps(ids)))
        write_books(result, destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("book", nargs="?", help="Exact title or ID")
    parser.add_argument("--csv", type=Path, default=CATALOG)
    parser.add_argument("--top", type=int, default=5)
    parser.add_argument("--export", type=Path, nargs="?", const=DEMO_RANKED, metavar="PATH",
                        help="Save recommendations for every ID.")
    args = parser.parse_args()
    if not (args.book or args.export) or args.top < 1:
        parser.error("Provide a title, an ID or --export and a positive --top.")
    try:
        model = Recommender(read_books(args.csv))
        if args.book:
            index = model.lookup(args.book)
            print(f"Similar to {model.books[index]['Name']}")
            matches = model.similar(index, args.top)
            if not matches:
                print("No other titles share indexed terms.")
            for j, score in matches:
                book = model.books[j]
                print(f"{score:.3f}  {book['Name']}  [{book['Id']}]")
        if args.export:
            if args.export.resolve() == args.csv.resolve():
                parser.error("Choose an export path different from the input CSV.")
            model.export(args.export, args.top)
            print(f"Wrote {len(model.books)} records to {args.export}")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
