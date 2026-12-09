#!/bin/bash
# One-command setup for the Network+ Anki auto-sync. Safe to run more than once.
#   curl -fsSL https://raw.githubusercontent.com/NikhilMath/netplus-anki/main/mac/setup.sh | bash
set -e
RAW="https://raw.githubusercontent.com/NikhilMath/netplus-anki/main"
LOCAL_REPO="$HOME/Documents/05 Projects & Hobbies/Repos/netplus-anki"
DIR="$HOME/netplus-anki"
PLIST="$HOME/Library/LaunchAgents/com.nikhil.netplus-anki.plist"
say() { printf "\n\033[1;34m▶ %s\033[0m\n" "$1"; }

say "1/5  Updating your local repo"
if [ -d "$LOCAL_REPO/.git" ]; then
  git -C "$LOCAL_REPO" pull --ff-only || echo "   (couldn't pull — skipping, nothing else depends on it)"
else
  echo "   No git repo at $LOCAL_REPO — skipping."
fi

say "2/5  Installing the daily sync script"
mkdir -p "$DIR" "$HOME/Library/LaunchAgents"
curl -fsSL "$RAW/mac/anki_sync.py" -o "$DIR/anki_sync.py"
curl -fsSL "$RAW/mac/com.nikhil.netplus-anki.plist" | sed "s|/Users/REPLACE_ME|$HOME|" > "$PLIST"
launchctl unload "$PLIST" 2>/dev/null || true
launchctl load "$PLIST"
echo "   Scheduled: checks hourly, syncs once a day."

say "3/5  Importing the deck into Anki"
curl -fsSL "$RAW/Network%2B%20N10-009.apkg" -o "$DIR/Network+ N10-009.apkg"
open "$DIR/Network+ N10-009.apkg"
echo "   Anki is opening the deck. Click Import if it asks (re-importing never duplicates)."

ac_up() { curl -s -m 3 localhost:8765 -X POST -d '{"action":"version","version":6}' | grep -q '"result"'; }
if ! ac_up; then
  say "4/5  One manual step: install AnkiConnect"
  printf "2055492159" | pbcopy
  echo "   The add-on code is already copied to your clipboard."
  echo "   In Anki: Tools → Add-ons → Get Add-ons… → paste (⌘V) → OK → quit and reopen Anki."
  echo "   Waiting for it (up to 15 minutes)…"
  for i in $(seq 1 180); do ac_up && break; sleep 5; done
fi

say "5/5  First sync"
if ac_up; then
  /usr/bin/python3 "$DIR/anki_sync.py" --force
  echo; echo "✅ All set. New cards will show up in Anki once a day."
else
  echo "   AnkiConnect isn't responding yet. That's fine: once it's installed, the daily sync takes over."
fi
