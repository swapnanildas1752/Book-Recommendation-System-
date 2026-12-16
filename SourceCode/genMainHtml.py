"""Generate an index and detail pages in one pass."""
import argparse
from html import escape
from pathlib import Path

from catalog import RANKED, ROOT, read_books

from genPageHtml import build_pages, document


def ranking(books, *, links=True):
    """Include both original rankings without referring to absent detail pages."""
    def value(book, field):
        try:
            return float(book.get(field, ""))
        except (ValueError, TypeError):
            return float("-inf")

    rows = []
    for book in sorted(books, key=lambda b: value(b, "Rating"), reverse=True):
        key = book["Id"]
        title = escape(book["Name"])
        if links:
            title = f'<a href="page/{key}.html">{title}</a>'
        rating = escape(book.get("Rating") or "—")
        year = escape(book.get("PublishYear") or "—")
        rows.append(f'<tr id="book-{key}"><td>{title}</td><td>{rating}</td><td>{year}</td></tr>')
    summary = f"{len(rows):,} titles"
    if links:
        summary += " · Select a book to see its recommendations."
    else:
        summary += " · Original project rankings. Use the Python demo to generate recommendations."
    body = (
        f'<h1>Book rankings</h1><p class="note">{summary}</p>'
        '<p><button id="rating" type="button">Highest rated</button> '
        '<button id="year" type="button">Newest first</button></p>'
        '<table><thead><tr><th>Title</th><th>Rating</th><th>Year</th></tr></thead><tbody>\n'
        + "\n".join(rows) + """
</tbody></table>
<script>
const table = document.querySelector('tbody');
function rank(column) {
  const rows = Array.from(table.rows);
  const score = row => Number(row.cells[column].textContent) || 0;
  rows.sort((a, b) => score(b) - score(a));
  table.append(...rows);
}
document.getElementById('rating').onclick = () => rank(1);
document.getElementById('year').onclick = () => rank(2);
</script>"""
    )
    return document("Book rankings", body)


def build_site(books, source, site):
    build_pages(books, source, site)
    (site / "index.html").write_text(ranking(books), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=RANKED)
    parser.add_argument("--output", type=Path, default=ROOT / "site")
    args = parser.parse_args()
    if args.output.resolve() == ROOT:
        parser.error("Choose a separate output directory to preserve the original rankings.")
    try:
        build_site(read_books(args.csv), args.csv, args.output)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Open {args.output / 'index.html'}")


if __name__ == "__main__":
    main()
