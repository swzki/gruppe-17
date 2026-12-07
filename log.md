## Aufgabe 1.2 – Speicherbedarf schätzen

Faustformel: **Gewichte in GB ≈ Parameter in Mrd. × Bit pro Gewicht / 8**

| Modell | 16 Bit | 8 Bit | 4 Bit |
| --- | --- | --- | --- |
| Qwen3.8-27B (27 Mrd.) | ~54 GB | ~27 GB | ~13,5 GB |
| Qwen3.8-Flash-Next (125 + 51 Mrd.) | ~352 GB | ~176 GB | ~88 GB |
| Gemma 4 26B A4B (26 Mrd.) | ~52 GB | ~26 GB | ~13 GB |

### Fragen

**Welche Varianten passen in 128 GB (macOS gibt ~75 % für die GPU frei)?**
- Verfügbarer VRAM: 128 GB × 0,75 = **96 GB**
- Qwen3.8-27B: alle Varianten (16/8/4 Bit)
- Gemma 4 26B: alle Varianten (16/8/4 Bit)
- Qwen3.8-Flash-Next: nur **4 Bit (~88 GB)** – und dann mit knappem Rest

**Welche passen nicht gleichzeitig mit einem Videomodell?**
- Qwen3.8-Flash-Next 4 Bit: Es bleiben nur ~8 GB – reicht für kein nennenswertes Videomodell
- Auch die 16-Bit-Varianten von 27B/26B zusammen mit einem größeren Videomodell werden eng

**Was kommt zu den Gewichten noch hinzu?**
- **KV-Cache:** wächst mit Kontextlänge und Batch-Größe (mehrere GB bei langen Kontexten)
- **Vision-Encoder:** separater Encoder (z. B. CLIP/SigLIP) für Bild-Eingaben
- **Overhead:** Treiber, Runtime, Zwischenergebnisse (Aktivierungen) im Forward-Pass
- **N-Gramm-Bestandteil** bei Flash-Next: zusätzliche Lookup-Tabellen



## Aufgabe 1.3 – Stationen: Werkzeuge vergleichen (35 Minuten)

| Station | Gruppen | Werkzeug |
| --- | --- | --- |
| A | 1–10 | Ollama (`ollama run qwen3.8:27b --verbose --think=false`) |
| B | 11–20 | oMLX (Web-UI) |

**Einstellungen für alle:** Qwen3.8-27B, 4 Bit, Reasoning aus, Kontextlänge 4096.

**Drei feste Prompts:**

1. kurz: „Nenne drei Märchen der Brüder Grimm.“
2. mittel: „Fasse Rotkäppchen in fünf Sätzen zusammen.“
3. lang: „Schreibe eine Szene von etwa 300 Wörtern, in der ein kleiner Roboter nachts einen Wald betritt.“

### Messung – Station B (oMLX Web-UI, Modell: Qwen3.8-27B-oQ4e-fp16-mtp)

| Prompt | Prompt-Verarb. (Tok/s) | Generierung (Tok/s) | Zeit bis 1. Token | Speicher |
| --- | --- | --- | --- | --- |
| kurz | – * | 42,1 | – * | – * |
| mittel | – * | 42,8 | – * | – * |
| lang | – * | 49,3 | 1,66 s | – * |

\* Nicht im Server-Log vorhanden → im oMLX-Dashboard ablesen.

**Rohdaten aus dem Server-Log:**

| Prompt | Prompt-Tokens | Antwort-Tokens | Dauer |
| --- | --- | --- | --- |
| kurz | 503 | 534 | 12,68 s |
| mittel | 643 | 659 | 15,41 s |
| lang | 7023 | 4135 | 85,53 s |

### Auswertung: Schätzung (1.2) vs. Messung

- **Gewichte:** Schätzung 13,5 GB (4 Bit) vs. gemessen ~16–19 GB. Die Faustformel ignoriert: gguf-Q4-Quantisierung nutzt effektiv ~4,8–5 Bit pro Gewicht, plus Vision-Encoder, KV-Cache und Runtime-Overhead.
- **Prompt-Spalte nicht direkt vergleichbar mit Station A:** Die oMLX-Web-UI schickt zu jedem Prompt einen System-Prompt (~485 Token) plus Session-Kontext mit (deshalb 503 → 643 → 7023 Prompt-Tokens), Ollama schickt nur den reinen Prompt. Zusätzlich reduziert der Prefix-Cache die Prefill-Zeit (z. B. beim lang-Prompt waren ~6.856 Token bereits gecacht).
- **MTP-Beschleunigung:** oMLX lief mit Multi-Token-Prediction (Akzeptanzrate 62–83 %) → 40–49 tok/s. Ollama ohne MTP liegt typischerweise niedriger – der Geschwindigkeitsunterschied zwischen den Stationen kommt aus der Inference-Pipeline, nicht aus dem Modell.
- **Geteilter Server:** TTFT kann Scheduler-Wartezeiten enthalten (ein Lauf zeigte 12,67 s, weil parallel andere Requests liefen) – für saubere Werte am wenigsten ausgelasteten Zeitpunkt messen.

## LE 3 – Exposé „Echo im Rost" (02.11.2026)

**Modell & Parameter:** Qwen3.8-27B (Ollama, Q4_K_M), `think=false`, Kontext 262k
- Entwurf: Temperature 0,8 · 2.390 Token · ~93 s
- Kritik (separate Anfrage): Temperature 0,7 · 1.962 Token · ~66 s
- Überarbeitung: Temperature 0,7 · 2.689 Token · ~58 s

**Prompts:** `prompts/expose_robostadt.txt` (Bausteine: Rolle, Kontext, Aufgabe, Format, Einschränkungen, Idee), `prompts/expose_kritik.txt`, `prompts/expose_ueberarbeitung.txt`. Kritiker-Output: `prompts/kritik_ergebnis.md`. Template (unbelegt, aus LE 3): `prompts/expose.txt`.

**Kritik-Runde – drei Schwächen (alle in v2 eingearbeitet):**
1. **Hologramm-Interaktion im selben Frame** (Szene 7): echtes Licht/physikalische Logik nicht zuverlässig renderbar, hohes Artefakt-Risiko am emotionalen Höhepunkt → **Interaktion durch Schnitt**: Shot A (Prima + Lichtkern, Hand ohne Berührung), Shot B (Großaufnahme Auge mit Echo-Reflexion, Post-Produktion), Shot C (nur Echo-Hologramm), im Editor montiert.
2. **„Schnelle, dynamische Schnitte" + Handkamera im Tunnel** (Szene 4): Wackelkamera ist einer der schwierigsten Effekte für Wan 2.2 (Morphing, Verformung), frisst das Clip-Budget → **3–4 statische/lineare Shots** (frontal, seitlich, Rückansicht), Dynamik ausschließlich im Schnitt.
3. **Figurenkonsistenz**: „Figur nicht im Video-Prompt beschreiben" reicht nicht, Wan 2.2 hat keinen Gedächtniskontext → **I2V für jeden Clip aus 5 Master-Posen** (FLUX.1 dev, Identität via IP-Adapter/LoRA), im Wan-Prompt nur die Bewegung.

**Verworfen (und warum):** Wackelkamera/Follow-Shots (technisch nicht zuverlässig), gemeinsamer Frame Prima + Echo (nicht renderbar), „Refrain = schnelle Schnitte im Modell" (Clip-Budget + Artefakt-Risiko).

**Entscheidungen (diese Sitzung):**
- Roboter-Name: **Prima**; Echo ausschließlich als Hologramm (zählt zur 2-Figuren-Grenze, aber kein physischer Konsistenz-Druck)
- Prima: ca. 30 cm, cremefarbene Schale + rostfarbene Kratzer, bernsteinfarbenes Auge, rote Antenne, grauer Rucksack (5 feste Merkmale, in jedem Prompt identisch)
- 4 Orte: Straße/Rooftops, U-Bahn-Tunnel, Parklichtung, Glas-Kuppel
- Twist (Echo = gespeicherte Erinnerung) in Szene 7, direkt nach der leisen Bridge (Park, Regen, Antenne erlischt) → Finale = Signal + Stadt erwacht
- Musik: Cinematic Post-Rock, ~70 BPM, **weibliche, ethereale Vocals im Refrain** (ACE-Step 1.5) – von der Gruppe zu bestätigen
- Resultat: `expose/echo-im-rost.md` (endgültig, inkl. manueller Korrektur von Logline und Tippfehlern)
- Hinweis: Parallel existiert der Exposé-Kandidat `expose/gravity-of-wild.md` (Fabian, 02.11.). Gruppenentscheidung, welche Exposé am 08.11. abgegeben wird, ist noch offen.

## LE 3 – Drehbuch, Storyboard, Shotlist (02.11.2026)

**Erstellt:** Drehbuch (8 Szenen) + Storyboard (43 Shots) + Shotlist als JSON.

**Drehbuch** (`expose/drehbuch_echo_im_rost.txt`): 8 Szenen mit Szenenkopf (INT./EXT. ORT – TAGESZEIT) und Songabschnitt pro Szene; nur Sichtbares und Hörbares, keine Gedanken; ohne Dialog.

**Storyboard** (`expose/storyboard_echo_im_rost.txt`): pro Szene 3–6 Einstellungen, einheitliches Vokabular (Totale/Halbtotale/Nah/Groß/Detail; statisch/Schwenk/Fahrt/Zoom/Handkamera). Laut Exposé nur statische oder lineare Kamera (Fahrt) – Dynamik ausschließlich im Schnitt.

**Shotlist** (`shotlist/shotlist_v001.json`), erzeugt per Skript `scripts/generate_shotlist.py`, validiert gegen `shotlist/schema.json` (jsonschema):
- 43 Shots, Summe `dauer_s` = **240 s** (Pfad: 180–300 s)
- Figurenmerkmale (Prima, Echo) **identisch formuliert in jedem `prompt_bild`** (Skript-Check)
- Shots pro Szene: {1: 6, 2: 6, 3: 5, 4: 5, 5: 6, 6: 4, 7: 5, 8: 6} (alle 3–6)
- Alle `einstellung`/`kamera`-Werte aus dem Schema-Enum

**Entscheidungen:**
- Song-Struktur über 8 Szenen: Intro / Strophe 1 / Strophe 2 / Refrain 1 / Bridge / Bridge-Ende / Refrain 2 (Auflösung) / Finaler Refrain + Outro.
- Shot-IDs `s01`–`s43`; Storyboard-Tabelle verweist 1:1 auf die Shotlist-IDs.
- Shotlist ist **vorläufig** – in LE 7 wird sie an die reale Songstruktur von ACE-Step angepasst.
## LE 6 – Bild-Workflows & Plakat (16.11.2026)

**Plakat-Pipeline (Übung 6.1, alles lokal):** `prompts/plakat_idee.txt` → `scripts/le06_plakat.py` → oMLX (`/v1/chat/completions`, Modell `Qwen3.8-27B-oQ8e-mtp`, temperature 0.4, `response_format: json_schema`) → validiert gegen `prompts/ideogram4_schema.json` (bbox 0–1000, Titel/Credits/Hinweis buchstabentreu) → `prompts/plakat_v002.json`. API-Key aus `$OMLX_API_KEY` oder `~/.config/opencode/opencode.json`.

**Plakat-Iterationen (je Version nur ein Element gezielt geändert):**
- `v002` (oMLX-Entwurf): Titel doppelt + „Prime 17“ statt „Gruppe 17“ – Ursache: „Prima，“ am Anfang der figure-Beschreibung wurde als Bildtext gerendert
- `v003`: photorealistischer Look + „official theatrical one-sheet“ statt Illustration
- `v004`: Roboter ohne Beine, nur rollende Kugel (Designentscheid, von Gruppe bestätigt)
- `v005`: zweites Kugel-Element ergänzt – Kopfkuppel auf festem Ring, Rucksack auf Joch darüber (bleibt beim Rollen an derselben Stelle)
- `v006`: Modell kopierte BB-8 → „no panels/decals/orange, exactly ONE eye, not based on any existing movie robot“; Tagline gekürzt, alle Texte „horizontal, sharp, readable“
- `v007` (**aktueller Entwurf**): Credits als echter Billing-Block: GRUPPE 17 PRÄSENTIERT · HOCHSCHULE FULDA · MODUL KI IN DER MEDIENPRODUKTION · PROF. DR. JAN-TORSTEN MILDE · AB 07.03.2027
- Zusatz: `prompts/plakat_krea2_turbo.json` (paralleler Entwurf, separate Renderstraße)

**Figuren-Redesign Prima (Gruppenentscheid):** Beine entfernt – Unterkörper = rollende Kugel (~40 cm), darauf Kopfkuppel mit Ringspalt, ein bernsteinfarbenes Auge, rote Antenne; Rucksack hinter der Kuppel montiert. Character Sheet (`expose/echo-im-rost.md`) und `PRIMA`-Merkmale in `scripts/generate_shotlist.py` angepasst; Shotlist neu generiert und validiert (43 Shots, 240 s, Merkmale identisch).

**ComfyUI-Workflow (lokal, kein Cloud-Magic-Prompt laut Skript S. 10):** Ideogram-4-T2I-Kette: `ideogram4_fp8_scaled` + `ideogram4_unconditional_fp8_scaled` (uncond-Branch), `CLIPLoader qwen3vl_8b_fp8_scaled` (type ideogram4), VAE `flux2-vae`, Sampler euler, Format 2:3 Hochformat ≈1 MP (848×1264). Das Plakat-JSON geht **direkt** in den positiven CLIP-Text-Encode; der „Ideogram4 Caption Prompt Template“-Node ist wirkungslos (führt nur nach „Preview as Text“) und bleibt als Doku für 6.4 erhalten. Export: `workflows/ideogram4_t2i_api.json` (API-Format, aus der lokalen ComfyUI-History); UI-Format muss in ComfyUI noch per Datei → Speichern unter `workflows/ideogram4_t2i.json` gesichert werden.

**Bisherige Renders in `renders/`:** Poster-Durchläufe (Ideogram 4.0, mehrere Versionen, zuerst mit Titel-/Credit-Fehlern), erste Keyframes aus Qwen Image 2.1; Originale in der hessenbox. Struktur: `renders/plakat/` (Ideogram-Plakat-Durchläufe) und `renders/keyframes/` (Qwen-Image-Keyframes); `workflows/ideogram4_t2i_api.json` jetzt als offizieller API-Export aus ComfyUI ("Export (API)"). UI-Format weiterhin offen.

**To-dos bis Meilenstein:** Plakat v007 rendern und bewerten; Keyframe für jede der 8 Szenen (Übung 6.4) gegen Character Sheet prüfen; Inpainting-Fixes (6.2); Upscaling-Vergleich (6.3); UI-Workflow-Export; alles in Moodle hochladen.

## 23.11.2026 – Krea-2-Turbo-Plakat (photorealistisch, nach Character Sheet)

**Anlass:** Neues Plakat photorealistisch, Figurendesign strikt nach Character Sheet `renders/keyframes/Qwen_image_2.1_00007.png` (Ideogram-Durchläufe waren beim Roboter abgedriftet), Hintergrund/Shtolist-Look der bestehenden Poster (neblige überwucherte Straßenschlucht, Fluchtpunkt, Autowracks, Nebel-Negativraum oben für den Titel).

**Renderstraße:** `comfy_workflows/image_krea2_turbo_t2i.json` (API-Format) direkt per HTTP `POST /prompt` auf lokalem ComfyUI 0.45.0 (macOS/MPS). Prompt-Expander per Switch ausgeschaltet (dichter Caption-Prompt geht direkt in `CLIPTextEncode`), `krea2_darkbrush`-LoRA aus, Negativ-Branch `ConditioningZeroOut` (cfg=1), Sampler euler/simple, 8 Steps, ResolutionSelector 1,1 MP @ 2:3 → **880×1312**, `batch_size=1`, Seed **7029781639653219**. Kein `comfyui-skill`-CLI und kein RTX-VSR-Node auf dem Mac – Turbo-Upscale-Kette des Skill-Workflows entfällt, Ausgabe direkt ab VAEDecode.

**Prompt-Entscheidungen:** Titel **nicht** einbrennen (eigene Notiz in `prompts/plakat_krea2_turbo.json`: Krea 2 rendert kurze Titel rechtschreiblich unsicher) → obere Bilddrittel als freier Nebelhimmel für Typography-Overlay in Post. Prima-Anker voll aus dem Character Sheet: cremefarbene Kugel mit Rostkratzern + olivgrüne Unterseite, zwei kleine Räder, Kopfkuppel mit Ringspalt, ein Bernstein-Auge, rote Antenne mit Kugelkopf, grauer Canvas-Rucksack, weiße Scherenarme. Foto-Sprache: 35 mm, Ground-Level-Perspektive, Deep Focus, diffuses Morgenlicht; Palette Moosgrün/Rostbraun/Schiefergrau + Bernstein/Signalrot.

**Ergebnis:** `renders/plakat/Krea2_turbo_plakat_prima_00001_.png` – Figur- und Hintergrund-Treue passen, rotes Signal visible. Offene Iterationspunkte: Kopfkuppel eher oliv als creme (gleiche Schale wie Unterkörper laut Sheet), Rucksack khaki statt grau, Antenne etwas dünn/kurz.

**Update Text-im-Bild:** Auf Wunsch doch Titel direkt im Prompt (Text als Design-Layer beschrieben: ECHO IM ROST / EIN KURZFILM / EIN SIGNAL. EINE ANTWORT. / GRUPPE 17 PRÄSENTIERT · AB 07.03.2027) – Take mit fehlerfreiem Spellling angenommen, wird finales Plakat-Motiv.

**Character Sheet (aus finaler Poster-Figur):** Turnaround Front/Seite/Hinten, 3 Ansichten je gleiche Scale auf grauem Studio-Hintergrund, 3:2 quer 1,3 MP (1424×960), Seed 8104437041360859, sonst gleiche Renderstraße wie Plakat. Neues Detail aus dem Poster übernommen: Balg-Hals (schwarze Wellfeder-Ring) zwischen Kugel und Kopfkuppel. Datei: `renders/keyframes/Krea2_turbo_charactersheet_prima_00001_.png`.

**Roll-Serie v4 (neblige Straßenschlucht, Text-Layout final):**Caption-Iterationen: v2 Billing-Block auf charcoal-Band (Band zu hart) → v3 natürlicher Asphalt-Fall-off → v4 Kopf-Fix (Amber-Auge frontseitig mittig in der Kuppel, Antenne exakt vom Kuppelscheitel auf der Körperachse) + Titel-Kontrast (Nebel im Titelband mid-tone pearl gray, Solide Striche). 4 Rolls @ 1,1 MP, 2:3, batch 1, eigene Seeds: 01=2676360155060472, 02=2500877976938857, 03=7145590479185855, 04=7089954089585896. Dateinamen: `renders/plakat/Krea2_turbo_plakat_prima_nebelminimal_v4_0[1-4]_.png`.

**Text-QA:** alle vier Rolls fehlerfrei (ECHO IM ROST, EIN KURZFILM, GRUPPE 17 PRÄSENTIERT, DANIEL SAWAZKI / FABIAN WEISSMÜLLER mit SS+Ü, Linie C, KI-generiert lesbar). Titel jetzt gut lesbar (kondensiert, kräftig), Bodenübergang natürlich. **Take-Entscheidung:** 04 = Kopf dem Character Sheet am nächsten (Kuppel+Balg+Kugel, Antenne mittig, Auge amber leuchtend), 03 beste Silhouette aber Auge dunkel (verworfen), 01 Antenne leicht gekippt, 02 Kopf 3/4 mit Auge seitlich. Favorit: 04, Alternativtake 01.

**Roll-Serie v5 (Realismus-Layer + Namens-Korrektur):** Personenname korrigiert: **Fabian Weismüller** (ein einfaches S) — Skill `filmplakat-krea2/SKILL.md` an allen Stellen von WEISSMÜLLER/Weißmüller auf WEISMÜLLER/Weismüller gezogen. Realismus gegen den „AI-Look“: echte Straßendetails (geflickter Asphalt, ausgebleichte Markierungslinie, nasses Laub, moosiger leitplanken-rest), Schmutz am机器人 (getrockneter Mud an den Rädern, pollen/dust/water spots, sun-faded panels, chipped paint an den Nähten), Kamerelogik „unposed documentary film still“ mit organischem Korn, warmer Halation im Nebelkern und atmosphärischer Tiefennebel zwischen Roboter und Ruinen. 4 Rolls @ 1,1 MP, 2:3, eigene Seeds: 01=5245418418004841, 02=2814499897974211, 03=3605336562204112, 04=7922523517802716. Dateien: `renders/plakat/Krea2_turbo_plakat_prima_nebelminimal_v5_0[1-4]_.png`.

**Text-QA:** alle vier fehlerfrei, inkl. WEISMÜLLER mit einem S + Ü. **Take-Entscheidung:** Favorit 01 (Lichtung/Größe wie v4_01, Realismus klar besser, Antenne minimal gekippt); Alternativ 04 (Front 3/4, aufrechteste Antenne, sehr glaubwürdiger Boden) und 02 (gleiche Qualität, Roboter kleiner). 03 = Rückwärts-Blick durch Kopfdrehung — charming, aber Auge nicht frontseitig.

## 23.11.2026 – Character Sheet v1 aus Plakat-Take v5_0004

**Anlass:** Character Sheet direkt aus der finalen Poster-Figur (`renders/plakat/Krea2_turbo_plakat_prima_nebelminimal_v5_04_.png`), Look 1:1 wie im Plakat, alle Ansichten + einzelne Körperteile. Merkmal-Anker aus dem **Bild** abgeleitet: Eierkörper creme/oliv mit Rostkratzern, zwei Räder, Balg-Hals, Kopfkuppel mit einem Bernstein-Auge, rote Antenne mit Kugelkopf, segmentierte Scherenarme, olivgrauer Canvas-Rucksack. Achtung: `prompts/plakat_v009.json` beschreibt noch das alte Kugel-Roll-Design (Stand v004) — für die Figur ist das gerenderte Bild maßgeblich.

**Erste 4 Rolls (16:38):** `renders/keyframes/charactersheet_prima_v5final_0000[1-4]_.png` — Figurentreue sehr hoch (olivgrüner Rucksack, graue Radnaben, geschraubtes Frontpanel, Kupferringe an den Schultern wie im Poster), aber das Raster läuft unten aus dem Bild: Label/Details der unteren Detail-Reihe angeschnitten.

**Neu aufgebaut als Workflow `comfy_workflows/image_krea2_turbo_charsheet_v1.json`** (gleiche Renderstraße wie das Plakat): Krea 2 Turbo fp8, dichte Caption direkt in `CLIPTextEncode` (Refine-Prompt- und LoRA-Switch aus), euler/simple, 8 Steps, cfg 1, 3:2 @ 1,5 MP, `batch_size=2`, Seed 8486618941791822. Layout: 2 Reihen × 4 Panels — oben FRONT/SIDE/BACK/3-4 (Ganzkörper, gleiche Scale), unten Detail-Close-ups HEAD/ARM/WHEEL/PACK, je ein Label pro Panel.

**Takes (16:42):** `renders/charsheet/Krea2_turbo_charsheet_v1_00001_.png` und `Krea2_turbo_charsheet_v1_00002_.png` — alle 8 Panels vollständig, Labels fehlerfrei (FRONT/SIDE/BACK/3-4/HEAD/ARM/WHEEL/PACK jeweils genau einmal).

**QA gegen das Poster:** 00001 = Take (Hartschalen-Segmentarm mit Dreifinger-Greifer korrekt, Proportionen/Kratzer stimmen); Abweichungen: Rucksack blau-grau statt oliv, Schulterdunkel statt Kupferring,Bodynaht statt geschraubtem Frontpanel. 00002 = Balg-Arm (falsch) und kleinerer Rucksack → verworfen. **Offen:** Take noch nicht final bestätigt; Fix-Roll gegen Rucksackfarbe + Kupferringe + Frontpanel möglich.

## 07.12.2026 – Hauptbilder hervorgehoben, Ordnerstruktur, Song-Prompts

**Struktur `renders/`:** Die beiden aktuellen Hauptbilder liegen jetzt in `renders/final/` (Gruppenauswahl 07.12.): Character Sheet = `charactersheet_prima_v5final_00002_.png` → `renders/final/charactersheet_prima_final.png`; Plakat = `Krea2_turbo_plakat_prima_nebelminimal_v5_01_.png` (Take 01) → `renders/final/plakat_prima_final.png`. Der Rest bleibt unverändert als Doku im Ordner (`plakat/`, `keyframes/`, `charsheet/`, `roboter_konzept.png`); Erklärung in `renders/README.md`. Im README dokumentiert: untere Detailreihe des gewählten v5final-Sheets ist angeschnitten; komplettes 8-Panel-Raster als Alternative in `charsheet/Krea2_turbo_charsheet_v1_00001_.png`.

**Audio + Song-Prompts:** ACE-Step-Render `ace_step1.5_xl_base_00001.mp3` nach `audio/` verschoben. Song-Prompts für den Hauptsong abgelegt: `prompts/ace_song_echo_im_rost_v001.json` (240 s, 9 Sektionen sync zur Shotlist) und `v002.json` (180 s / 3:00 auf Wunsch, auf 7 Sektionen gestrafft: Build + Refrain 2 + Finaler Refrain als ein Climax); beide wortlose ethereale Vocals (Ah/Ooh) laut Exposé, bpm 70, Dm, 4/4.

**Repo-Aufräumen:** 16 getrackte macOS-AppleDouble-Dateien (`._*`) aus dem Index entfernt (Muster stand in `.gitignore`, Dateien liegen weiter auf der Platte); Skill `.opencode/skills/acestep-prompt/` mitversioniert wie `filmplakat-krea2`.

## 07.12.2026 – Character Sheet vollständig neu gerendert (v2-Rolls)

**Anlass:** das finale Character Sheet (`renders/final/charactersheet_prima_final.png`, v5final-Roll 02) hat die untere Detailreihe angeschnitten. Wunsch der Gruppe: identische Figur 1:1 wie im finalen Sheet, aber vollständig im Bild.

**Rekonstruktion:** der Caption-Prompt der v5final-Serie ist nicht mehr in der ComfyUI-History erhalten; die Merkmal-Anker wurden deshalb 1:1 aus dem finalen Bild abgeleitet (creme Schale + Rostkratzer, olivgrüne Unterseite, geschraubtes Frontpanel, Kupferringe an den Schultern, Balg-Hals und -Arme, bernsteinfarbenes Auge + dunkler Seitensensor, rote Antenne mit Kugelkopf, zwei Reifen mit grauer Nabe, olivgrüner Canvas-Rucksack mit braunen Lederriemen/Schnallen, kühler grauer Studio-Hintergrund). Layout wie im finalen Sheet: obere Reihe FRONT/SIDE/BACK (Ganzkörper, gleiche Scale), untere Reihe Detail-Close-ups HEAD/PACK/ARM — plus explizite Anweisung in der Caption, dass beide Reihen, alle Close-ups und alle Labels komplett im Bild liegen und nichts von einem Bildrand berührt oder angeschnitten wird.

**Renderstraße:** wie zuletzt documented per HTTP-POST auf das lokale ComfyUI 0.45.0 (macOS/MPS, kein `comfyui-skill`-CLI und kein RTX-VSR-Node auf dem Mac): neues Workflow-JSON `comfy_workflows/image_krea2_turbo_charsheet_v2.json` (Krea 2 Turbo fp8, dichte Caption direkt in `CLIPTextEncode`, euler/simple, 8 Steps, cfg 1, 3:2 @ 1,5 MP, `batch_size=2`, Seed **8471864615594348**). Submit-Skript: `scripts/render_charsheet_v2.sh`.

**Ergebnis (15:00):** `renders/charsheet/charactersheet_prima_vollstaendig_0000[1-2]_.png` — beide Rolls vollständig (6 Panels + Labels FRONT/SIDE/BACK/HEAD/PACK/ARM jeweils einmal, unterer Rand frei), Figurentreue hoch (olivgrüner Rucksack, Kupferringe, geschraubtes Frontpanel, Balg-Glieder, graue Radnaben). **QA-Entscheidung:** Roll 02 genommen (kühler Grauton wie im finalen Sheet, Radnaben in SIDE/BACK sichtbar, PACK-Panel in 3/4 wie im finalen Sheet) → `renders/final/charactersheet_prima_final_vollstaendig.png`. Roll 01 bleibt als Doku in `charsheet/` (wärmer Beige-Hintergrund, knubbligere Reifen). Altes angeschnittenes Sheet unverändert in `final/` erhalten.

**Offener Punkt:** in den SIDE-Profils der neuen Rolls leuchtet das bernsteinfarbene Auge nicht im Profil (im finalen Sheet schon); Fix-Roll mit gezielter Caption-Zeile zum Profil-Auge möglich, falls die Gruppe das beansprucht.

## 07.12.2026 – Plakat v6: Roboter schlank nach Character Sheet

**Anlass:** der Roboter auf dem finalen Plakat (`renders/final/plakat_prima_final.png`) wirkt dicker/runder als im Character Sheet. Auftrag: Plakat neu, aber **nur der Roboter** nach dem Sheet — Szene, Komposition und Typografie 1:1 wie im finalen Plakat.

**Caption:** Szene + alle Textzeilen vom finalen Plakat rekonstruiert (Nebel-Straßenfluchtpunkt, Ruinen-Geister an den Rändern, Titel/Subtitle im oberen Nebelband, Credit-Block auf dem Asphaltband, `KI-generiert` unten mittig); Roboter-Anker vom v2-Character Sheet mit expliziter Proportions-Zeile: „a slim upright egg-shaped body, narrow in width and clearly taller than wide". Skill `filmplakat-krea2`: Stil-Anker, Typografie-Closer, Palette und `KI-generiert`-Lesbarkeits-Satz wörtlich, 6 Textzeilen (keine Tagline), keine Muted-Wörter. Caption abgelegt: `scripts/plakat_v6_caption.txt`.

**Renderstraße:** Workflow `comfy_workflows/image_krea2_turbo_plakat_v6.json` (Krea 2 Turbo fp8, 2:3 @ 1,1 MP, multiple 16, batch 1, euler/simple, 8 Steps, cfg 1), 3 Seeds: 01=4162013075378062, 02=3309595893676561, 03=1864126068922724; Skript `scripts/render_plakat_v6.sh`.

**Zwischenfall (MPS):** die Rolls nach der Character-Sheet-Serie scheiterten wiederholt am `kIOGPUCommandBufferCallbackErrorSubmissionsIgnored` im KSampler (akkumulierter GPU-gewireter Speicher ~75 GB; kleine Tests liefen). Nach Rücksprache ComfyUI neu gestartet — korrekt ist dabei `~/kilab/ComfyUI/venv/bin/python` (der Framework-Python hat kein `yaml`); nach dem Neustart alle Rolls sauber. Zuvor ein Skript-Bug (`$i_` in zsh = Variable `i_`), gefixt auf `${i}`.

**QA:** alle drei Rolls textlich fehlerfrei (ECHO IM ROST · EIN KURZFILM · GRUPPE 17 PRÄSENTIERT · EIN FILM VON DANIEL SAWAZKI UND FABIAN WEISMÜLLER mit einem S + Ü · HOCHSCHULE-Zeile · KI-generiert lesbar). **Take-Entscheidung:** Roll 03 — rundliches schlankes Eiform-Körpersprofil und Kuppel-Verhältnis am nächsten am Sheet, Rucksack mittig auf dem Rücken, Rost-Sprenkel wie im Sheet; Alternative Roll 02 (schmalerer Körper); Roll 01 verworfen (Körper zu langgestreckt, Rucksack seitlich gehängt). Datei: `renders/plakat/Krea2_turbo_plakat_prima_schlank_v6_03_.png` → `renders/final/plakat_prima_final_v2.png`; altes final-Plakat unverändert erhalten.

**Offene Punkte:** Antenne in allen v6-Rolls leicht nach links gekippt (Sheet: senkrecht); Schulter-Kappen olivgrün statt creme/Kupferring wie im Sheet. Fix-Roll bei Bedarf möglich.

## 07.12.2026 – Plakat final v3: Roboter 1:1 aus dem Sheet per Referenz-Composite (Inpaint)

**Anlass:** despite the v6 rolls, the robot still doesn't match the sheet's proportions ("on the poster it's fatter"). Finding: the local ComfyUI has **no reference/identity input for Krea 2** — `Krea2ImageNode`/`Krea2StyleReferenceNode` are Comfy-Org cloud API nodes, and the local style-ref branch requires the convrot model (not installed; would only transfer style anyway). Therefore a deterministic route: **use the sheet's pixels as identity**.

**Pipeline (scripts/):**
1. `charsheet_cutout.py`: cut out the FRONT robot from `renders/final/charactersheet_prima_final_vollstaendig.png` via flood fill from the panel edge (background has vignette, simple thresholding fails), bbox 64,25..473,485.
2. Base = `renders/final/plakat_prima_final.png` (group-approved scene + typography; the robot there is ~0.34 H → the 460 px cutout is downscaled 0.97× and stays sharp).
3. `plakat_v8_composite.py`: alpha-feathered paste (tire ground at 0.72 H, centered) + drawn contact-shadow ellipse; tight mask = dilated silhouette ∪ shadow.
4. `plakat_v8_inpaint.py`: Krea 2 relight via `SetLatentNoiseMask` (denoise 0.45, 8 steps, cfg 1) — only the robot region is resampled, **typography remains pixel-identical**, geometry is anchored via the init latent (=> proportions are inevitably the sheet's).
5. `plakat_v8_fix.py`: fix pass (denoise 0.5, mask = harness-strap rectangle + antenna tip, caption: chest plain/no harness/signal-red ball) removes the harness straps from the chest and restores the red antenna sphere.

**Take-QA:** v8inpaint at denoise 0.55 with a large mask rejected (model reinterpreted the robot: straps to the front, red ball lost); Roll 02 (white antenna ball, olive shoulder pads) and 03 (no antenna) rejected; best = denoise 0.45 + feathered paste + contact shadow + tight mask (`v8inpaint_01_`), after the fix pass `v8fix_01_`. Seeds: inpaint 1151354554304923 / 5948327245437468 / 2265538677197628, fix 5043629212763685. Front-base rolls v7base/v8base (seeds 988760958880829 / 8089250020758735) remained as documentation only.

**Final:** `renders/plakat/Krea2_turbo_plakat_prima_v8fix_01_.png` → `renders/final/plakat_prima_final_v3.png`; v1/v2 finals remain unchanged. Remaining fine points: antenna slightly tilted (sheet: vertical), side sensor not visible in the front take, the small strap tab on the shoulder reads as a backpack strap leading to the back (consistent).

## 07.12.2026 – Plakat final v4: Sheet-Design 1:1 (denoise 0.28 + Mikro-Fix)

**Annahme geklaert:** „Poster und Sheet mit demselben Seed generieren, damit der Roboter identisch ist" funktioniert nicht — der Seed ist nur das Rauschen fuer eine bestimmte Prompt+Canvas-Kombination; unterschiedliche Prompts/Layouts/Canvasgroessen teilen sich keine Identitaet. Die Identitaetssicherung bleibt der Pixel-Composite (Sheet-Roboter als Init-Latent fuer das Poster).

**Sheet-Delta-Versuch (vorher):** `scripts/charsheet_v3_delta.py` inpaintete die sechs Roboter-Silhouetten des Sheets in Richtung Poster-v3-Look (Seed 241859094089775, denoise 0.5) — Rost-Sprenkeluebernahme klappte, die v3-Details (Riemenstufen, Antennenknick) liessen sich per Text nicht erzwingen; Ergebnis bleibt als Doku in `renders/charsheet/Krea2_turbo_charsheet_v3delta_01_.png`. Bestaetigt: Text-Deltas sind schwach, Pixel-Identitaet stark.

**Poster-Lauf-Serie (gleicher Composite `v8_composite.png` + Maske `v8_mask.png`):**
- Take 04 (gehaertete Caption, denoise 0.45, Seed 6742745771382229): Riemen weg, aber Dome kleiner, Auge versetzt, Antenne geneigt → verworfen.
- Take 05 (gehaertete Caption, denoise **0.28**, Seed 7222929536425553): Seiten-Sensor + rote Antennenkugel + plain Brust + schlanke Eiform = Sheet-Design ✓, aber oliver Fleck am linken Unterarm + helle Glow-Flaeche unter dem Roboter.
- Mikro-Fix (`scripts/plakat_v8_fix2.py`, denoise 0.45, Masken = Unterarm-Rechteck + Schattenband, Seed 6907564540186737): beides sauber → Take final.

**Final:** `renders/plakat/Krea2_turbo_plakat_prima_v8fix2_01_.png` → `renders/final/plakat_prima_final_v4.png`. Damit stehen `charactersheet_prima_final_vollstaendig.png` (Design-Kanon) und das Poster v4 auf demselben Roboter-Design 1:1 (Seiten-Sensor, plain Brustpanel, senkrechte Antenne mit roter Kugel, keine Riemen/Stufen, schlanke Eiform, olivgruener Rucksack). Typografie/Szene pixelidentisch zum alten Final. Rest-Kleinigkeit: Antennenstrebe ~8 Grad nach rechts gekippt. Hinweis: `plakat_prima_final_v2.png` wurde zwischen den Sitzungen von der Platte entfernt; die v6-Rolls liegen weiter in `renders/plakat/`.

## 07.12.2026 – Character Sheet final v4 (nach Plakat v4, alle Details)

**Auftrag:** das letzte perfekte Character Sheet nach Plakat v4 — auf alle Details (Antennen-Platzierung, Arme, Raeder, Schrauben, Bauch, Auge etc.); Prompt bewusst durchdacht.

**Caption:** `prompts/charsheet_v4_caption.txt` — Proportions-Anker zuerst („slim upright egg-shaped body, narrow in width and clearly taller than wide"), dann alle v4-Details: vertikale Rost-Drip-Streifen, plaines Brustpanel mit Eckschrauben + kleiner Klappe ohne Riemen, Coil-Hals, Dome mit Amber-Auge mittig + dunklem Seiten-Sensor + Kronen-Luefter, Antennenstrebe leicht gekippt mit roter Kugel, creme Schulterpolster ueber dunklen Gelenken, Balg-Oberarme/creme Unterarme/Dreifinger-Pincers, knubbele Reifen mit grauen Naben, olivgruener Canvas-Pack mit Lederriemen/Schnallen/Huiftgurt (vorne verdeckt); Layout 3+2-Raster mit Vollstaendigkeits-Anweisung, Labels FRONT/SIDE/BACK/HEAD/PACK/ARM je genau einmal; Panelweise Sicht-Regie fuer SIDE/BACK/HEAD/PACK/ARM.

**Render:** `comfy_workflows/image_krea2_turbo_charsheet_v4.json` (3:2 @ 1,5 MP, batch 2, Seed **6419412374326849**), Skript `scripts/render_charsheet_v4.sh`. Varianten 01/02 in `renders/charsheet/Krea2_turbo_charsheet_v4_0[12]_.png`.

**QA:** Variante 01 genommen — einzelnen Seiten-Sensor (Variante 02 hatte zwei), Rost als Drip-Streifen (02: flaeckige Chips), Pincers im ARM-Panel vorhanden (02: fehlte). Mikro-Delta (`scripts/charsheet_v4_fix.py`, Masken = Kronen FRONT/HEAD + Klaue ARM, denoise 0.5, Seed **6256955992875586**) machte die Klaue lesbar; der Kronen-Luefter bleibt auf Sheet-Skala dezent.

**Final:** `renders/charsheet/Krea2_turbo_charsheet_v4fix_01_.png` → `renders/final/charactersheet_prima_final_v4.png`; aeltere Sheets (`..._final.png` angeschnitten, `..._final_vollstaendig.png` vollständig, altes Design) bleiben als Doku. Rest-Kleinigkeiten: Kronen-Luefter nur angedeutet, Antennenstrebe im FRONT-Panel leicht nach rechts gekippt (wie im Poster v4 gewollt).

## 07.12.2026 – final/ auf die Gruppen-Originals reduziert

**Gruppenentscheid am Ende der Sitzung:** `renders/final/` enthaelt nur noch die beiden Original-Hauptbilder der Gruppe (`charactersheet_prima_final.png`, `plakat_prima_final.png`, beide 23.11.). Alle am 07.12. erzeugten Bilder (vollstaendiges v2-Sheet, Plakat v3/v4-Entwuerfe, v4-Sheet) wurden aus `final/` entfernt und bleiben in den Doku-Ordnern `renders/charsheet/` bzw. `renders/plakat/` (Best-Of-Liste in `renders/README.md`). Der Commit enthaelt ausserdem Workflows (`comfy_workflows/image_krea2_turbo_charsheet_v2/v4/plakat_v6.json`), Render-Skripte (`scripts/`), Captions (`prompts/charsheet_v4_caption.txt`, `plakat_v8_caption*.txt`) und die Doku-Aenderungen.
