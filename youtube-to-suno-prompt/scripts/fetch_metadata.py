#!/usr/bin/env python3
"""Fetch YouTube / YouTube Music metadata as JSON.

Usage:
    python fetch_metadata.py "<youtube or music.youtube.com url>"

Prints a JSON object to stdout. On error, prints {"error": "..."} and exits 1.
"""

from __future__ import annotations

import json
import sys
from typing import Any

# On Windows the default stdout codec is cp1252, which rejects many characters
# that appear in YouTube descriptions (emoji, CJK, etc.). Force UTF-8 so the
# JSON output is always encodable.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def _first_non_empty(info: dict[str, Any], *keys: str) -> str | None:
    for key in keys:
        value = info.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def _artist_from_info(info: dict[str, Any]) -> str | None:
    # yt-dlp's field naming varies between youtube.com and music.youtube.com.
    # Music.youtube.com tracks typically populate `artist`/`creator`; regular
    # videos fall back to `uploader` (often "<Channel> - Topic" on auto-uploads).
    artist = _first_non_empty(info, "artist", "creator", "track_artist")
    if artist:
        return artist

    uploader = _first_non_empty(info, "uploader", "channel")
    if uploader:
        # Strip "- Topic" suffix that YouTube Music auto-generated channels use.
        suffix = " - Topic"
        if uploader.endswith(suffix):
            uploader = uploader[: -len(suffix)].strip()
        return uploader
    return None


def fetch(url: str) -> dict[str, Any]:
    try:
        from yt_dlp import YoutubeDL
    except ImportError as exc:
        raise RuntimeError(
            "yt-dlp is not installed. Run: pip install -r requirements.txt"
        ) from exc

    opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "extract_flat": False,
        # Don't fetch the full playlist if a playlist URL is passed; this flag
        # asks yt-dlp to only resolve the single track when possible.
        "noplaylist": True,
    }

    with YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)

    if not isinstance(info, dict):
        raise RuntimeError("yt-dlp returned no metadata")

    # If a playlist was given, yt-dlp returns an `entries` list. Refuse it —
    # the skill is single-track by design.
    if info.get("_type") == "playlist" or "entries" in info:
        raise RuntimeError(
            "URL resolved to a playlist. Please provide a single-track watch URL."
        )

    title = _first_non_empty(info, "track", "title") or ""
    artist = _artist_from_info(info) or ""
    album = _first_non_empty(info, "album") or ""
    duration = info.get("duration")
    duration_sec = int(duration) if isinstance(duration, (int, float)) else None

    raw_tags = info.get("tags") or []
    if isinstance(raw_tags, list):
        yt_tags = [t for t in raw_tags if isinstance(t, str) and t.strip()]
    else:
        yt_tags = []

    raw_categories = info.get("categories") or []
    if isinstance(raw_categories, list):
        categories = [c for c in raw_categories if isinstance(c, str) and c.strip()]
    else:
        categories = []

    description = info.get("description") or ""
    if not isinstance(description, str):
        description = ""
    description_excerpt = description[:500]

    return {
        "title": title,
        "artist": artist,
        "album": album,
        "duration_sec": duration_sec,
        "yt_tags": yt_tags,
        "description_excerpt": description_excerpt,
        "categories": categories,
        "url": url,
    }


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(
            json.dumps({"error": "usage: fetch_metadata.py <youtube_url>"}),
            flush=True,
        )
        return 1

    url = argv[1]
    try:
        payload = fetch(url)
    except Exception as exc:  # noqa: BLE001 — surface any failure as JSON error
        print(json.dumps({"error": str(exc)}), flush=True)
        return 1

    print(json.dumps(payload, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
