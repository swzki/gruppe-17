# Gruppe 17 – KI in der Medienproduktion

**Projekt:** Musikvideo, 3–5 Minuten, vollständig KI-generiert (lokal: FLUX.1 dev, Wan 2.2, ACE-Step 1.5)

**Exposé-Kandidaten (Abgabe 08.11.):**
- `final/expose/echo-im-rost.md` – Roboter „Prima“ in einer von der Natur zurückeroberten Stadt (diese Sitzung, LE-3-Workflow mit Kritik-Runde); in Produktion
- `work/verworfen/gravity-of-wild.md` – zwei Gorillas tanzen sich in die Freiheit (Fabian, 02.11.); nicht in Produktion

## Ordnerstruktur

| Ordner | Inhalt |
| --- | --- |
| `final/` | Fertige Ergebnisse: `final/renders/` (Hauptbilder), `final/expose/` (Exposé, Drehbuch, Storyboard, Präsentation + Assets), `final/themes/` (Präsentations-Theme) |
| `work/` | Zwischenergebnisse: `work/renders/` (Plakat-/Charsheet-/Keyframe-Durchläufe), `work/audio/` (Song-Entwurf), `work/shotlist/` (vorläufige Shotlist + Schema), `work/prompts/` (frühere Prompt-Entwürfe), `work/scripts/` (historische Render-/Fix-Skripte), `work/Ideen/`, `work/verworfen/` (verworfen); `work/kritik_ergebnis.md` = Kritiker-Output der Exposé-Runde |
| `prompts/` | Exposé-Prompt-Workflow: Template (`expose.txt`), Entwurf, Kritik, Überarbeitung |
| `comfy_workflows/`, `workflows/`, `scripts/` | Produktions-Werkzeuge (ComfyUI-Workflows, Render-Skripte) |
| `log.md` | Alle Generierungen: Modell, Version, Seed, Parameter, Laufzeit, Entscheidungen |
| `assets.md` | Quellen, Lizenzen, Rechte-Status |

## Pipeline (geplant)

Exposé → Drehbuch → Storyboard → Shotlist (JSON) → Song (ACE-Step) → Master-Posen (FLUX.1 dev + IP-Adapter/LoRA) → I2V-Clips (Wan 2.2) → Schnitt & Mix → Film + Poster
