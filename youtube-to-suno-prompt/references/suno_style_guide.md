# Suno Style Guide

Reference for translating YouTube metadata into a Suno-compatible prompt and
style tags. Claude should read this before building the `prompt`, `tags`, and
`title` values that go into the copy-pasteable Suno block.

---

## 1. The artist-name rule (non-negotiable)

**Suno's content filter rejects prompts that name living artists.** The request
silently fails or returns a filtered output.

- ❌ Wrong: `"in the style of Phoebe Bridgers"`
- ❌ Wrong: `"a Radiohead-style guitar line"`
- ❌ Wrong: `"Billie Eilish vocals"`
- ✅ Right: Describe what the artist *sounds like*.
  `"breathy female vocals, sparse fingerpicked guitar, melancholic indie folk,
  mid-tempo"`

The metadata JSON includes `artist` as a separate field so you can *see* the
reference, but **never paste it into the generation prompt or the tags.** If
the API returns a filter error mentioning the artist, the prompt leaked —
rewrite descriptively and retry once.

Classical composers and other historical (non-living) figures are generally
accepted, but it's safer to describe the sound than to lean on the name.

---

## 2. Style tag vocabulary

Suno responds best to **comma-separated descriptors** that cover five axes.
Include at least one descriptor from each of axes 1, 2, and 3.

### Axis 1 — Genre

`indie folk`, `indie rock`, `alt rock`, `shoegaze`, `dream pop`, `synthwave`,
`vaporwave`, `lo-fi hip hop`, `boom bap`, `trap`, `drill`, `afrobeats`,
`bossa nova`, `j-pop`, `k-pop`, `city pop`, `disco`, `funk`, `soul`, `r&b`,
`neo-soul`, `gospel`, `country`, `americana`, `bluegrass`, `celtic`,
`ambient`, `drone`, `IDM`, `glitch`, `techno`, `house`, `deep house`,
`dnb`, `jungle`, `dubstep`, `garage`, `post-rock`, `post-punk`, `no wave`,
`math rock`, `emo`, `pop-punk`, `metalcore`, `black metal`, `doom metal`,
`progressive rock`, `jazz fusion`, `smooth jazz`, `bebop`, `cool jazz`,
`baroque pop`, `chamber pop`, `orchestral`, `cinematic`.

### Axis 2 — Instrumentation

`fingerpicked guitar`, `strummed acoustic`, `distorted electric`,
`clean telecaster`, `slide guitar`, `banjo`, `mandolin`,
`upright bass`, `fretless bass`, `synth bass`,
`analog synths`, `modular synths`, `mellotron`, `rhodes`, `wurlitzer`,
`hammond organ`, `grand piano`, `felted piano`,
`brushed drums`, `four-on-the-floor kick`, `boom-bap drums`, `trap hats`,
`drum machine`, `drum programming`, `live percussion`,
`strings`, `cello`, `violin`, `horn section`, `trumpet`, `saxophone`,
`choir`, `vocal harmonies`, `field recording samples`.

### Axis 3 — Vocal character (omit if the track is instrumental)

Register: `male vocals`, `female vocals`, `androgynous vocals`,
`child vocals`.
Style: `breathy`, `whispered`, `belted`, `crooning`, `spoken word`, `rapped`,
`autotuned`, `processed`, `pitched-down`, `layered harmonies`, `falsetto`,
`head voice`, `chest voice`, `raspy`, `smooth`.

### Axis 4 — Mood

`melancholic`, `euphoric`, `brooding`, `tense`, `peaceful`, `nostalgic`,
`triumphant`, `dreamy`, `ominous`, `playful`, `cathartic`, `desolate`,
`yearning`, `hypnotic`, `urgent`, `sensual`.

### Axis 5 — Tempo / production

Tempo: `slow`, `mid-tempo`, `uptempo`, `fast`, or explicit BPM like `140bpm`.
Production: `lo-fi`, `hi-fi`, `dry`, `reverb-heavy`, `tape saturation`,
`cassette hiss`, `vinyl crackle`, `cinematic`, `wall-of-sound`, `intimate`,
`roomy`, `close-mic'd`, `wide stereo`.

---

## 3. Length and structure hints

- Put structure tags **in the lyrics block** (custom mode), not the prompt:
  `[Verse]`, `[Chorus]`, `[Pre-Chorus]`, `[Bridge]`, `[Outro]`, `[Instrumental]`.
  v1 of this skill uses non-custom mode, so structure tags don't apply
  directly — but you can hint at structure in the prompt ("a two-minute
  build from quiet verse to full-band chorus").
- Keep the prompt under ~200 words. Longer prompts aren't read more carefully;
  they're summarized internally.
- Track-length caps depend on the Suno model the user picks (v4 ≈ 4 min, v5 ≈
  8 min as of this writing). That's a concern when the user hits "Create" in
  Suno, not when writing the prompt — no need to encode it here.

---

## 4. Common failure modes

1. **Abstract-only prompts generate vague slop.** `"ethereal vibes only"` or
   `"sad music"` produces bland, averaged output. Always include at least one
   concrete instrument and one tempo/mood descriptor.
2. **Over-stuffing genre tags.** Mixing six genres ("indie folk meets trap meets
   baroque pop meets dnb") confuses the model. Pick one primary genre plus one
   modifier at most.
3. **Naming a living artist.** See section 1.
4. **Describing a *specific song* instead of a sound.** Suno can't copy a song;
   it can only match descriptors. Extract what makes the reference sound the
   way it does, don't reference the song itself.
5. **Forgetting vocal gender when the reference has vocals.** Without a hint,
   Suno will pick arbitrarily, often wrong.
6. **Including time-of-day or seasonal language.** `"autumn morning music"`
   tends to get parsed literally and weirdly. Translate it into mood +
   production: `"warm, nostalgic, tape saturation, mid-tempo"`.

---

## 5. Worked examples

### Example A — melancholic indie folk

**YouTube metadata:**
```json
{
  "title": "Motion Sickness",
  "artist": "Phoebe Bridgers",
  "album": "Stranger in the Alps",
  "duration_sec": 244,
  "yt_tags": ["indie folk", "singer-songwriter"],
  "categories": ["Music"]
}
```

**Translated prompt (non-custom mode):**
> A mid-tempo indie folk ballad with breathy, close-mic'd female vocals over
> fingerpicked acoustic guitar and sparse swells of slide guitar. Gentle
> brushed drums enter halfway through; the mood stays melancholic and
> confessional. Tape-saturated production, intimate and roomy.

**Style tags:**
`indie folk, fingerpicked guitar, slide guitar, brushed drums, female vocals, breathy, melancholic, mid-tempo, tape saturation, intimate`

**Title:** `Similar Vibe — Indie Folk`

---

### Example B — synthwave / retrowave

**YouTube metadata:**
```json
{
  "title": "Nightcall",
  "artist": "Kavinsky",
  "album": "OutRun",
  "duration_sec": 254,
  "yt_tags": ["synthwave", "french electronic"],
  "categories": ["Music"]
}
```

**Translated prompt:**
> An 80s-inspired synthwave track at ~100bpm with pulsing analog synth bass,
> shimmering arpeggios, gated-reverb drums, and a pitched-down male vocal
> that feels more spoken than sung. Dreamy, nocturnal mood. Wide stereo,
> reverb-heavy, cinematic.

**Style tags:**
`synthwave, analog synths, synth bass, gated reverb drums, male vocals, pitched-down, dreamy, nocturnal, 100bpm, reverb-heavy, cinematic, wide stereo`

**Title:** `Similar Vibe — Synthwave`

---

### Example C — lo-fi hip hop (instrumental)

**YouTube metadata:**
```json
{
  "title": "affection",
  "artist": "jinsang",
  "duration_sec": 124,
  "yt_tags": ["lo-fi hip hop", "chillhop", "beats to study to"],
  "categories": ["Music"]
}
```

**Translated prompt (mark Instrumental: yes in the Suno block):**
> A short, looping lo-fi hip hop instrumental at ~80bpm. Dusty boom-bap drums
> with swing, warm felted-piano chords sampled through a tape machine, muted
> upright bass, vinyl crackle throughout. Nostalgic, peaceful, late-night
> study mood. No vocals.

**Style tags:**
`lo-fi hip hop, boom-bap drums, felted piano, upright bass, vinyl crackle, tape saturation, nostalgic, peaceful, 80bpm, instrumental`

**Title:** `Similar Vibe — Lo-Fi`

---

### Example D — euphoric dance

**YouTube metadata:**
```json
{
  "title": "One More Time",
  "artist": "Daft Punk",
  "album": "Discovery",
  "duration_sec": 320,
  "yt_tags": ["french house", "dance"],
  "categories": ["Music"]
}
```

**Translated prompt:**
> A euphoric French house track at 123bpm, four-on-the-floor kick, filtered
> disco sample loops, chopped vocal stabs, side-chained pads that pump with
> the kick. Layered autotuned male vocal hook on the chorus. Bright, loud,
> wall-of-sound production built for a big room.

**Style tags:**
`french house, disco sample, four-on-the-floor kick, sidechained pads, male vocals, autotuned, euphoric, 123bpm, wall-of-sound, bright`

**Title:** `Similar Vibe — French House`

---

## 6. Quick checklist before handing the prompt block to the user

- [ ] No artist or band name anywhere in the prompt or the tags.
- [ ] At least one concrete instrument in the tags.
- [ ] A tempo hint (descriptor or BPM).
- [ ] A vocal-character hint if vocals are wanted; `Instrumental: yes` in the
      block otherwise.
- [ ] A mood word.
- [ ] Title is short and human-readable.
- [ ] Tags are comma-separated, not sentence-cased.
