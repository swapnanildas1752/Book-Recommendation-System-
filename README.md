# Book recommendation and cover generation

**Handong Wang**, **Swapnanil Das**, **Vijay Rajkumar Yadav**  
CIS 660 · Cleveland State University, USA

How well can a recommender match books using their content alone? We compared TF-IDF and Word2Vec on book descriptions, then used keywords to generate cover art with Stable Diffusion.

[Project slides](presentation/nlp-book-2-with-references.pdf) · [Recorded demo](demo/demo%20video.mov) · [Report](report/Report.doc)

## Sample output

The offline demo looks up *Coast: From the Air* in the included 500-title catalog. It ranks matches by cosine similarity on title words.

| Rank | Recommended title | Similarity |
| ---: | --- | ---: |
| 1 | Coast | 0.652 |
| 2 | The Western Coast | 0.440 |
| 3 | Coast: The Journey Continues | 0.371 |

```bash
python SourceCode/recommend.py 1100144 --top 3
```

### Generated cover concepts

I generated these covers locally with Stable Diffusion. The coastal covers pair with the query book and two recommendations above. The sci-fi cover is a separate prompt experiment.

**Cover setup.** Stable Diffusion 1.5 (`v1-5-pruned-emaonly.safetensors`) in AUTOMATIC1111. All four renders used DPM++ 2M with a Karras schedule, 20 steps, CFG 7, and 512 × 512 pixels. [See the prompts, seeds, and WebUI build](demo/covers/README.md).

| *Coast: From the Air* · Query book | *The Western Coast* · Recommendation |
| --- | --- |
| ![Watercolor aerial view of a coastline](demo/covers/coast-from-the-air.png) | ![Watercolor of a red-and-white lighthouse beside breaking waves](demo/covers/the-western-coast.png) |
| **Coast: The Journey Continues** · Recommendation | **Retro Sci-Fi** · Prompt experiment |
| ![A hiker on a coastal path overlooking the sea](demo/covers/coast-the-journey-continues.png) | ![A red figure floating above a forest beneath a bright moon](demo/covers/retro-sci-fi.png) |

<details>
<summary>View the original project screenshot and book covers</summary>

![Original book detail page showing Coast: From the Air and the recommended title Coast: The Journey Continues](demo/book-page.jpg)

This screenshot is from [slide 24 of the project presentation](presentation/nlp-book-2-with-references.pdf#page=24). The original gallery used description-based recommendations and experimental generated covers.

</details>

## Try a recommendation

The [sample catalog](SourceCode/catalog.csv) contains the 500 titles, IDs, ratings and publication years from our original ranking tables. The local demo uses title words by default. It also uses descriptions and keywords if you supply those columns.

From the repository root, use Python 3.11 and run the following commands.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python SourceCode/recommend.py 1100060 --top 3
```

For *Computer Processing of Remotely-Sensed Images*, the first match is *Classification Methods for Remotely Sensed Data*. The other two matches share the word “introduction”. This illustrates why the original experiments also used descriptions.

You can pass an exact title in quotes or a book ID. Use the ID to distinguish editions. A title with no shared terms returns no matches. Ratings and publication years only affect the catalog view.

## Browse locally

Open [the rankings](SourceCode/index.html) in a browser after downloading the repository. To generate detail pages with recommendations, run both commands below, then open `SourceCode/site/index.html`.

```bash
python SourceCode/recommend.py --export
python SourceCode/genMainHtml.py --csv SourceCode/data/catalog_recommendations.csv
```

The offline export uses `catalog_recommendations.csv`. The notebooks save their description-based results to a separate file.

For a different collection, add `--csv path/to/books.csv` to the first command. The required columns are `Id` and `Name`. Use unique IDs made of letters, digits, underscores or hyphens. Optional columns include `Description`, `keywords`, `Authors`, `Publisher`, `Rating` and `PublishYear`.

## How it works

- **Offline recommendations.** scikit-learn turns the included book titles into sparse TF-IDF vectors and ranks other books by cosine similarity. A custom catalog can add descriptions and keywords.
- **Coursework experiment.** The notebooks compare TF-IDF on keywords and metadata with averaged Word2Vec embeddings of book descriptions. The combined ranking averages the two cosine similarity scores. KeyBERT extracts keywords during preprocessing, and the Word2Vec run starts with Google News vectors.
- **Cover generation.** The optional Python script builds a prompt from the book metadata and sends it to the local AUTOMATIC1111 API. It saves the returned image as a PNG that the HTML gallery can display. The four cover concepts above were rendered with prompts entered directly in the WebUI.

## Original experiments

The [notebook guide](SourceCode/README.md) lists the additional data and dependencies. The research notebooks compared two similarity matrices for up to 5,000 descriptions and averaged the scores for a 500-book gallery. The smaller title demo above runs without those external files.

- [TF-IDF](SourceCode/sim_tfidf.ipynb) weights shared keywords and metadata.
- [Word2Vec](SourceCode/sim_word2vec.ipynb) averages word vectors for each description.
- [Combined recommendations](SourceCode/recommedation.ipynb) rank neighbors by the mean of the two cosine scores.
- [Cover generation](SourceCode/BookCover.py) sends a prompt to a local image server only when explicitly run. The notebook guide also describes a word cloud alternative.

Run `python -m unittest discover -s tests -v` to check ranking, catalog export, gallery links and cover handling. The tests use a simulated image server.

## License

The project code is licensed under the [GNU General Public License v3.0](LICENSE).
