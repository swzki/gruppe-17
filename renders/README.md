# renders/ — Struktur

## final/ — aktuelle Hauptbilder (Gruppenauswahl 07.12.2026)

| Datei | Inhalt | Quelle (Doku-Ordner) |
|---|---|---|
| `charactersheet_prima_final.png` | Character Sheet Prima, Arbeitsstand der Gruppe | `keyframes/charactersheet_prima_v5final_00002_.png` (Roll 02 der v5final-Serie, 23.11.) |
| `plakat_prima_final.png` | Finales Plakat-Motiv, Realismus-Layer v5, Take 01 | `plakat/Krea2_turbo_plakat_prima_nebelminimal_v5_01_.png` (23.11.) |

Hinweis zum Character Sheet: die untere Detailreihe der v5final-Rolls ist im Bild angeschnitten (ohne Labels). Ein komplettes 8-Panel-Raster mit allen Labels (FRONT/SIDE/BACK/3-4 + HEAD/ARM/WHEEL/PACK) liegt als Alternative in `charsheet/Krea2_turbo_charsheet_v1_00001_.png` (dort jedoch Rucksack blau-grau statt oliv wie im Plakat).

## Doku — Durchläufe, bleiben unverändert im Ordner

- `plakat/` — Plakat-Durchläufe: Ideogram 4.0 (`Ideogram_4.0_0000*`), frühe Krea-2-Läufe (`Krea2_turbo_0000*`), photorealistische Plakat-Rolls (`Krea2_turbo_plakat_prima_*`) und Roll-Serien v4/v5 (`..._nebelminimal_v4_0*`, `..._v5_0*`).
- `keyframes/` — Keyframe- und Sheet-Durchläufe: Qwen Image 2.1 (`Qwen_image_2.1_0000*`), Character-Sheet-Rolls `charactersheet_prima_v5final_0000[1-4]`, erster Sheet-Versuch `Krea2_turbo_charactersheet_prima_00001_`.
- `charsheet/` — Label-Raster-Takes aus dem Workflow `comfy_workflows/image_krea2_turbo_charsheet_v1.json` (komplettes 8-Panel-Raster; QA lt. Log: Take 00001 gut, 00002 verworfen).
- `roboter_konzept.png` — frühes Roboter-Konzept.

## Verwandte Ordner

- Workflows: `comfy_workflows/` (API-Formate), offizieller Export: `workflows/`
- Prompt-JSONs (Plakat, Song): `prompts/`
- Audio (Song-Renders): `audio/`
