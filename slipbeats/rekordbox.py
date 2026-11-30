"""Read-only use of rekordbox's own files: play counts from a collection export, and
Location strings written the way rekordbox writes them.

The collection export is File → Export Collection in xml format. For a 48k-track library it is
around 500 MB (every beat-grid marker is in it), so it is streamed, never loaded whole.
"""
from __future__ import annotations

import os
import re
import sqlite3
import threading
import time
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote, unquote

PREFIX = "file://localhost"
# Characters rekordbox 7 leaves unescaped in Location (checked against a real 7.2.20 export):
# ! # $ ( ) + , : ; = ? @ ~ stay as they are; space & ' [ ] and all non-ASCII are %-escaped
# with lower-case hex; text is NFC (é is one character, not e + combining accent).
_SAFE = "/!#$()+,:;=@~*?"


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def to_location(path: str) -> str:
    enc = quote(nfc(path), safe=_SAFE)
    return PREFIX + re.sub(r"%[0-9A-F]{2}", lambda m: m.group(0).lower(), enc)


def from_location(loc: str) -> str:
    if loc.startswith(PREFIX):
        loc = loc[len(PREFIX):]
    elif loc.startswith("file://"):
        loc = loc[len("file://"):]
    return nfc(unquote(loc))


def path_key(path: str) -> str:
    """Comparison key for a file path: NFC and case-folded (APFS is case-insensitive by default)."""
    return nfc(path).casefold()


def iter_collection(xml_path: str | Path):
    """Yield (path, play_count, size) for every track in a rekordbox collection export.
    Streams the file and discards each track (and its beat grid) once read."""
    coll = None
    for ev, el in ET.iterparse(str(xml_path), events=("start", "end")):
        if ev == "start":
            if el.tag == "COLLECTION":
                coll = el
            continue
        if el.tag == "TRACK" and el.get("Location") is not None:
            try:
                plays = int(el.get("PlayCount") or 0)
            except ValueError:
                plays = 0
            try:
                size = int(el.get("Size") or 0)
            except ValueError:
                size = 0
            yield from_location(el.get("Location")), plays, size
            el.clear()
            if coll is not None:
                coll.clear()   # drop the emptied TRACK elements too
        elif el.tag == "COLLECTION":
            break               # playlists follow; nothing else is needed


def import_play_counts(con: sqlite3.Connection, xml_path: str | Path, lock: threading.Lock | None = None) -> dict:
    """Replace the rb_plays table from a collection export. Tracks are matched to the index by
    full path; if rekordbox knows the file under a different folder, by file name + size."""
    xml_path = Path(xml_path).expanduser()
    if not xml_path.is_file():
        raise FileNotFoundError(f"Not found: {xml_path}")
    rows = con.execute("SELECT t.id, t.rel_path, t.filename, t.size, r.path AS root, r.export_path "
                       "FROM tracks t JOIN roots r ON r.id=t.root_id WHERE t.missing=0").fetchall()
    by_path: dict[str, int] = {}
    by_name_size: dict[tuple[str, int], int] = {}
    for r in rows:
        for base in filter(None, (r["root"], r["export_path"])):
            by_path[path_key(os.path.join(base, r["rel_path"]))] = r["id"]
        by_name_size[(path_key(r["filename"]), r["size"] or 0)] = r["id"]

    total = played = matched = 0
    plays_by_id: dict[int, int] = {}
    unmatched: list[str] = []
    for path, plays, size in iter_collection(xml_path):
        total += 1
        if plays <= 0:
            continue
        played += 1
        tid = by_path.get(path_key(path)) or by_name_size.get((path_key(os.path.basename(path)), size))
        if tid is None:
            if len(unmatched) < 50:
                unmatched.append(path)
            continue
        matched += 1
        plays_by_id[tid] = max(plays, plays_by_id.get(tid, 0))
    if total == 0:
        raise ValueError("No tracks found — is this a rekordbox collection export (File → Export Collection in xml format)?")

    def write():
        con.execute("DELETE FROM rb_plays")
        con.executemany("INSERT INTO rb_plays(track_id, plays) VALUES (?,?)", list(plays_by_id.items()))
        con.commit()
    if lock:
        with lock:
            write()
    else:
        write()
    return dict(path=str(xml_path), mtime=xml_path.stat().st_mtime, imported_at=time.time(),
                tracks=total, played=played, matched=matched, unmatched_played=played - matched,
                unmatched_sample=unmatched[:10])
