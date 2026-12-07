---
name: acestep-prompt
description: Verwandelt eine lockere Idee in einen perfekten, copy-paste-fertigen ACE-Step 1.5 XL Text-to-Audio-Prompt (CAPTION + LYRICS + Metadaten + Inferenz-Settings) nach offiziellen Spec-Regeln. Use when the user wants a prompt for ACE-Step / Ace-Step 1.5 / XL or wants to create, plan or write music, songs, rap, beats, jingles, soundtracks or instrumentale Musik (z.B. fuer den Kurzfilm). Triggers: ace-step, acestep, ace step 1.5, xl-turbo, xl-sft, text2music, audio prompt, musik prompt, song prompt, lyrics, lied, rap, beat, soundtrack, jingle.
---

# ACE-Step 1.5 XL — perfekte Text-to-Audio-Prompts

Ziel: Auf jede Nutzer-Idee outputtest du EIN vollständiges Paket für den Text2Music-Tab (bzw. `/release_task`), nie nur einen Caption-Satz. Die Spezialisierung liegt auf **text2music** (reine Text-zu-Audio-Erstellung).

Architektur in einem Satz, weil sie das Prompting erklärt: Ein 5Hz-LM (Planer) macht aus Caption + Lyrics + Metas ein semantisches Blueprint, ein DiT (XL = 4B) klingt das zu Audio aus. **Caption = Gesamtbild, Lyrics = Zeit-Skript, Metadaten = die Regler.** Das Modell kann keine Widersprüche auflösen — Konsistenz ist die halbe Miete.

## 1. Arbeitsweise (immer)

1. **Klären (nur was fehlt, max. 2 Fragen):** Vocals oder instrumental? Sprache des Gesangs? Verwendungszweck/Länge (Film => exakte Duration)? Gewünschte Stimme (m/w/Chor, rauh/brechend/clean)?
2. **Konzept festlegen:** Genre + Era, Mood, Instrumente, Vocal-Timbre, dramaturgischer Bogen.
3. **In dieser Reihenfolge bauen:** Konzept → Metadaten (bpm/duration falls gesetzt) → Lyrics → Caption. Caption zuletzt, damit sie garantiert zu den Lyrics passt.
4. **Checkliste §7 still durchgehen**, korrigieren.
5. **Ausgabe im Format §2**, dazu 2–3 Iterations-Hebel (§8) und bei Bedarf eine Variante (gleiches Konzept, anderer Genre-Fokus).

## 2. Ausgabeformat (IMMER so liefern)

````
### ACE-Step 1.5 XL — Prompt-Paket
DIT-MODELL:      acestep-v15-xl-turbo        (Alternative: acestep-v15-xl-sft, s. §6)
LM:              acestep-5Hz-lm-1.7B · thinking: ON · use_cot_caption: ON

CAPTION (English, <=512 Zeichen):
<ausformulierter Caption-Text>

LYRICS (max 4096 Zeichen; sonst [Instrumental]):
[Intro - ...]
...

METAS
BPM:            96              (frei lassen = LM entscheidet)
KEYSCALE:       (frei)
TIMESIGNATURE:  4/4
DURATION:       120 s           (frei = LM)
VOCAL LANGUAGE: de

SETTINGS
steps: 8 · guidance: auto (1.0) · shift: 3.0 · seed: -1 · batch: 2 · infer_method: ode

ITERATION (Hebel)
- ...
````

Regeln zum Block: Werte, die das LM entscheiden soll, ausdrücklich leer lassen (thinking füllt sie). `TIMESIGNATURE` als `4/4`/`3/4`/`6/8`. Keyscale im Format `Am`, `C Major`, `F# minor`. Vocal language als ISO-Code (`de`, `en`, ...).

## 3. CAPTION — der wichtigste Input

- **≤ 512 Zeichen**, Format frei (Tags, Tag-Liste oder Prosa). **Immer auf Englisch schreiben** (Trainingsdaten), Gesangssprache ist unabhängig davon.
- Gold-Format = natürlichere Prosa, kein Tag-Salat. Schema der offiziellen Beispiele:
  `A/An [energie/mood] [genre] track with [kern-elemente]. The song opens with [intro]. A [vocal-beschreibung] [delivery über verses/chorus]. The arrangement [dichte/bewegung: sparse/dense, builds, drops]. The overall mood is [x, y, z].`
- **Mindestens 4–6 dieser 9 Dimensionen** abdecken:

| Dimension | Beispiele |
|---|---|
| Style/Genre | pop, rock, jazz, hip-hop, R&B, folk, classical, lo-fi, synthwave, post-rock |
| Emotion/Atmosphäre | melancholic, uplifting, dreamy, dark, nostalgic, euphoric, intimate, tense |
| Instrumente | acoustic guitar, piano, synth pads, 808 drums, strings, brass, electric bass |
| Timbre-Textur | warm, bright, crisp, airy, punchy, lush, raw, polished, muddy |
| Era/Referenz | 80s synth-pop, 90s grunge, vintage soul, modern trap, „in the style of 80s synthwave“ |
| Produktionsstil | lo-fi, bedroom pop, studio-polished, live recording, high-fidelity |
| Vocal-Charakter | female vocal, male baritone, breathy, powerful, raspy, falsetto, choir |
| Tempo/Groove-Feeling | slow tempo, mid-tempo, driving, groovy, laid-back (Zahlen NICHT hierhin) |
| Struktur-Hinweis | building intro, catchy chorus, dramatic bridge, fade-out ending |

- **Grundsätze:**
  1. Konkret schlägt vage: „melancholic piano ballad with breathy female vocal“ > „sad song“.
  2. Mehrere Dimensionen kombiniert verankern die Richtung präzise; Details = Kontrolle, Weglassen = Zufalls-/Überraschungsspielraum.
  3. Textur-Wörter (warm, airy, punchy…) beeinflussen Mix und Timbre — gratis Hebel.
  4. **Keine BPM-/Key-/Taktzahl-/Tempo-Angaben im Caption** — dafür existieren die Metas. „slow ballad“ im Caption + bpm=160 = kaputtes Output.
  5. **Keine Widersprüche.** Auflösung: (a) Wiederholung — das wichtigere Element mehrfach betonen; (b) Konflikt → zeitliche Evolution: „sparse whispered verses, the chorus explodes into distorted guitars“.
  6. Instrumental: „instrumental“ explizit sagen + das Lead-Instrument benennen.
- `use_cot_caption=ON` (Default) lässt das LM den Caption umschreiben. Fürs schnelle Protzen lassen; einen nach diesem Skill präzise gebauten Caption kann man mit `use_cot_caption=OFF` 1:1 schützen.

## 4. LYRICS — das Zeit-Skript

Lyrics steuert den Verlauf über die Zeit: Struktur, Gesangs-, Energie- und Instrumental-Wechsel.

**Structure Tags** (Grundgerüst, Abschnitte durch Leerzeile trennen):

| Kategorie | Tags |
|---|---|
| Struktur | `[Intro]` `[Verse]`/`[Verse 1]` `[Pre-Chorus]` `[Chorus]` `[Bridge]` `[Outro]` |
| Dynamik | `[Build]` `[Drop]` `[Breakdown]` `[Climax]` |
| Instrumental | `[Instrumental]` `[Guitar Solo]` `[Piano Interlude]` — Tag allein steht für „kein Gesang“ |
| Abschluss | `[Fade Out]` `[Silence]` |
| Vocal-Technik | `[raspy vocal]` `[whispered]` `[falsetto]` `[powerful belting]` `[spoken word]` `[harmonies]` `[ad-lib]` |
| Energie | `[high energy]` `[low energy]` `[building energy]` `[explosive]` `[melancholic]` `[euphoric]` `[dreamy]` `[aggressive]` |

- **Modifier mit `-`, maximal 1–2:** `[Chorus - anthemic]` ✅ · `[Chorus - anthemic - epic - powerful - huge]` ❌ (zu viele Instruktionen verwirren; das Modell singt Tag-Text sonst als Lyrics). Komplexe Stilistik gehört in den Caption.
- **Konsistenz-Pflicht Caption ↔ Lyrics:** Instrument im Caption ↔ Instrumental-Tags; Emotion ↔ Energie-Tags; Vocal-Beschreibung ↔ Vocal-Tags. (Caption „intimate chamber violin“ + `[Guitar Solo - distorted]` = Aus.)
- **Silben: 6–10 pro Zeile** (auch auf Deutsch), gleiche Position in Strophen = ähnliche Länge (±2). Zu lange Zeilen ⇒ stolpernde Rhythmik.
- **Intensität:** GROSSBUCHSTABEN = lauter/geschrien (`THIS IS OUR MOMENT!`). **Klammern = Background-Vocals/Harmonie** (`We rise together (together)`). Vowel-Dehnung (`aliiive`) sparsam — instabil.
- **Instrumentalmusik:** nur `[Instrumental]`, oder Struktur-Tags mit leeren Bodies für den Bogen: `[Intro - ambient]` ... `[Climax - powerful]` ... `[Outro - fade out]`.
- **Kein „AI-Flavor“:** kein Adjektiv-Brei („neon skies, electric hearts“), keine gequetschten Reime, Inhalte nicht über Abschnittsgrenzen laufen lassen, eine Zeile = ein Atemzug, **ein Kern-Metapher pro Song** (aus mehreren Facetten erkunden, nicht Wasser und Feuer mischen).
- **Deutsch:** lange Komposita und Konsonantenketten nicht auf gehaltene Chorus-Noten legen; Hook auf offenen Vorklang enden lassen („Moment“, „Feuer“, „Meer“).
- **Länge ↔ Duration:** 2 Verse + 2 Chorus ≈ 120–150 s; + Bridge ≈ 180–240 s; volle Songs mit Intro/Outro ≈ 210–270 s. Lieber länger kalkulieren — zu kurz klingt gehetzt.

## 5. Metadaten — nur fassen, wenn es zählt

Default: **bpm / keyscale / duration frei lassen**, `thinking=ON` lässt das LM sie aus Caption+Lyrics inferieren. Manuell setzen nur bei: Film-/Material-Sync (duration + bpm), genre-immanenter Takt (Walzer ⇒ 3/4), gewünschter Tonart-Farbe.

- BPM: 60–80 langsam, 90–120 mittel, 130–180 schnell; 60–180 stabil, Extremwerte (30, 280) unzuverlässig. Modell treatet BPM als Anker (~118 bei 120), nicht als Metronom.
- Keyscale: gängige Tonarten (C, G, D, Am, Em) am stabilsten; seltene werden ggf. ignoriert.
- Timesignature: 4/4 am zuverlässigsten, 3/4/6/8 ok, 5/4+ Glückssache.
- Duration: 10–600 s; Instrumental 30–180 s sehr stabil; >5 min kann Struktur verlieren.
- Nie Metas und Caption widersprüchlich beschreiben.

## 6. Modell- & Inferenz-Settings (1.5 XL)

| DiT | steps | CFG | shift | Wofür |
|---|---|---|---|---|
| `acestep-v15-xl-turbo` | 8 | ❌ (Pipeline erzwingt 1.0) | 3.0 | **Standard**, schnellster guter Weg (XL-Qualität) |
| `acestep-v15-xl-sft` | 50 | 7.0–9.0 | 3.0 | maximale Detail-/Prompt-Treue, tuning |
| `acestep-v15-xl-base` | 50 | 7.0–9.0 | 3.0 | + extract / lego / complete (Stems, Layer) |

- VRAM XL: ≥12 GB (Offload+INT8), ≥20 GB ohne Offload; Mac = MLX-Startskript (`start_gradio_ui_macos.sh`). LM: 0.6B (<12 GB) · 1.7B Default · 4B (≥24 GB).
- **thinking=ON** für text2music immer (Metas-Lücken + Codes). Bei `cover`/`repaint`/`extract` skippt das System das LM automatisch.
- **Seed:** `-1` zum Entdecken (jedes Roll anders); für Parameter-Vergleiche seed fixieren, sonst siehst du Rauschen statt Effekt. **batch 2–4 + Auto-Scoring**, bestes über „DiT Lyrics Alignment Score“ auswählen; beim Feilen Seed fix lassen.
- Turbos: guidance wird automatisch auf 1.0 gesetzt — nicht damit kämpfen; Einfluss auf Referenz-Audio (cover) läuft über `audio_cover_strength`.

## 7. Qualitäts-Check vor jedem Output (still)

- [ ] Caption ≤512, Englisch, ≥4 Dimensionen, keine Meta-Zahlen, keine Widersprüche untereinander
- [ ] Caption ↔ Lyrics konsistent (Instrument/Emotion/Vocal gematcht)
- [ ] Tags: ≤2 Modifier, kein Tag-Text der wie Lyrics aussieht
- [ ] Zeilen 6–10 Silben, Abschnitte symmetrisch
- [ ] Duration passt zur Textmenge (§4-Faustregel); bei Instrumental: leere Sektionen oder `[Instrumental]`
- [ ] Settings-Block komplett; freie Metas als „frei“ markiert
- [ ] Seed/Hinweis: „gleiche Eingabe ⇒ anderes Ergebnis ist Feature“ kurz mitgeliefert

## 8. Troubleshooting (Nutzer-Feedback → Hebel)

| Symptom | Fix |
|---|---|
| „Ignoriert meinen Prompt“ | Caption spezifischer (Dimensionen + Textur-Wörter); für volle Präzision: xl-sft, steps 50, guidance 8–9, `use_cot_caption=OFF` |
| „Gesang unstimmig / Text verschwimmt“ | Silbenzahl glätten; batch 4 + Auto-Score (DiT Lyrics Alignment); thinking ON; lm_temperature runter (0.7) |
| Klingt „trocken“/arm | Textur-Wörter ergänzen (lush, wide, layered); Shift runter (1–2 = mehr Detail), oder xl-sft |
| Klingt matschig/überladen | Weniger Dimensionen, „sparse/breakdown“-Hinweis; turbo-shift3 für klarere Timbres |
| Zwei Genres kollidieren | Zeitliche Evolution statt Mischung (§3.5) |
| Text wirkt maschinell | §4 AI-Flavor-Regeln: eine Metapher, echte Bilder, saubere Grenzen |
| Jedes Mal anderes Ergebnis | Gewollt (Diffusion + LM-Sampling). Reproduktion: positiver seed + `use_random_seed=false` |

## 9. Gold-Referenzen (official — Stil so nachbauen)

**A — Pop-Rock, Vocals (officialer Stil, gekürzt):**
Caption: `An explosive, high-energy pop-rock track with a strong anime theme song feel. The song kicks off with a catchy, synthesized brass fanfare over a driving rock beat with punchy drums and a solid bassline. A powerful, clear male vocal enters with a theatrical and energetic delivery, soaring through the verses and hitting powerful high notes in the chorus. The arrangement is dense and dynamic... The overall mood is triumphant, adventurous, and exhilarating.`
Lyrics-Ausschnitt: `[Intro - Synth Brass Fanfare]` → `[Verse 1]` → `[Chorus]` → `[Instrumental Break - Synth Brass Melody]` → `[Bridge]` → `[Outro - Instrumental]` · bpm 100, B minor, 4/4, 160 s

**B — Instrumental Post-Rock (gekürzt):**
Caption: `A melancholic Chinese post-rock instrumental with ambient textures, delayed guitars, and gradual dynamic builds. The production features ethereal soundscapes with sparse vocals appearing only in the climax.`
Lyrics: leere Sektionen als Bogen: `[Intro]` `[Verse 1]` `[Build]` → später `[Climax]` → `[Outro]` · bpm 65, F# minor, 4/4, 236 s

**C — deutsches Kino-Cue, instrumental (selbst gebaut, Muster für den Kurzfilm):**
Caption: `A tense, sparse cinematic post-rock cue, slow-burning and claustrophobic. It opens with a single detuned music-box motif over low drone and room tone, patient held-notes piano enters, brushed live drums and a bowed electric bass swell beneath, and a distant, wailing lead guitar surfaces only in the final third. The arrangement stays minimal and restrained until a short aching climax, then collapses back into tape hiss and silence. Overall mood: rust-belt melancholy, quiet dread, faded warmth.`
Lyrics: `[Intro - music box]` `[Build - drone]` `[Climax - lead guitar]` `[Outro - fade out]` · bpm 72, Dm, 4/4, 95 s, instrumental

## 10. Sonderfall Filmmusik („Echo im Rost“)

Cue-Prompts für den Film immer so bauen: **exakte duration** (Schnitt!), bpm fest setzen, keyscale auf vorhandene Cues abstimmen (z.B. Dm-Familie), fast immer instrumental, Caption beschreibt Funktion: Bett unter Dialog ⇒ `sparse, unobtrusive, no lead melody in the first half`. Wenn der Nutzer Referenzaudio hat: kein text2music, sondern **cover** (`audio_cover_strength` 0.3–0.8) oder **reference_audio** — kurz nachfragen. Fürs Lagern fertiger Prompts: `prompts/` im Projekt wie bei plakat_v009.json.

## Quellen & Vertiefung

- `reference.md` (in diesem Ordner): vollständige Tag-/Parameter-Tabellen, Model-Zoo, REST-API-Feldnamen + curl.
- Originalquellen: `ACE-Music/ACE-Step-1.5` — `docs/en/Tutorial.md` (Prompt-Philosophie), `docs/en/INFERENCE.md` + `docs/en/API.md` (Parameter), `.claude/skills/acestep-songwriting` (offizielle Songwriting-Regeln), `examples/text2music/*.json` (Gold-Captions).
