# work/renders/ — Struktur

Zwischenergebnisse und Durchläufe der Bildproduktion. Die beiden finalen
Hauptbilder der Gruppe liegen unter `final/renders/`:

| Datei | Inhalt | Quelle (Doku-Ordner hier) |
|---|---|---|
| `charactersheet_prima_final.png` | Character Sheet Prima, Gruppenauswahl (untere Detailreihe im Bild angeschnitten) | `keyframes/charactersheet_prima_v5final_00002_.png` (Roll 02 der v5final-Serie, 23.11.) |
| `plakat_prima_final.png` | Finales Plakat-Motiv, Realismus-Layer v5, Take 01 | `plakat/Krea2_turbo_plakat_prima_nebelminimal_v5_01_.png` (23.11.) |

Alle neuen Bilder vom 07.12.2026 (vollständige und v4-Sheets, Plakat v3/v4-Entwürfe) liegen **nicht** in `final/renders/`, sondern in den Doku-Ordnern `charsheet/` bzw. `plakat/` (siehe unten + `log.md`).

## Doku — Durchläufe, bleiben unverändert im Ordner

- `plakat/` — Plakat-Durchläufe: Ideogram 4.0 (`Ideogram_4.0_0000*`), frühe Krea-2-Läufe (`Krea2_turbo_0000*`), photorealistische Plakat-Rolls (`Krea2_turbo_plakat_prima_*`) und Roll-Serien v4/v5 (`..._nebelminimal_v4_0*`, `..._v5_0*`); dazu 07.12.: schlank-v6-Rolls `..._schlank_v6_0[1-3]_.png`, Front-Bases `..._v7base_01_.png` / `..._v8base_01_.png`, Composite-Relights `..._v8inpaint_0[1-5]_.png` (bester Take mit Sheet-Design: 05), Mikro-Fixes `..._v8fix_01_.png` und `..._v8fix2_01_.png` (letzterer = bestes Plakat-ergebnis vom 07.12.).
- `keyframes/` — Keyframe- und Sheet-Durchläufe: Qwen Image 2.1 (`Qwen_image_2.1_0000*`), Character-Sheet-Rolls `charactersheet_prima_v5final_0000[1-4]`, erster Sheet-Versuch `Krea2_turbo_charactersheet_prima_00001_`.
- `charsheet/` — Label-Raster-Takes: altes 8-Panel-Raster `Krea2_turbo_charsheet_v1_0000[12]_.png` (Workflow `comfy_workflows/image_krea2_turbo_charsheet_v1.json`; QA lt. Log: 00001 gut, 00002 verworfen); 07.12.: vollständige v2-Rolls `charactersheet_prima_vollstaendig_0000[1-2]_.png` (alle Panels+Labels im Bild), Sheet-Delta-Versuch `Krea2_turbo_charsheet_v3delta_01_.png`, v4-Sheet-Serie `Krea2_turbo_charsheet_v4_0[12]_.png` (Variante 01 gewählt) + Mikro-Delta `Krea2_turbo_charsheet_v4fix_01_.png` (bestes Sheet vom 07.12., Roboter im Plakat-v4-Design auf alle Details).
- `roboter_konzept.png` — frühes Roboter-Konzept.

## Verwandte Ordner

- Workflows: `comfy_workflows/` (API-Formate), offizieller Export: `workflows/`
- Prompt-Entwürfe zu den Durchläufen (Ideogram-Plakat, Song, Krea2-Draft, Sheet-Caption): `work/prompts/`
- Historische Skripte zu diesen Läufen: `work/scripts/`
- Audio (Song-Renders): `work/audio/`
- Finale Hauptbilder: `final/renders/`