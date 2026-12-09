#!/usr/bin/env python3
"""Pull new Network+ cards from GitHub into Anki (add-only).

Runs at most once a day (checked hourly so it catches a day when Anki is open).
Use --force to run again today.
Needs: Anki open with the AnkiConnect add-on (code 2055492159).
Never deletes or edits anything. A card is added only once: if you later edit or
delete it in Anki, it is remembered in ~/.netplus_anki_state.json and not re-added.
Standard library only.
"""
import datetime, hashlib, json, os, re, sys, urllib.request

REPO = os.environ.get("NETPLUS_REPO", "NikhilMath/netplus-anki")
URL = f"https://raw.githubusercontent.com/{REPO}/main/cards.txt"
ROOT, MODEL = "Network+ N10-009", "Network+ Cloze"
STATE = os.path.expanduser("~/.netplus_anki_state.json")
LAST = os.path.expanduser("~/.netplus_anki_last_run")  # date of last successful sync


def anki(action, **params):
    req = urllib.request.Request("http://127.0.0.1:8765",
        json.dumps({"action": action, "version": 6, "params": params}).encode())
    r = json.load(urllib.request.urlopen(req, timeout=10))
    if r.get("error"):
        raise RuntimeError(f"{action}: {r['error']}")
    return r["result"]


def parse(text):
    notes, deck = [], None
    for line in text.splitlines():
        line = line.strip()
        if not line or (line.startswith("#") and not line.startswith("##")) or line.startswith("### "):
            continue
        if line.startswith("## "):
            deck = line[3:].strip(); continue
        body, _, extra = line.partition("||")
        body = body.strip()
        if deck and re.search(r"\{\{c\d+::", body):
            notes.append((deck, body, extra.strip()))
    return notes


def main():
    today = datetime.date.today().isoformat()
    if "--force" not in sys.argv and os.path.exists(LAST) and open(LAST).read().strip() == today:
        return                         # already synced today
    try:
        anki("version")
    except Exception:
        print("Anki isn't open (or AnkiConnect isn't installed) — will try next time.")
        return
    if MODEL not in anki("modelNames"):
        sys.exit(f'Note type "{MODEL}" not found. Import "Network+ N10-009.apkg" once first.')

    cards = parse(urllib.request.urlopen(URL, timeout=20).read().decode("utf-8"))
    state = set(json.load(open(STATE))) if os.path.exists(STATE) else set()
    key = lambda t: hashlib.sha1(t.encode()).hexdigest()[:12]

    ids = anki("findNotes", query=f'"note:{MODEL}"')
    in_anki = {n["fields"]["Text"]["value"] for n in anki("notesInfo", notes=ids)} if ids else set()
    for _, t, _ in cards:              # cards already in Anki count as done
        if t in in_anki:
            state.add(key(t))

    todo = [c for c in cards if key(c[1]) not in state]
    for deck in {f"{ROOT}::{d}" for d, _, _ in todo}:
        anki("createDeck", deck=deck)
    added = 0
    for d, t, e in todo:
        anki("addNote", note={"deckName": f"{ROOT}::{d}", "modelName": MODEL,
             "fields": {"Text": t, "Extra": e},
             "tags": ["N10-009", "Section-" + d.split()[0], "from-github"],
             "options": {"allowDuplicate": False}})
        state.add(key(t)); added += 1

    json.dump(sorted(state), open(STATE, "w"))
    if added:
        try: anki("sync")              # push to AnkiWeb so your phone gets them
        except Exception: pass
    open(LAST, "w").write(today)
    print(f"{today}: added {added} new card(s).")


if __name__ == "__main__":
    main()
