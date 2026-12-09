# Network+ N10-009 Anki deck (Cloze)

Living Anki deck for CompTIA Network+ N10-009, organized by course section (02–27).

- `cards.txt` — the master card list. One Cloze note per line, grouped under `## NN Section` headers.
- `build_deck.py` — builds an `.apkg` from `cards.txt` (stable IDs, so imports merge instead of duplicating).
- `.github/workflows/build.yml` — on every push, builds the full deck and attaches it to the **latest** release.
- `mac/anki_sync.py` — syncs once a day (it checks hourly until Anki is open, then stops for the day) and adds any new cards to Anki through AnkiConnect. It's add-only: it never edits or deletes, and it never re-adds a card you changed or deleted.

## One-time Mac setup
Paste this into Terminal:
```
curl -fsSL https://raw.githubusercontent.com/NikhilMath/netplus-anki/main/mac/setup.sh | bash
```
It pulls this repo, imports the deck, schedules the daily sync, copies the AnkiConnect add-on code (2055492159) to your clipboard, and runs the first sync. The only manual step is pasting that code into Anki (Tools → Add-ons → Get Add-ons).

To sync right now instead of waiting a day: `python3 ~/netplus-anki/anki_sync.py --force`
