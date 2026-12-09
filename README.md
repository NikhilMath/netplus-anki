# Network+ N10-009 Anki deck (Cloze)

Living Anki deck for CompTIA Network+ N10-009, organized by course section (02–27).

- `cards.txt` — the master card list. One Cloze note per line, grouped under `## NN Section` headers.
- `build_deck.py` — builds an `.apkg` from `cards.txt` (stable IDs, so imports merge instead of duplicating).
- `.github/workflows/build.yml` — on every push, builds the full deck and attaches it to the **latest** release.
- `mac/anki_sync.py` — syncs once a day (it checks hourly until Anki is open, then stops for the day) and adds any new cards to Anki through AnkiConnect. It's add-only: it never edits or deletes, and it never re-adds a card you changed or deleted.

## One-time Mac setup
1. Import `Network+ N10-009.apkg` into Anki (from the latest release).
2. In Anki: Tools → Add-ons → Get Add-ons → code **2055492159** (AnkiConnect) → restart Anki.
3. In Terminal:
   ```
   mkdir -p ~/netplus-anki
   curl -o ~/netplus-anki/anki_sync.py https://raw.githubusercontent.com/NikhilMath/netplus-anki/main/mac/anki_sync.py
   curl -o ~/Library/LaunchAgents/com.nikhil.netplus-anki.plist https://raw.githubusercontent.com/NikhilMath/netplus-anki/main/mac/com.nikhil.netplus-anki.plist
   sed -i '' "s|REPLACE_ME|$USER|" ~/Library/LaunchAgents/com.nikhil.netplus-anki.plist
   launchctl load ~/Library/LaunchAgents/com.nikhil.netplus-anki.plist
   ```
4. Test it now: `python3 ~/netplus-anki/anki_sync.py --force`. The log is at `/tmp/netplus-anki.log`.
