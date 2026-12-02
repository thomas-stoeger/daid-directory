# Directory of GenAI disclosures — release v0.2

Articles in PubMed Central (open-access articles and author manuscripts, as obtained on 12 June 2026)
whose full text states that generative AI was used, or that it was not. 171,359 entries.

* `directory_molab.py` — a marimo notebook to explore the directory; open it on
  [molab](https://molab.marimo.io) or run `uvx marimo run --sandbox directory_molab.py`.
  It reads the files below from this folder.
* `disclosures.parquet` — one row per entry; `data_dictionary.md` describes every column.
* `denominators.csv` — articles and entries by year, collection and kind of article.
* `denominators_publishers.csv` — the same by year and publisher, where a publisher is counted with
  its imprints and the publishers it owns.
* `tools.csv` — the names behind the tool ids in `disclosures.parquet`.
* `vocabulary.yaml` — the search terms and tool names (version 2026.11.27).

The statements were found and classified by a program with fixed rules; the results have not yet
been compared with labels made by people. The text of a statement belongs to the article's authors
and is included only where the article's license permits sharing an excerpt.
