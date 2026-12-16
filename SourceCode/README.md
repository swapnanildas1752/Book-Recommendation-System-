# Working with the book experiments

Start with the [500-title demo](../README.md) for an offline example. The original notebooks require additional files. Paths in this guide assume `SourceCode/` is the working directory.

## Description-based ranking

Activate the project environment, then run `python -m pip install -r requirements.txt` from this directory and start `jupyter lab`. The larger dataset, pretrained Google News vectors and model downloads are separate from the repository.

1. **Prepare the data.** Place `book1100k-1200k.csv` here and run [preprocess.ipynb](preprocess.ipynb) through the cell that writes `preprocess_book.csv`. The input columns are `Id`, `Name`, `Authors`, `ISBN`, `PublishYear`, `Publisher`, `Language`, `Description`, `Rating` and `pagesNumber`. KeyBERT may download its embedding model on first use. Later cells explore the data.
2. **Compute both matrices.** Run [sim_tfidf.ipynb](sim_tfidf.ipynb) and [sim_word2vec.ipynb](sim_word2vec.ipynb) on the same CSV in the same order. The second notebook needs `GoogleNews-vectors-negative300.bin` here. It initializes vocabulary entries by matching tokens and fine-tunes the vectors on book descriptions. The notebooks save `book_cosine_sim_tf.npy` and `book_cosine_sim_w2v.npy`, each with a `.sha256` file that records which catalog produced it.
3. **Combine scores.** Run [recommedation.ipynb](recommedation.ipynb). It checks that both matrices match the current catalog, selects the first 500 records, and writes `data/keywords_final.csv`. Regenerate both matrices if the input or row order changes, or if your earlier matrices lack a `.sha256` file. The offline title demo exports to `data/catalog_recommendations.csv`.
4. **Build the gallery.** Run `python genMainHtml.py` and open `site/index.html`. This generates the index and its detail pages together. Each row's `recommended_ids` must be a JSON array of IDs.

The earlier [keyword preparation](book_recsy.ipynb), [model exploration](model.ipynb) and [recommendation export](save_recomm.ipynb) notebooks document a separate experiment using `data/keywords.csv`. They have their own paths and example titles. Use the sequence above for the combined method.

## Optional covers

If you have a local Stable Diffusion WebUI with its API enabled at `127.0.0.1:7860`, the following commands generate one cover and rebuild the gallery. Raise `--limit` to request more. Each request needs time and memory on the machine running the server.

```bash
python BookCover.py --limit 1
python genMainHtml.py --csv data/keywords_final_with_images.csv
```

PNG covers stay under `data/generated_covers/`. To create JPEG copies, run `python renameImage.py`, then use `python genMainHtml.py --csv data/keywords_last_with_renamed_images.csv`. For a single prompt outside the gallery, run `python demo.py --prompt "A maritime atlas in watercolor"`.

For a word cloud without an image server, run [book_cover.ipynb](book_cover.ipynb), then `python genMainHtml.py --csv data/wordcloud_covers.csv`. Paths in the `image_path` column are relative to the CSV directory.

[Source code license](LICENSE)
