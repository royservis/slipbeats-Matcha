# Slipbeats

Match a requested set list against your local DJ library, audition every version you own, pick the ones you want, and export the playlist to rekordbox. Runs locally on your Mac; nothing leaves the machine and no music files are moved or copied.

## Build the Mac app (for the DJ Mac mini)

1. Copy this whole folder to the Mac mini.
2. Double-click **`build-app.command`**. It needs Python 3.10 or newer once — if it can't find one, it tells you; install it from python.org (universal2 installer, ~40 MB) and run it again. The script then creates its own build environment, fetches the four packages it needs, makes the icon and builds `dist/Slipbeats.app` — two or three minutes.
3. Drag `Slipbeats.app` to Applications. First launch: right-click → Open (it's signed locally, not through Apple, so Gatekeeper asks once).

`Slipbeats.app` is self-contained: no Python or Terminal needed after the build. It opens in its own window, uses the standard macOS folder chooser, and keeps its index in `~/.slipbeats/` and playlists in `~/Slipbeats Playlists/`. Rebuild the same way after any code change.

## Run it without building (browser version)

Needs Python 3.10+ (macOS ships it; `xcode-select --install` if `python3` is missing).

1. Double-click `run.command` — or in Terminal: `cd` into this folder and `python3 -m slipbeats serve`.
2. Your browser opens at http://127.0.0.1:8765/.
3. First time: **Folders…** → add your music folder → **Add & scan now**. 47k tracks takes a few minutes; progress is shown in the header. Later scans only touch new/changed files.

The index lives in `~/.slipbeats/library.db`. Exports go to `~/Slipbeats Playlists/` (change with `--export-dir`).

## Use it

- **Requested songs** (left): paste one song per line, or **Open file…** / drop a CSV — DJ Event Planner exports (Request Type, Song, Artist, Comments) come in with Must play / Dedication tags and the client's notes, and songs listed in two sections are merged; Exportify CSVs bring durations. Lines like — `Artist - Title`, `Title by Artist`, tab-separated, or a CSV exported from Spotify with [Exportify](https://exportify.net) (Track Name / Artist Name(s) / Duration columns are used). Press **Match against library**.
- Each song is marked **exact / likely / possible / not found**. Click a song to see every version in your library (middle column). Weak matches are folded away at the bottom.
- **Versions** (middle): ▶ to audition, **0:45 / 1:30 / mid** buttons jump into the track so you can identify the version without sitting through the intro. **Add** puts it in the playlist — you can add several versions of the same song. The search box searches the whole library when the matcher misses.
- Keyboard: ↑↓ move between versions, ←→ between songs, **space** play/pause, **enter** add/remove, **j / l** skip back/forward 10 s.
- **Auto-pick**: straight after matching a new list, Slipbeats fills the playlist with one version per song: the version you picked for that song before → otherwise the one you've **played most in rekordbox** → never played → the **DJ Beats** version → otherwise the top candidate if it's an exact match. Play counts and DJ Beats only count among exact/likely matches, and if the request names a version (Extended, a remix…) only versions that carry it are considered. Each pick says why ("played 54×", "DJ Beats"); audition the others and swap as usual. Auto-picks aren't remembered as your choice — picking by hand is. The **Auto-pick** button under the song list re-runs it for anything not yet in the playlist.
- **Playlist** (right): drag to reorder, ✕ to remove, **Save** keeps it inside Slipbeats. Slipbeats remembers which version you picked for a song and floats it to the top next time ("your usual pick").

## Sections (sub-playlists)

Every playlist track can sit in a **section** — click the small badge under the artist (it shows the request type until you set one) to pick or create one, e.g. `Must play · before 7:30`. **Sections…** in the playlist footer offers *Suggest from client notes* (turns "not after 7:30pm", "after 10pm", "last song", "first dance" into sections automatically), bulk-assigning the tracks in the current song filter, or all tracks. **Sort by section** orders the playlist by them. On export, each section becomes its own playlist inside a folder (rekordbox xml) or its own `.m3u8`.

## rekordbox play counts

In rekordbox on the machine you DJ from: **File → Export Collection in xml format**. In Slipbeats: version number → *rekordbox play counts* → choose that file. Slipbeats streams it (a 48k-track export is ~500 MB and takes 10–20 s), matches each track to the index by path — or by file name + size if rekordbox knows it elsewhere — and stores only the counts. Re-export whenever you like; Slipbeats sees the newer file and re-reads it. It never writes to that file or to rekordbox's database.

## Getting it into rekordbox

**Export M3U8** → in rekordbox: *File → Import → Import Playlist*, choose the `.m3u8`. Simplest route.

**Export for rekordbox** (XML) → every export goes into one file, `~/Slipbeats Playlists/Slipbeats.xml` (same-named playlists are replaced). Once: in rekordbox *Preferences → Advanced → Database → rekordbox xml* → choose that file, and tick *rekordbox xml* under *Preferences → View → Layout*. After each export: refresh the *rekordbox xml* tree in the sidebar, right-click the playlist → *Import Playlist*. Carries order, sections as sub-playlists, and basic track info. Locations are written exactly as rekordbox writes them (NFC Unicode, same %-escaping), so it recognises files already in your collection. (Before v0.7 each export wrote its own `<name>.xml`, so rekordbox kept reading whichever file it was first pointed at.)

Both reference your existing files by absolute path. Slipbeats never writes into the rekordbox database itself.

To use a different xml file, set it under the version number → *rekordbox xml export* (a `.bak` backup is written each time). Don't point it at the collection export used for play counts — Slipbeats refuses that.

## Spotify links

Paste any public `open.spotify.com/playlist/…` or album link and press **Fetch** — no setup needed. Slipbeats reads Spotify's public embed page, which works for playlists you don't own and for Spotify's own editorial playlists. Its one limit: it stops at about 100 tracks. If you've also connected Spotify (below), Slipbeats reads playlists you own in full through the API, and for anything else it checks the real track count and tells you outright when the list was cut short ("100 of 147 — 47 missing").

## Spotify login (optional, one-off setup)

Only needed for full-length playlists you own and for **Missing songs → Spotify playlist**.

Spotify requires every integration to be registered, even a private one, and since 2026 a personal "development mode" app needs a Premium account and allows up to five users. That's fine for you.

1. developer.spotify.com/dashboard → log in → **Create app**. Any name. Redirect URI exactly `http://127.0.0.1:8765/spotify/callback`. Tick **Web API**. Save.
2. In the app's Settings copy the **Client ID**.
3. In Slipbeats: **Spotify…** → paste the Client ID → **Connect** → approve in the browser tab.

After that: paste any `open.spotify.com/playlist/…` or album link into the box above the text area and it fills the list (with durations, which sharpens the matching), and **Missing songs → Spotify playlist** creates a private playlist of the songs you don't have — handy for a record-pool shopping list.

Tokens live in `~/.slipbeats/spotify.json`. If the port 8765 is in use when the app starts it picks another port and the Spotify login will fail — quit whatever is using 8765 and relaunch.

## Updates

The version number lives in one place: `VERSION` in `slipbeats/__init__.py`. Releasing is:

1. bump `VERSION` (e.g. `0.4.1`), commit, `git push`;
2. GitHub Actions builds `Slipbeats.app` on an Apple-silicon runner and, because the version is new, publishes a **Release** `v0.4.1` with `Slipbeats-mac-arm64.zip` attached (a push without a version bump just rebuilds).

In the app, click the version number in the header (**v0.4.0**) → **Check for updates** → **Update & restart**. It downloads the release zip, swaps `Slipbeats.app` in place, and relaunches. It also checks quietly once a day and shows an **Update available** button in the header.

One-off setup, because the repo is private: in the same panel open *Update source*, enter `owner/slipbeats-matcha`, and paste a GitHub fine-grained token (github.com/settings/personal-access-tokens → Generate new token → Repository access: only this repo → Permissions → Contents: Read-only). It's stored in `~/.slipbeats/update.json`.

Manual route still works: download the zip from the Release or the Actions run, unzip, drag to Applications. Your index, saved playlists and logins live in `~/.slipbeats/` and `~/Slipbeats Playlists/`, so replacing the app loses nothing.

## Command line

```
python3 -m slipbeats index "/path/to/music"        # scan (incremental)
python3 -m slipbeats index "/path/to/music" --full # re-read every tag
python3 -m slipbeats match setlist.txt             # print matches
python3 -m slipbeats search "murder dancefloor"
python3 -m slipbeats serve --port 8765
```

## How matching works

Filenames and tags are parsed into artist / title / version / BPM, tolerant of `Feat.`/`Ft`/`feat`, `&` vs `and`, underscores standing in for apostrophes (`Don_t stop`), accents, `The` prefixes, trailing BPM numbers, `_PN` suffixes, and artist/title being the wrong way round in the file. Version words (Extended, Intro Clean, Dirty, Remix name…) are kept separate so they never count against a match, and instrumentals/acapellas are ranked down unless you asked for them. If the request includes a duration (Spotify CSV), tracks of the same length get a small boost.

## Known limits

- Spotify playlist *links* are not fetched directly (Spotify's 2026 developer-access rules make that awkward for a personal tool). Use Exportify → CSV and paste it in.
- Playback uses the browser's decoder: MP3, M4A/AAC, WAV and FLAC play in Chrome; AIFF plays in Safari. Anything the browser can't decode still indexes and exports fine.
- No waveform display yet.
