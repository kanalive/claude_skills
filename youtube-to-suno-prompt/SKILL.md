---
name: youtube-to-suno-prompt
description: Given a YouTube or YouTube Music URL, understand the track's style and write a ready-to-paste Suno prompt. Use this skill whenever the user provides a YouTube URL and asks for music "like this", "similar to this", "in the style of this", or a Suno prompt for it — even if they don't explicitly say "Suno". The user pastes the output into Suno themselves; this skill never calls Suno or any third-party relay.
---

# YouTube → Suno Prompt Skill

Listen to a YouTube / YouTube Music track (via its public metadata), describe
the style in plain English, and produce a Suno-compatible prompt block the user
can copy into Suno's UI.

**This skill does not generate audio.** It stops at the prompt. The user runs
the generation themselves on suno.com.

## When to use

Trigger on any of these phrasings, even if the user doesn't say "Suno":

- "Write me a Suno prompt for this: `<youtube url>`"
- "What would I put in Suno to get something like this: `<youtube url>`"
- "Create a song similar to this: `<youtube url>`"
- "Make me something like this: `<youtube url>`"
- "I want music in the style of: `<youtube url>`"
- Any message combining a `youtube.com/watch?v=` or
  `music.youtube.com/watch?v=` URL with a request for new music or a prompt.

Also trigger when the user asks for music and *then* provides a reference URL
in a follow-up message.

## Prerequisites

- **Python dependencies:** `pip install -r requirements.txt` (yt-dlp only).
- No API tokens, no login, no network services besides YouTube.
- Run `fetch_metadata.py` from the skill root so relative paths work.

## Workflow

### Step 1 — Extract metadata

```bash
python scripts/fetch_metadata.py "<url>"
```

Parse the JSON. Expect fields: `title`, `artist`, `album`, `duration_sec`,
`yt_tags`, `description_excerpt`, `categories`, `url`.

If `{"error": "..."}` is returned: check the URL is a single-track
`watch?v=...` URL. Playlists are rejected by design.

### Step 2 — Describe the style back to the user

In **one or two sentences**, summarize: genre, instrumentation, mood, tempo.
Then ask the user to confirm or adjust.

> "That's a mid-tempo indie folk track — breathy female vocals, fingerpicked
> guitar, melancholic. Want me to match that exactly, or adjust anything
> (faster, instrumental, different mood)?"

Wait for the user's response. If they want to adjust, note the changes and
incorporate them in step 3.

### Step 3 — Translate to a Suno prompt

**Read `references/suno_style_guide.md` first.** It has the full vocabulary,
the artist-name rule, and worked examples.

Build three values:

1. **`prompt`** — natural-language sentence describing what the song *is*.
   2–4 sentences max. Must include at least one concrete instrument and one
   tempo hint.
2. **`tags`** — comma-separated descriptors covering genre, instrumentation,
   vocal character (or omit if instrumental), mood, tempo.
3. **`title`** — short, human-readable. Format: `Similar Vibe — <genre>`.

**CRITICAL: Never include the reference artist's name in `prompt` or `tags`.**
Suno's filter rejects prompts naming living artists. The `artist` field in the
metadata is a hint *for you*, not for the prompt. Describe the sound instead.

Decide whether to mark the prompt as instrumental based on whether the
reference has vocals (check `yt_tags` for "instrumental", or infer from the
style).

### Step 4 — Hand the prompt to the user

Output a single copy-pasteable block in this exact shape, then stop. Do **not**
call any generation API:

```
====== PASTE INTO SUNO (Custom mode) ======
Title:  <short title>
Style:  <comma,separated,tags>
Instrumental: yes | no

Prompt:
<natural-language prompt, 2–4 sentences>
===========================================
```

Follow the block with a one-line summary of the style and a short offer to
iterate:

> Style: mid-tempo indie folk, breathy female vocals, tape-saturated.
> Want me to adjust anything — tempo, mood, make it instrumental, or try a
> different reference?

If the user asks to iterate, regenerate the block with the adjustments and
hand it over again. The user pastes into Suno when they're happy.

## Error handling

| Symptom | Cause | Action |
|---|---|---|
| `fetch_metadata.py` errors on "playlist" | User pasted a playlist URL | Ask for a single-track `watch?v=...` URL. |
| `fetch_metadata.py` errors on age-restricted / region-locked | yt-dlp can't access the video | Ask the user for an alternative URL. |
| Metadata looks wrong (e.g., "artist" is a channel name) | YouTube entry isn't an official Music upload | Describe based on `title`, `yt_tags`, and `description_excerpt`, and confirm the style with the user before producing the prompt. |

## Notes

- The `artist` field from metadata is informational only. It helps you judge
  what descriptors to use, but must never appear in the prompt or tags.
- This skill is deliberately read-only: it calls YouTube (via yt-dlp) to read
  metadata and nothing else. No Suno relay, no third-party API, no audio
  generation. The user stays in control of what gets submitted.
- If the reference URL is clearly vocal-driven but the user wants
  instrumental (or vice versa), reflect that in the style summary *before*
  producing the prompt block, so they can confirm.
