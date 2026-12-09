"""Build the Network+ N10-009 Cloze deck from cards.txt.

Usage:  python3 build_deck.py cards.txt out.apkg [--skip-from old_cards.txt]

--skip-from builds an add-only update pack: only notes NOT in old_cards.txt are included,
so importing it can never overwrite or delete anything already in Anki.

The IDs below are FIXED forever. Because the note type, deck names and note GUIDs
(derived from the card text) never change, any .apkg built with this script merges
into the same deck in Anki: new notes are added, existing notes keep their review history.
"""
import re, sys, hashlib, genanki

MODEL_ID = 1733000009            # never change
ROOT = "Network+ N10-009"
DECK_ID_BASE = 1733000100        # deck ids derived from subdeck name, never change

CSS = """
.card { font-family: -apple-system, Segoe UI, Roboto, sans-serif; font-size: 22px;
        text-align: center; color: #1d2733; background: #f7f9fc; line-height: 1.45; }
.cloze { font-weight: bold; color: #0a66c2; }
.nightMode .cloze { color: #6cb6ff; }
.extra { margin-top: 18px; font-size: 17px; color: #5b6b7d; border-top: 1px solid #d5dde6; padding-top: 10px; }
.tag { font-size: 13px; color: #8a99aa; margin-bottom: 14px; }
"""

MODEL = genanki.Model(
    MODEL_ID, "Network+ Cloze",
    fields=[{"name": "Text"}, {"name": "Extra"}],
    templates=[{
        "name": "Cloze",
        "qfmt": '<div class="tag">{{Subdeck}}</div>{{cloze:Text}}',
        "afmt": '<div class="tag">{{Subdeck}}</div>{{cloze:Text}}'
                '{{#Extra}}<div class="extra">{{Extra}}</div>{{/Extra}}',
    }],
    css=CSS, model_type=genanki.Model.CLOZE)


def deck_id(name):
    return DECK_ID_BASE + int(hashlib.md5(name.encode()).hexdigest()[:7], 16)


def parse(path):
    notes, deck, tag = [], None, None
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        line = raw.strip()
        if not line or (line.startswith("#") and not line.startswith("##")):
            continue
        if line.startswith("### "):
            tag = line[4:].strip().replace(" ", "-")
            continue
        if line.startswith("## "):
            deck, tag = line[3:].strip(), None
            continue
        if deck is None:
            sys.exit(f"line {n}: card before any '## subdeck' header")
        text, _, extra = line.partition("||")
        text, extra = text.strip(), extra.strip()
        if not re.search(r"\{\{c\d+::", text):
            sys.exit(f"line {n}: no cloze deletion found: {text[:60]}")
        tags = ["N10-009", "Section-" + deck.split()[0]]
        if tag:
            tags.append(tag)
        notes.append((deck, text, extra, tags))
    return notes


def build(notes, out):
    decks = {}
    for deck, text, extra, tags in notes:
        full = f"{ROOT}::{deck}"
        d = decks.setdefault(full, genanki.Deck(deck_id(full), full))
        d.add_note(genanki.Note(model=MODEL, fields=[text, extra], tags=tags,
                                guid=genanki.guid_for(text)))
    genanki.Package(list(decks.values())).write_to_file(out)
    return {k: len(v.notes) for k, v in decks.items()}


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    notes = parse(src)
    if "--skip-from" in sys.argv:
        old = {t for _, t, _, _ in parse(sys.argv[sys.argv.index("--skip-from") + 1])}
        notes = [n for n in notes if n[1] not in old]
        if not notes:
            sys.exit("no new cards to add")
    counts = build(notes, out)
    for k, v in counts.items():
        print(f"{v:4d}  {k}")
    print(f"{sum(counts.values()):4d}  notes total")
