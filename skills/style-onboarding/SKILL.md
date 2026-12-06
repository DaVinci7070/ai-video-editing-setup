---
name: style-onboarding
description: Erarbeitet mit einem neuen Nutzer seinen Video-Stil (Fonts, Farben, Hook-, Caption-, Label- und Outro-Look, Sounds, Pacing), bevor das erste Video geschnitten wird. Interview, optional Referenz-Reels, dann ein Stil-Storyboard im Storyboard-Tool, danach schreibt der Skill das Ergebnis in den Master-Prompt CLAUDE.md. Nutzen bei "Stil erarbeiten", "style onboarding", "Einführung", "wie soll mein Video aussehen", "/style-onboarding" oder wenn CLAUDE.md noch Platzhalter in spitzen Klammern hat.
---

# Style Onboarding

Ziel: Am Ende steht ein ausgefüllter Master-Prompt (`~/Movies/AI Editing/CLAUDE.md`) mit Text-Look, Farben und gefüllten Listen "Was ich mag" und "Was ich nicht mag". Danach kann der erste echte Schnitt starten.

Der Stil entsteht durch Auswählen, nicht durch Beschreiben. Die meisten wissen nicht, was sie wollen, aber sofort, was ihnen gefällt. Deshalb kurz fragen, dann schnell Varianten zeigen.

## Ablauf

### 1. Kurzes Interview (eine Frage nach der anderen, max. 6)

1. Worum geht es in deinen Videos (Nische, z. B. Surf, Travel, Food, Fitness)?
2. Plattformen und Format (Reels/TikTok 9:16, YouTube 16:9)? Sprache der Texte?
3. Beschreib den Vibe in drei Wörtern (z. B. "laut, lustig, sonnig" oder "ruhig, ästhetisch, cineastisch").
4. Welche 2-3 Creator oder Reels findest du gut? Und was gefällt dir gar nicht?
5. Redest du in die Kamera, oder ist es eher Musik + Bilder?
6. Sound: eher minimal (Whoosh, Klick, Atmo), eher viel Sounddesign, oder fast nur Musik?

Alles, was schon in `CLAUDE.md` steht, nicht erneut fragen.

### 2. Referenzen analysieren (optional)

Hat der Nutzer Referenz-Reels als Dateien (z. B. in `~/Movies/AI Editing/Assets/references/good` und `/bad`), pro Video ein paar Standbilder ziehen (`ffmpeg -ss <sek> -i <datei> -frames:v 1 <ziel>.jpg`) und kurz festhalten: Hook-Art, Caption-Stil, Fonts, Farben, Effekte, Schnitttempo, Sound. Instagram- oder TikTok-Links lassen sich meist nicht laden; dann um eine Beschreibung oder Screenshots bitten.

### 3. Stil-Storyboard bauen

Grundlage ist [style-intro.storyboard.json](style-intro.storyboard.json): 7 Fonts, 8 Farben und 7 Stil-Fragen (Hook, Captions, Ort/Lower-Third, Zahlen-Pop, Humor-Label, Action, Outro), je 3 Varianten.

Anpassen, bevor es gezeigt wird:

- Texte in den Varianten auf die Nische und Sprache des Nutzers umschreiben (z. B. Food statt Surf).
- Varianten, die laut Interview klar nicht passen, durch passendere ersetzen.
- Wenn Rohmaterial da ist: pro Szene ein Standbild als `thumbnail` (absoluter Pfad) setzen, dann sieht der Nutzer die Texte auf seinem eigenen Material.
- Erkenntnisse aus den Referenzen als zusätzliche Variante einbauen.
- Nur Fonts verwenden, die die Storyboard-Seite lädt (Archivo Black, Anton, Bebas Neue, Inter, Permanent Marker, Courier Prime, Fraunces) oder per `previewHtml` eigene einbinden.

Dann:

1. `storyboard_show` mit dem angepassten Storyboard und `projectDir` = `~/Movies/AI Editing/_style` (einmal pro Version aufrufen).
2. `storyboard_wait_feedback` mit höchstens 45 s Timeout, wiederholen bis Feedback kommt.

Ohne Storyboard-MCP (z. B. reiner Chat): Inhalt von `storyboard-template.html` als Visual zeigen und nur das `STORYBOARD`-Objekt ersetzen.

### 4. Zweite Runde (wenn nötig)

Bei vielen "Nein" oder unklaren Picks eine zweite, kleinere Runde zeigen: nur die offenen Fragen, Varianten näher an dem, was geliked wurde (z. B. gewählter Font mit drei Akzentfarben). Höchstens drei Runden.

### 5. Ergebnis in CLAUDE.md schreiben

`~/Movies/AI Editing/CLAUDE.md` aktualisieren (vorher Kopie als `CLAUDE.md.bak`):

- **Format:** Format, Sprache, Caption-Stil (Position, Highlight-Farbe), Text-Look (Font, Groß/klein, Haupt- und Akzentfarbe, Schatten/Kontur), Hook-Regel.
- **Was ich mag:** jede gewählte oder gelikte Variante als konkreter Punkt (z. B. "Uhrzeit als großer Pop in #FFD400 mit kleiner Zeile darunter").
- **Was ich nicht mag:** jede abgelehnte Variante und Kommentare wie "zu verspielt".
- **Zweit-Optionen:** gelikte, aber nicht gewählte Fonts und Farben.
- **Changelog:** "<Datum>: Stil per Style-Onboarding erarbeitet."

Danach dem Nutzer den Stil in 5 Zeilen zusammenfassen und darauf hinweisen: Wer den Master-Prompt in die Projekt-Anweisungen in Claude Desktop kopiert hat, muss ihn dort neu einfügen.

### 6. Optional: Stil als eigener Skill

Wenn der Nutzer mehrere Looks will (z. B. für Trial Reels), den Stil zusätzlich als eigenen Skill unter `~/.claude/skills/<name>-style/SKILL.md` ablegen, mit Fonts, Farben, Regeln und Beispiel-Varianten.

## Regeln

- Nichts schneiden und nichts exportieren. Dieser Skill legt nur den Stil fest.
- Kein Wissen erfinden: Was der Nutzer nicht gewählt hat, kommt nicht als Vorliebe in die Datei.
- Bestehende Likes/Dislikes in `CLAUDE.md` nicht löschen, nur ergänzen. Bei Widersprüchen nachfragen.
