# youtube-to-suno-prompt

An Anthropic-format **Skill** that reads a YouTube or YouTube Music track's
public metadata, describes its style, and writes a ready-to-paste Suno prompt.

You run the generation yourself on suno.com. This skill never calls Suno and
never calls any third-party relay.

## What it does

```
User: "Write me a Suno prompt for this: https://music.youtube.com/watch?v=xxxx"

Claude (with this skill):
  1. Fetches the track's metadata (title, artist, genre tags, description).
  2. Describes the style back in plain English and asks you to confirm.
  3. Translates the style into a Suno-compatible prompt + style tags.
  4. Prints a copy-pasteable block you drop into Suno's Custom mode.
```

Everything happens in conversation — you can course-correct the style before
the prompt is written, and ask for iterations afterward.

## Install

Drop the `youtube-to-suno-prompt/` directory into your skills folder:

| Client | Location |
|---|---|
| Claude Desktop | `~/Library/Application Support/Claude/skills/` (macOS) or `%APPDATA%\Claude\skills\` (Windows) |
| Claude Code | `~/.claude/skills/` (or the skills dir your config points at) |
| Bella-style custom loader | Wherever your loader scans — the folder is self-contained. |

Then install the one Python dependency:

```bash
cd youtube-to-suno-prompt
pip install -r requirements.txt
```

## Configure

Nothing to configure. No API tokens, no login flows, no config files.

## Example trigger prompts

Any of these will trigger the skill if it's installed:

- "Write me a Suno prompt for this: `https://music.youtube.com/watch?v=xxxx`"
- "Create a song similar to this: `https://music.youtube.com/watch?v=xxxx`"
- "What would I type into Suno to get the vibe of `<url>`?"
- "Give me a Suno prompt like `<url>` but a bit more uptempo"

## How it works internally

One small Python script does the I/O; Claude does the style translation.

- `scripts/fetch_metadata.py` — `yt-dlp` wrapper. Prints metadata JSON.

The translation from "YouTube metadata" to "Suno prompt + style tags" stays
in the LLM, guided by `references/suno_style_guide.md`. That way you can
inspect and adjust the style in conversation before the prompt is written.

## Output shape

The skill ends by printing a single block you copy into Suno's Custom mode:

```
====== PASTE INTO SUNO (Custom mode) ======
Title:  Similar Vibe — Indie Folk
Style:  indie folk, fingerpicked guitar, brushed drums, female vocals, breathy, melancholic, mid-tempo, tape saturation, intimate
Instrumental: no

Prompt:
A mid-tempo indie folk ballad with breathy, close-mic'd female vocals over
fingerpicked acoustic guitar and sparse swells of slide guitar. Gentle
brushed drums enter halfway through; the mood stays melancholic and
confessional. Tape-saturated production, intimate and roomy.
===========================================
```

## Known limitations

- **No YouTube Music auth.** No listening history, liked-song ingestion, or
  playlist-based taste profiles. Strictly URL-in, prompt-out.
- **Suno's artist-name filter.** Suno rejects prompts that name living
  artists. This skill describes the sound instead of naming the artist — that's
  deliberate. The metadata output still includes the artist name as a separate
  field, for context only.
- **Playlists rejected.** Pass a single-track `watch?v=...` URL.
- **Age-restricted or region-locked videos** may fail metadata extraction;
  use an alternative URL.

## Troubleshooting

**`fetch_metadata.py` says "playlist".** You pasted a playlist URL. Open the
individual track and use its `watch?v=...` URL.

**Metadata's `artist` field looks wrong (e.g., a generic channel name).** The
video isn't an official YouTube Music upload. Use `title`, `yt_tags`, and
`description_excerpt` to describe the style, and confirm with Claude before
accepting the generated prompt.
