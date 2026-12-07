# ACE-Step 1.5 XL — Referenz (Parameter, Modelle, API)

Ergänzung zu SKILL.md. Quellen: `ACE-Music/ACE-Step-1.5` @ main — `docs/en/Tutorial.md`, `docs/en/INFERENCE.md`, `docs/en/API.md`, `.claude/skills/acestep{,-songwriting}/SKILL.md`, `examples/text2music/*.json`; HF: `ACE-Step/acestep-v15-xl-{base,sft,turbo}`, `ACE-Step/Ace-Step1.5`. Stand: 2026-12.

## Model-Zoo

**DiT (Executor).** XL = 4B-Parameter-DiT (~9 GB bf16 vs. ~4.7 GB beim 2B), gleiche Aufgaben, nur bessere Qualität. Benötigt ≥12 GB VRAM (mit Offload+INT8) bzw. ≥20 GB ohne Offload. Zu 100 % kompatibel mit allen LM-Modellen.

| DiT | steps | CFG | Referenz-Audio | text2music | cover | repaint | extract | lego | complete | Qualität |
|---|---|---|---|---|---|---|---|---|---|---|
| `acestep-v15-xl-turbo` | 8 | ❌ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | Very High |
| `acestep-v15-xl-sft` | 50 | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | Very High |
| `acestep-v15-xl-base` | 50 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | High + alle Aufgaben |
| `acestep-v15-turbo` (2B) | 8 | ❌ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | Very High |
| `acestep-v15-sft` (2B) | 50 | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | High |
| `acestep-v15-base` (2B) | 50 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | Medium, maximale Plastizität (LoRA-Basis) |

Turbo-Varianten (2B): `turbo` (Joint-Distillation shift 1–3, ausgewogen), `turbo-shift1` (mehr Detail, schwächere Semantik), `turbo-shift3` (klarere Timbres, „trocken“), `turbo-continuous` (experimentell, shift 1–5 frei).

**LM (Planer, optional).** Gleiche Daten, nur mehr Wissen/Gedächtnis mit Größe.

| LM | Basis | Wann |
|---|---|---|
| kein LM | — | `thinking=off`; du planst selbst (cover/repaint) |
| `acestep-5Hz-lm-0.6B` | Qwen3-0.6B | <8–12 GB, schnelles Prototyping |
| `acestep-5Hz-lm-1.7B` | Qwen3-1.7B | **Default** (8–16/20 GB) |
| `acestep-5Hz-lm-4B` | Qwen3-4B | ≥24 GB, beste Long-Tail-Styles |

VRAM-Tiers: ≤6 GB = 2B-turbo ohne LM (INT8+Offload) · 6–8 GB + 0.6B(pt) · 8–16 GB + 0.6B/1.7B(vllm) · 16–20 GB XL-turbo nur mit Offload · 20–24 GB XL turbo/sft · ≥24 GB XL sft/base + 4B LM. Mac (Apple Silicon): MLX-Backend, `start_gradio_ui_macos.sh`.

## DiT-Hyperparameter

| Parameter | Default | Bereich | Hinweis |
|---|---|---|---|
| `inference_steps` | 8 | turbo 1–20 (8), base/sft bis 200 (32–64) | mehr = feiner, langsamer |
| `guidance_scale` | 7.0 | 1.0–15.0 | nur base/sft; turbo wird **automatisch auf 1.0 gesetzt**; typisch 5–9 |
| `shift` | 1.0 (API-UI: 3.0) | 1.0–5.0 | groß = frühe Struktur/Semantik, klein = mehr Detail; **für turbo 3.0 empfohlen** |
| `use_adg` | false | — | Adaptive Dual Guidance, nur base |
| `cfg_interval_start/end` | 0.0/1.0 | 0–1 | CFG nur in diesem Denoise-Fenster |
| `infer_method` | ode | ode/sde | sde = zusätzliches Rauschen/Varianz |
| `timesteps` | null | Liste 1.0→0.0 | überschreibt steps+shift; z.B. `0.97,0.76,0.615,0.5,0.395,0.28,0.18,0.085,0` |
| `seed` | -1 | — | >0 = reproduzierbar |
| `audio_cover_strength` | 1.0 | 0–1 | Einfluss von src_audio/codes; 0.2 für Style-Transfer |
| `repainting_start/end` | 0/-1 | Sekunden | repaint/lego; Bereich 3–90 s |
| `chunk_mask_mode` | auto | auto/explicit | explicit = exaktes Zeitfenster als Maske |

## LM-Hyperparameter

| Parameter | Default | Hinweis |
|---|---|---|
| `thinking` | true | LM generiert Codes; **bei cover/repaint/extract automatisch ignoriert** |
| `lm_temperature` | 0.85 | höher = kreativer (Diversität 0.9–1.1), niedriger = stabiler (0.7) |
| `lm_cfg_scale` | 2.0 (API: 2.5) | >1 aktiviert LM-CFG auf Prompt-Treue |
| `lm_top_k` / `lm_top_p` | 0 / 0.9 | 0 bzw. 1 = aus |
| `lm_negative_prompt` | „NO USER INPUT“ | was das LM nicht generieren soll |
| `use_cot_metas` | true | BPM/Key/Duration automatisch inferieren |
| `use_cot_caption` | true | Caption per CoT umschreiben (präzise Captions ggf. OFF) |
| `use_cot_language` | true | Gesangssprache automatisch |
| `use_constrained_decoding` | true | FSM-gestützte Struktursicherheit |

## Task-Typen (text2music = Fokus dieses Skills)

| task_type | braucht | Zweck |
|---|---|---|
| `text2music` | caption und/oder lyrics | Generierung aus Text |
| `cover` | src_audio + caption | Struktur beibehalten, Stil/Lyrics ändern (`audio_cover_strength`) |
| `repaint` | src_audio + start/end + caption | 3–90 s-Fenster neu; auch Extend/Stitch („unendliche Duration“) |
| `lego` (base) | src_audio + instruction mit Track-Namen | neuen Stem dazulegen: vocals, backing_vocals, drums, bass, guitar, keyboard, percussion, strings, synth, fx, brass, woodwinds |
| `extract` (base) | src_audio + instruction | Stem extrahieren |
| `complete` (base) | src_audio (Mono-Vocal) + instruction | Begleitung/BGM ergänzen (Vocal2BGM) |

`reference_audio` (global, Akustik/Timbre/Mix, zeitlich gemittelt) ≠ `src_audio` (Melodie/Struktur/Codes).

## REST-API (`acestep-api`, Port 8001)

`POST /release_task` → `task_id`; `POST /query_result` (`task_id_list`) bis status 1/2; Audio via `GET /v1/audio?path=...`. Gesundheit: `GET /health`; Modelle: `GET /v1/models`, `/v1/init`.

Hauptfelder: `prompt` (=caption) · `lyrics` · `thinking` · `model` (z.B. `acestep-v15-xl-turbo`) · `bpm` · `key_scale` · `time_signature` (2/3/4/6) · `audio_duration` (10–600) · `vocal_language` · `inference_steps` · `guidance_scale` · `shift` · `seed` / `use_random_seed` · `batch_size` (max 8) · `infer_method` · `timesteps` (CSV-String) · `use_format` (LM-Enhancement von caption+lyrics) · `sample_mode` + `sample_query` (Simple Mode: LM baut caption/lyrics/metas aus einer Natursprache-Beschreibung) · `task_type` · `reference_audio_path` / `src_audio_path` · `audio_cover_strength` · `repainting_start/end` · `chunk_mask_mode` · `lm_*` / `use_cot_*`. Aliase: camelCase + `caption`/`duration`/`keyscale`/`timesignature`/`description`.

```bash
curl -X POST http://localhost:8001/release_task -H 'Content-Type: application/json' -d '{
  "model": "acestep-v15-xl-turbo",
  "prompt": "<CAPTION>",
  "lyrics": "<LYRICS>",
  "thinking": true,
  "vocal_language": "de",
  "bpm": 96, "key_scale": "Am", "time_signature": "4", "audio_duration": 120,
  "inference_steps": 8, "shift": 3.0, "batch_size": 2
}'
```

Ergebnis-JSON: `prompt`/`lyrics` = **tatsächlich verwendete** (LM-erweiterte) Werte; Original in `metas.*`; `seed_value` für Reproduktion.

## Offizielle Prompt-Prinzipien (Tutorial, Kurzfassung)

- Human-centered statt One-Click: Säen → generieren → wählen → iterieren (Caption-Regen, cover, repaint, add layer). Schnell = Flow; XL-turbo in ~Sekunden.
- „Elefant & Reiter“: Text ist nur die Spitze des Audio-Eisbergs; Beschreibungskorn = Freiheitsgrad. Weniger Details = mehr Zufalls-Überraschung, mehr = Kontrolle.
- Tuning immer mit fixiertem seed, sonst siehst du Rauschen statt Parameterwirkung. Entdecken mit batch 2–8 + AutoGen + Auto-Scoring; Leit-Metrik: **DiT Lyrics Alignment Score**.
- Metadaten sind Anker, keine Befehle (120 ⇒ ~118–122).
- BPM/Key/Takt gehören in Metas, nie in den Caption.
- Konflikte: Wiederholung (Reinforcement) oder zeitliche Evolution („starts soft strings, middle becomes metal, ends hip-hop“).
- 5 Wege zu gutem Caption: Random-Dice-Beispiele, `use_format`-Rewrite, CoT-Rewrite (LM), Audio→Caption, Simple Mode (`sample_query`).

## Dauer-Faustregeln

Intro/Outro je 5–10 s · Instrumental-Sektion 5–15 s · 2V+2C ≥120–150 s · +Bridge 180–240 s · Full Song 210–270 s · langsames BPM braucht mehr Duration für selben Text · im Zweifel länger.

## Vollständige Tag-Liste

Struktur: `Intro, Verse, Verse 1/2, Pre-Chorus, Chorus, Final Chorus, Bridge, Outro` · Dynamik: `Build, Drop, Breakdown, Climax` · Instrumental: `Instrumental, Guitar Solo, Piano Interlude, Instrumental Break, [section] - <instrument>` · Special: `Fade Out, Silence` („[Song ends abruptly]“ als Textzeile für harten Cut, s. official example_01) · Vokal: `raspy vocal, whispered, falsetto, powerful belting, spoken word, harmonies, call and response, ad-lib` · Energie: `high energy, low energy, building energy, explosive, melancholic, euphoric, dreamy, aggressive, anthemic`.

Modifier: `[Tag - modifier]`, max 1–2. Leerer Abschnitts-Body = instrumentale Passage.

## Sprach-Support

50+ Sprachen für Lyrics (Top: en, zh, ru, es, ja, de, fr, pt, it, ko); de ist gut abgedeckt. Caption trotzdem EN (mehr Trainingsdaten, stabilere Assoziationen). Seltene Sprachen = geringere Qualität (Daten-Imbalance).
