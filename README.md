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
