# LOKA • first source audit

Run from this directory with Python 3.12+ and uv.

    uv sync --locked
    uv run python loka.py
    uv run pytest -q
    uv run jupyter lab explore.ipynb

The build replaces the four generated tables in loka.sqlite. Edit data/sample.json to curate new records. Each claim is [subject ID, predicate, object ID, passage ID]. Multiple passages may support the same claim. Keep edition-specific locators and separate IDs for namesakes.

This manual sample uses the opening of Sauti’s enumeration in Adi Parva XXXV. Read the preceding question and response for the scope of the list. The excerpts are anchors, not complete context. listed_as records membership in that enumeration. It does not assign game traits or equate every snake with a Nāga. born_before records relative birth order only.

Next, compare the opening list with Gutenberg 15474, record the second edition’s locators independently and review spelling differences before expanding the corpus. See data/sources.json for access and reuse notes. No commercial clearance is implied.

## Volume 1 • offline exploration

The original download is local and excluded from Git. On a fresh checkout run

    curl -fLsS https://www.gutenberg.org/cache/epub/15474/pg15474.txt -o data/pg15474.txt
    uv run python corpus.py
    uv run python corpus.py Vasuki
    uv run pytest -q

Open graph.html locally. The build checks the original bytes against data/checksum before replacing the generated volume.sqlite index and graph. Book, printed section and local blank-line block number identify passages. Blocks include subheadings. Front matter and endnotes are excluded. Sabha Parva skips LXVII in this file. Do not infer missing text from numbering alone.

### Working taxonomy

Use individual, group, place, realm, event, concept and attribute as separate entity kinds. Keep source, passage and mention separate from entities. A mention becomes a canonical individual only after identity review. Reserve member_of, parent_of, located_in, participates_in and has_attribute for supported claims. Keep game mechanics out of this corpus.

The current two rules cover only Adi XXXV and CXVII. listed_as links a mention to the serpent list, son_of is provisional, and listed_before connects neighboring extracted entries only. The 102 son candidates disagree with the text's 100. Review repeated Karna and Mahavahu, Duhsala, adjacent names without punctuation and the serpent entry Kamvala Aswatara. Do not publish the candidates as verified genealogy. The two source sites share transcription history and matching excerpts are not independent corroboration.

## Phase 3 • What is a Nāga in this edition?

In Adi Parva CCXVI, Ulupi identifies her father Kauravya as a Nāga of Airavata’s lineage. The narrator describes him as king of the Nāgas. Section III mentions a region associated with the Nāgas. These passages give us a community, a lineage and a place. They do not establish a universal appearance, lifespan or set of powers.

After building the volume, run `uv run python profile_export.py` to regenerate [the offline game profile](naga.json) from [the ontology](data/ontology.json). A locator such as pg15474:I:CCXVI:4 means Gutenberg 15474, book I, section CCXVI, fourth local block. Each relationship has typed endpoints and a checked text anchor. Anchors prove the passage is present, not that an interpretation is definitive. The six group records are vocabulary entries, not six complete profiles. Unknown attributes are intentionally unassigned. The Airavata lineage reference remains separate from the serpent list.

## Phase 4 • Review and reproduce

Run `uv run python audit.py` to regenerate [the review queue](REVIEW.md). Run `uv run pytest -q` after downloading the source to include both integration tests. Without the download those tests skip. The MIT license covers project code. The third-party editions retain their own terms. The source download, generated databases and local passage viewer stay outside Git.

## Week 2 • candidate explorer

After building volume.sqlite, run `uv run python knowledge.py` for term counts and `uv run python profiles.py` to generate local profiles.json and profiles.html. Open the HTML offline. Select a name, inspect the source context and follow linked targets. Offsets are zero-based, end-exclusive Unicode character positions in normalized blocks.

Capitalization is a discovery heuristic. Fourteen manually mapped search labels cover selected English, IAST and Devanagari forms. This is not general Sanskrit translation or identity resolution. Homonyms, tree names and ordinary capitalized words may match. Only outgoing matches from four narrow English patterns are shown. Scores indicate epithets (1), explicit relations (2), or explicit relations with a recognized target (3). They are not probabilities. No candidate is automatically promoted.

Optional: with Ollama serving qwen2.5-coder:7b locally, run `uv run python local_review.py` for one structured classification example. Agreement on this prompted example is not an accuracy benchmark. The model never writes to the curated graph.

## Week 3 • local passage desk

Run `uv sync --locked`, build volume.sqlite as above, then run `uv run uvicorn api:app --host 127.0.0.1 --port 8765`. Visit http://127.0.0.1:8765/ or /docs. Keep this unauthenticated service on loopback.

Search builds a 96-component truncated SVD index in memory on first use. It combines latent similarity with TF-IDF. Restart after rebuilding the corpus. Scores rank passages and do not measure truth. Graph traversal uses undirected distance and returns directed claims from naga.json only.

POST /ask?q=... returns source text. One curated Ulupi family question has a dedicated evidence lookup. Other questions use optional local Ollama qwen2.5-coder:7b to select a passage or abstain. Selection can be wrong. Search results remain available when the model is offline. Locators open the full local block.
