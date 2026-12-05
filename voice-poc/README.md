# Posy voice audition POC

Status: voice selected and locked (`af_bella`). See `decision.md`.

Full-female audition (11 US + 4 UK) is in `auditions-full/`, with `manifest-full.json`. It is provided for comparison only; the locked voice does not change unless the user explicitly reselects.

Each `auditions/<voice>.wav` contains the same four frozen English VO lines, separated by short pauses:

1. `INTRO_04` — invitation to adventure
2. `TAVERN_01` — mischievous tavern remark
3. `COMBAT_01` — very short battle call
4. `SNEAK_01` — low-voice, denial of being scared

Candidates:

| Voice | Official note | What to listen for |
|---|---|---|
| `af_heart` | Highest official overall grade A | Warmth and clarity; likely safe default |
| `af_bella` | Fire trait, overall grade A- | More energy and edge |
| `af_nicole` | Headphones trait, overall grade B- | Softer, possibly more mature |
| `af_aoede` | Overall grade C+ | Brightness and lighter tone |
| `af_kore` | Overall grade C+ | Neutral youngfemale tone |
| `af_sarah` | Overall grade C+ | Another youngfemale reference |

Selection rule:

- Choose one fixed voice for Posy.
- Do not clone any real person's voice.
- Record chosen voice id, model version, seed, speed and text hashes in `manifest.json`.
- Generate 3–5 candidates per final line only after the voice is locked.
