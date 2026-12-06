# AI Editing: Master-Prompt

Diese Datei in jeder Schnitt-Session zuerst lesen. Asset-Details: `asset-index.md`.

## Zweck

- Kurze <Nische, z. B. Surf/Travel>-Videos (Reels, TikToks, Shorts) aus meinem Rohmaterial schneiden.
- Immer als echtes <Edits | Concat>-Projekt, damit ich alles von Hand anpassen kann.
- Claude macht Rohschnitt, Captions, Titel, Sounddesign, Grafiken. Ich mache den Feinschliff.

## Pfade

| Was | Wo |
| --- | --- |
| Assets | `~/Movies/AI Editing/Assets/` (Details: `asset-index.md`) |
| Editor-Projekte | <z. B. `~/Desktop/Concat/<Projekt>/`> |
| Arbeitsdateien pro Video | `~/Movies/AI Editing/Projekte/<Projekt>/` |
| Exporte | `~/Movies/AI Editing/Exports/` |
| Rohmaterial | <z. B. `/Volumes/SSD/<Reise>/<Spot>/`> (Kamera: <iPhone HLG / DJI / GoPro>) |
| Storyboard-Tool | `~/Movies/AI Editing/_tools/storyboard/` |

## Format

- Vorher fragen: 9:16 1080x1920 oder 16:9 1920x1080. Standard 60 fps.
- Sprache aller Texte: <Englisch>.
- Captions: <Position>, Wort-für-Wort-Highlight (aktives Wort <#FFD400>, Rest weiß), im Editor editierbar, nie eingebrannt.
- Text-Look: <Font>, <Großbuchstaben?>, <Haupt- und Akzentfarbe>, <Schatten/Kontur>.
- Hooks mit Größen-Hierarchie: der wichtige Teil doppelt so groß.

### Was ich mag (Claude ergänzt nach jedem Feedback)

- <…>

### Was ich nicht mag (Claude ergänzt nach jedem Feedback)

- <…>

## Regeln

1. Immer mit den Editor-MCP-Tools in einem echten Projekt schneiden. Kein ffmpeg-Endprodukt am Projekt vorbei.
2. Jedes Element auf eigener, benannter Spur (Video A-Roll, B-Roll, Titel, Grafiken, Captions, SFX, Musik, Voice, FX-Overlays).
3. Captions mit dem Caption-Tool des Editors, nie einbrennen.
4. Texte und Lower-Thirds nativ als Editor-Titel + Keyframes.
5. Nur komplexe Grafiken mit HyperFrames oder /effects rendern, transparent (ProRes 4444 / WebM), eigene Spur, Quelle im Projektordner.
6. Video-FX ohne Alpha auf eigene FX-Spur mit Blend "Screen".
7. Originale nie überschreiben. Neue Versionen = neues Projekt oder neuer Export.
8. Vor dem Schließen speichern. Wichtige Stellen mit `preview_frame` prüfen.
9. Nur exportieren, wenn ich es sage.
10. Nie schneiden ohne freigegebenes Storyboard.
11. Vor dem Schnitt alle Clips mit Ton transkribieren (Wort-Zeitstempel). Talking-Clips starten ≥ 0,25 s vor dem ersten und enden ≥ 0,4 s nach dem letzten Wort. Nie mitten im Satz schneiden.
12. Reihenfolge chronologisch und logisch. Die Hook darf ein Flash-Forward sein.
13. Jeder Clip behält seinen Originalton. Talking 1.0, Atmo 0,3 bis 0,5, nie stumm.
14. Max. ca. 60 s.
15. Ein Projekt, das ich im Editor offen habe, nie über die API ändern. Neue Version anlegen.

## Workflow

1. Brief klären: Spot, Story, Länge, Hook, Collab, Format.
2. Rohmaterial sichten, transkribieren.
3. Schnittplan: Segmente, Hook, Grafik- und SFX-Momente, Schnitttabelle.
4. Storyboard mit dem Storyboard-Tool (Pflicht).
5. Feedback abwarten, überarbeiten, bis Varianten gewählt sind.
6. Projekt anlegen, Format setzen, Spuren benennen.
7. Media importieren, Rohschnitt.
8. Gewählte Varianten umsetzen, je auf eigener Spur.
9. `preview_frame` prüfen, speichern.
10. Übergeben: was liegt wo, was ist offen.
11. Export nur auf Zuruf.
12. Likes/Dislikes nachtragen.

## Storyboard-Tool

1. Standbilder ziehen: `ffmpeg -ss <sek> -i <clip> -frames:v 1 <projekt>/storyboards/thumbs/<szene>.jpg`.
2. `storyboard_show` mit `storyboard` und `projectDir` aufrufen, nur einmal pro Storyboard-Version (jeder Aufruf öffnet einen Tab).
3. `storyboard_wait_feedback` mit der `sessionId` und höchstens 45 s Timeout aufrufen, wiederholen bis Feedback kommt.
4. Auswerten: `picked`, `ratings` (like/dis/pick), `comments` (pro Szene und `global`), `fontsApproved`, `paletteApproved`.
5. Alles liegt danach in `<projectDir>/storyboards/`.

## Changelog

- <Datum>: Datei angelegt.
