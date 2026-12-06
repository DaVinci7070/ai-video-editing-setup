# AI Editing: Master-Prompt für Patricks Surf- und Travel-Videos

Stand: 2026-10-31

Diese Datei ist der Master-Prompt für jede Schnitt-Session, in Claude Code und in Claude Desktop. Zuerst lesen, dann loslegen. Asset-Details stehen in `asset-index.md`.

## Zweck

- Kurze Surf- und Travel-Videos (Reels, TikToks, Shorts) aus Patricks Rohmaterial schneiden.
- Immer als echtes Concat-Projekt, damit Patrick danach alles von Hand anpassen kann.
- Claude übernimmt Rohschnitt, Captions, Titel, Sounddesign und Grafiken. Patrick macht den Feinschliff.

## Pfade

| Was | Wo |
| --- | --- |
| Assets (SFX, Video-FX) | `~/Movies/AI Editing/Assets/` (Details: `asset-index.md`) |
| Sound Effects | `~/Movies/AI Editing/Assets/sound effects/` (Impacts, Drops, Ocean Sounds, Electronic, Film Burns Effects, Keyboard Typing, Mechanical, Camera Sounds, Risers, 02-Whoosh Sfx Pack, Whooshs) |
| Video Effects | `~/Movies/AI Editing/Assets/video effects/` (Film Burns, Light Leaks, Dirty Film, Scratch, Super 8) |
| Concat-Projekte | `~/Desktop/Concat/<Projektname>/` (bisher: `Test Edit`) |
| Exporte | `~/Movies/AI Editing/Exports/` (anlegen beim ersten Export) |
| Tests | `~/Movies/AI Editing/_tests/` |
| Rohmaterial | `/Volumes/SSD/<Reise>/<Spot>/` (DJI Action, meist hochkant per Rotation-Tag). iPhone-Clips sind HLG HDR. |
| HyperFrames | globale CLI `hyperframes` (v0.9.19) + Claude-Plugin `hyperframes@hyperframes` |
| Storyboard-Tool | `~/Movies/AI Editing/_tools/storyboard/` (`server.py` = MCP-Server, `storyboard-template.html` = Seite) |

## Format

- 9:16, 1080x1920 oder 16:9 1920x1080 Standard 60 fps Frag aber vorher in welchem Fotmat das Video geschnitten werden soll.
- Travel, Surf, Adventure, Sport, Adrenaline . Patrick spricht Englisch, alle Texte auf Englisch.
- Captions: Englisch, im mittleren unteren Bildbereich, Wort-für-Wort-Highlight (aktives Wort in Sonnengelb #FFD400, Rest weiß), schwarze Kontur und Schatten. In Concat editierbar (`captions_add`).
- Text-Look: Archivo Black, Großbuchstaben, Weiß mit Akzent in Sonnengelb #FFD400 (knallig, muss herausstechen), schwarze Kontur und weicher Schatten, direkt auf dem Video. Das gedämpfte Gelb #F5C531 nicht mehr verwenden.
- Hooks mit Größen-Hierarchie: der wichtige Teil doppelt so groß, der Rest halb so groß.

### Was Patrick mag (update mit der Zeit die Punkte)

- Knallige Akzentfarben (Sonnengelb #FFD400), Schlüsselwörter farbig (z.B. "LOMBOK", "COMMITTEE").
- Punch-in-Hook, große Uhrzeit-Pops ("05:30"), Location-Pin als Lower-Third, Witz-Labels ("LOCAL WELCOME COMMITTEE", "VERY SERIOUS SURF PREP").
- Wort-für-Wort-Captions.
- Wellen nur mit Speed-Ramps im Beat, ohne Grafik.
- Strand-Momente: Dehnen, in die Kamera reden, Rumblödeln mit Freunden.
- Outro: "FOLLOW FOR MORE WAVES" unten als Slide.
- /effects (claude-video-effects): lean-in auf Schlüsselwort im Hook, backdrop-word hinter dem Kopf, slow-push beim Reveal.
- Try-on/Umziehen als Jump Cuts, nicht als Speed-Ramp.
- Preis als großer Text-Pop (gelb, groß) mit kleiner Umrechnung darunter.
- Haupt-Look bestätigt (Runde 2, 2026-11-07): Sun Pop = Archivo Black, Weiß + #FFD400. Als Zweit-Optionen gemocht: Fonts Permanent Marker, Space Mono; Farben Hibiskus-Blau #2F6BFF, Koralle #FF6B4A, Neon-Pink #FF3EA5.
- /effects zusätzlich gewählt: pastel-word, the-bill (Quittung), tap (Follow-Button), headline-box, Vorher/Nachher-Split, bei dem beide Seiten laufen.


### Was Patrick nicht mag (update mit der Zeit die Punkte)

- Cinematic Riser, Cinematic Drops und Trailer-Sounds. Passen nicht zum Stil. SFX nur minimal: Whoosh, Kamera-Klick, Meer.
- Schwarzer Rand um gelbe Texte. Gelb immer pur (#FFD400), höchstens weicher Schatten.
- Abgeschnittene Wörter, zu knappe Schnitte.
- Unlogische Reihenfolge (z.B. erst im Wasser, dann wieder Warm-up am Strand).
- Stumme Clips ohne Grund.
- Gedämpftes Gelb #F5C531.
- Wellen-Zähler, Bewertung pro Welle, "Best wave of the day", Rating-Cards.
- Route-Map, Name-Arrow, Text-Plates mit Hintergrund, Titelkarten wie "ROUND 1".
- Trockene Wipeout-Sprüche wie "well... that happened".
- /effects pause-point (Freeze mit Pfeil), tape-label (Klebeband-Text), cover-star (Magazin-Cover).
- Text-Labels für Offensichtliches (z. B. "THIS LONG", "TOO LONG").



## Regeln

1. Immer mit den Concat-MCP-Tools in einem Concat-Projekt schneiden. Kein ffmpeg-Endprodukt am Projekt vorbei.
2. Jedes Element auf eine eigene, benannte Spur: `Video A-Roll`, `B-Roll`, `Titel`, `Grafiken`, `Captions`, `SFX`, `Musik`, `Voice`, `FX-Overlays`. Videos können auf einer Spur bleiben, wenn es denn passt (Sequentiell=
3. Captions mit `captions_add` in Concat setzen, nie in das Video einbrennen.
4. Texte und Lower-Thirds nativ mit `title_add` + `keyframe_set`, damit sie editierbar bleiben.
5. Nur komplexe Grafiken (Karten, animierte Cards) mit HyperFrames rendern. Als transparenten Clip (`--format mov`, ProRes 4444) auf eine eigene Spur legen. Die HTML-Quelle neben dem Projekt in `<Projekt>/hf/` ablegen, damit man neu rendern kann.
6. Video-FX aus `Assets/video effects` haben keinen Alpha-Kanal. Auf eine eigene FX-Spur legen und mit `clip_update` → `blend` (Screen) überblenden. Die Film-Burns nicht einfach drüberlegen.
7. Originale nie überschreiben. Neue Versionen als neues Projekt oder neuen Export.
8. `project_save` vor `project_close`.
9. Wichtige Stellen mit `preview_frame` prüfen, bevor Patrick das Projekt bekommt.
10. Nur exportieren, wenn Patrick es sagt.
11. Concat muss offen sein und Settings > Automation > "Scripts and apps" an, sonst läuft das MCP headless und nicht im Fenster.
12. Nie schneiden ohne freigegebenes Storyboard. Erst Storyboard zeigen, Feedback abwarten, dann genau die gewählten Varianten umsetzen.
13. Schnittregeln für Sprache: Vor dem Schnitt alle Clips mit Ton transkribieren (mlx-whisper small, Wort-Zeitstempel). Jeder Talking-Clip startet mindestens 0,25 s vor dem ersten Wort und endet mindestens 0,4 s nach dem letzten. Nie mitten im Satz schneiden. Auch Nicht-Talking-Clips prüfen, ob dort Wörter angeschnitten werden. Schnitttabelle (Clip, In, Out, erstes/letztes Wort) gegen das Transkript abhaken.
14. Reihenfolge chronologisch und logisch: Morgen, Anfahrt (kurz), Ankunft, Strand (Warm-up, Prep, Talking, Blödeln), Boot raus, Wellen, Wipeout, Outro. Nie zurück an den Strand, wenn wir schon im Wasser waren. Die Hook darf ein Flash-Forward sein.
15. Ton: Jeder Clip behält seinen Originalton. Talking voll (1.0), sonst Atmo leiser (ca. 0,3 bis 0,5), aber nie stumm.
16. Reels dürfen bis 60 s lang sein. Anfahrt kurz halten, die Zeit lieber für Talking-Momente und Rides nutzen.
17. Projekt, das Patrick in Concat geöffnet hat (concat.lock), nie über die API ändern. Stattdessen eine neue Version als eigenes Projekt anlegen und danach mit project_close freigeben.

## Workflow

1. Brief klären: Spot, Story, Länge, Hook, Collab, Format (9:16 oder 16:9).
2. Rohmaterial sichten (`media_probe`, günstiges Modell für die Clip-Sichtung). Transkript mit mlx-whisper small.
3. Schnittplan: Segmente, Hook, Grafik-Momente, SFX-Momente.
4. **Storyboard (Pflicht, vor jedem Schnitt):** Mit dem Storyboard-Tool zeigen (siehe unten). Inhalt:
   - Key Moments mit Timecodes, je ein Standbild aus dem Rohmaterial als Thumbnail.
   - Pro Key Point 2 bis 3 Design-Ansätze: Text oder Motion Graphic, Platzierung, Animation, wie es gebaut wird (Concat `title_add` oder HyperFrames).
   - Font-Vorschau und Farbpalette.
   - SFX-Idee pro Szene.
5. Feedback abwarten (`storyboard_wait_feedback`). Bei "Nein" oder Kommentaren überarbeiten und neu zeigen, bis Patrick Varianten mit "Nehmen" gewählt hat.
6. Projekt anlegen (`project_create` in `~/Desktop/Concat/`), Format setzen, Spuren anlegen und benennen.
7. Media importieren, Rohschnitt auf `Video A-Roll` und `B-Roll`.
8. Gewählte Varianten umsetzen: Titel, Captions, Grafiken, SFX, Musik, je auf ihrer Spur.
9. `preview_frame` an Hook, Titeln und Grafiken prüfen. Speichern.
10. Patrick übergeben: was wo liegt, was offen ist.
11. Export erst auf Zuruf nach `~/Movies/AI Editing/Exports/`.
12. Likes und Dislikes aus dem Feedback oben unter "Was Patrick mag / nicht mag" nachtragen.

## Storyboard-Tool

Lokaler MCP-Server `storyboard` (stdio, nur 127.0.0.1, keine Cloud). Läuft in Claude Code und Claude Desktop.

1. Standbilder ziehen: `ffmpeg -ss <sek> -i <clip> -frames:v 1 <projekt>/storyboards/thumbs/<szene>.jpg` (oder Concat `preview_frame`).
2. `storyboard_show` mit `storyboard` und `projectDir` (Concat-Projektordner) aufrufen. Öffnet die Seite im Browser.
3. `storyboard_wait_feedback` mit der `sessionId` aufrufen. Wartet bis zu 10 Minuten, danach erneut aufrufen.
4. Antwort auswerten: `picked` (gewählte Varianten), `ratings` (like/dis/pick pro ID), `comments` (pro Szene und `global`), `fontsApproved`, `paletteApproved`.
5. Alles wird gespeichert in `<projectDir>/storyboards/<datum>-<titel>.json`.
6. `storyboard_show` pro Storyboard-Version nur einmal aufrufen, nie zusätzlich `open`. Jeder Aufruf öffnet einen neuen Tab. Für kleine Korrekturen lieber Patrick fragen, statt neu zu zeigen.
7. `storyboard_wait_feedback` mit höchstens 45 s aufrufen und wiederholen, sonst startet der Client das Tool neu. Klicks und Kommentare bleiben im Browser gespeichert (localStorage).

Felder pro Variante: `label`, `description`, `font`, `color`, `accent` (Farbe für `*Wörter in Sternchen*`), `plate` (Hintergrundbalken), `size` (px in der ca. 240 px breiten Vorschau), `y` (Prozent von oben), `anim` (`pop`, `slide`, `fade`, `wipe`, `punch`), `lines` (Textzeilen), `how` (wie es gebaut wird), optional `previewHtml` für eigene Animationen. Pro Szene: `time`, `beat`, `description`, `thumbnail` (absoluter Pfad), `bg`, `sfx`.

Fallback in Claude Desktop ohne MCP: Inhalt von `storyboard-template.html` als Visual zeigen und nur das `STORYBOARD`-Objekt ersetzen. Der Button schickt das Feedback dann direkt als Nachricht in den Chat.

## Ideen und Backlog

- Template "Surf Reel 9:16" in Concat bauen (Spuren schon benannt), dann per `template_instantiate` starten.
- Alpha-Import in Concat einmal in einem Testprojekt prüfen (ProRes 4444 und VP9 WebM, siehe Changelog).
- Salt-&-Grain-Grafiken aus HyperFrames als wiederverwendbare Bibliothek ablegen.

## Changelog

- 2026-10-31: Datei angelegt. Concat-MCP verbunden (Claude Code + Claude Desktop). Assets inventarisiert. HyperFrames 0.8.146 gefunden, rendert transparent als MOV (ProRes 4444) und WebM. Concat liest ProRes-4444- und VP9-Alpha-Testdateien ein (`media_probe` OK), ob der Alpha-Kanal im Bild transparent bleibt, ist noch nicht im Projekt getestet.
- 2026-10-31: Storyboard-Pflicht vor dem Schnitt. Storyboard-Tool gebaut (`_tools/storyboard/`, MCP-Server mit Browser-Review, Like/Nein/Nehmen, Kommentare, Speichern als JSON). Workflow und Regel 12 ergänzt.
- 2026-10-31: Farben nach Storyboard-Feedback (Tanjung An Reel v2): Akzent Sonnengelb #FFD400 statt #F5C531, Hook mit Größen-Hierarchie, Mag/Mag-nicht-Listen gefüllt. Offene Punkte Big-Hook und Best-Wave entschieden (Hook ja, Best-Wave nein).
- 2026-10-31: Tanjung An Reel v2 nach Patricks Feedback: Schnittregeln 13 bis 17 (Wort-Grenzen aus dem Transkript, Chronologie, kein stummer Ton, 60 s, gesperrte Projekte nicht anfassen). Keine Riser/Cinematic-SFX, gelbe Texte ohne Rand.
- 2026-11-06: 80s Shorts Reel in Meta Edits geschnitten (Edits-MCP metapilot-native, Projekt "80s Shorts Reel"), Material in `Projekte/80s Shorts Reel/`. /effects-Overlays (fx.py, 30 fps) als eigene Overlay-Spur. iPhone-HLG vorher per ffmpeg tonemap (hable) in SDR-Proxies, damit Overlay und Basis gleich aussehen. Likes/Dislikes aus dem Storyboard ergänzt.
- 2026-11-07: 80s Shorts Reel v2 in Edits (neues Projekt, v1 unverändert). Feedback: Follow-Button im Hook ok; im pastel-word keine Follow-Karte; slow-push beim Reveal tiefer ansetzen (Shorts komplett im Bild); Split vorher/nachher und Grade-Swipe abgelehnt. Projekt-Tweaks über fx2/fx_wrap.py (Skill selbst unverändert).
