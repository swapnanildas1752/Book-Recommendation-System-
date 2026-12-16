"""Build local detail pages from the recommendations CSV."""
from html import escape
import json
import shutil


STYLE = """
:root{color-scheme:light dark;--accent:#126260;--line:#c7d8d4;--muted:#536563}
@media(prefers-color-scheme:dark){:root{--accent:#88dad1;--line:#35514e;--muted:#b7cbca}}
body{font:1rem/1.55 system-ui,sans-serif;max-width:64rem;padding:2rem 5%;margin:auto}
a{color:var(--accent);text-underline-offset:.2em}h1,h2{font-family:Georgia,serif;line-height:1.2}
h1{font-size:clamp(1.65rem,5vw,2.5rem)}p{max-width:68ch}small,.note{color:var(--muted)}
img{max-width:35%;height:auto;float:right;margin:1em 0 2em 1.5em}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{padding:.6em .45em;text-align:left;border-bottom:1px solid var(--line);overflow-wrap:anywhere}
th{position:sticky;top:0;background:Canvas}td+td,th+th{text-align:right;white-space:nowrap}
td:first-child{width:72%}li{margin-bottom:.65em}h2{clear:both;padding-top:1.2rem}
@media(max-width:36rem){body{padding:1rem 4%}table{font-size:.88rem}td:first-child{width:60%}}
"""


def document(title, body):
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{escape(title)}</title><style>{STYLE}</style></head>\n'
        f'<body><main>{body}</main></body></html>\n'
    )


def recommendations(book):
    try:
        ids = json.loads(book.get("recommended_ids") or "[]")
    except json.JSONDecodeError as exc:
        raise ValueError(f"Expected a JSON array of IDs for {book['Id']}") from exc
    if not isinstance(ids, list) or any(type(key) not in (str, int) for key in ids):
        raise ValueError(f"Invalid recommendation IDs for {book['Id']}")
    return [str(key) for key in ids]


def cover_image(book, source, site):
    relative = book.get("image_path") or book.get("image path")
    if not relative:
        return ""
    path = (source.parent / relative).resolve()
    if not path.is_relative_to(source.parent.resolve()) or not path.is_file():
        return ""
    if path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
        return ""
    folder = site / "cover"
    folder.mkdir(exist_ok=True)
    dest = folder / (book["Id"] + path.suffix.lower())
    if path != dest.resolve():
        shutil.copyfile(path, dest)
    return f'<img src="../cover/{dest.name}" alt="Cover for {escape(book["Name"])}">'


def build_pages(books, source, site):
    by_id = {book["Id"]: book for book in books}
    folder = site / "page"
    folder.mkdir(parents=True, exist_ok=True)
    for book in books:
        key = book["Id"]
        links = []
        for other in recommendations(book):
            if other in by_id and other != key:
                links.append(f'<li><a href="{other}.html">{escape(by_id[other]["Name"])}</a></li>')
        details = [escape(book[field]) for field in ("Authors", "Publisher", "PublishYear") if book.get(field)]
        if book.get("Rating"):
            details.append("Rating " + escape(book["Rating"]))
        body = (
            f'<a href="../index.html#book-{key}">← Back to catalog</a>'
            + cover_image(book, source, site)
            + f'<h1>{escape(book["Name"])}</h1><p class="note">{" · ".join(details)}</p>'
            + f'<p>{escape(book.get("Description", ""))}</p>'
        )
        if links:
            body += '<h2>Recommended books</h2><ol>' + "".join(links) + "</ol>"
        else:
            body += "<p>No recommendations available for this title.</p>"
        (folder / f"{key}.html").write_text(document(book["Name"], body), encoding="utf-8")


if __name__ == "__main__":
    from genMainHtml import main
    main()
