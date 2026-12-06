# AI Video Editing Setup

🇬🇧 **English version: [README.en.md](README.en.md)**

Mein Setup, mit dem Claude kurze Surf- und Travel-Videos (Reels, TikToks, Shorts) vorschneidet: Rohschnitt, Captions, Titel, Sounddesign und Motion Graphics. Das Ergebnis ist immer ein **echtes, editierbares Projekt** in einem Editor (Concat oder Meta Edits), den Feinschliff mache ich selbst.

Dieses Repo enthält die Doku, meinen Master-Prompt, die selbstgebauten Tools und Skripte, um das Setup auf einem neuen Mac wieder aufzubauen. **Keine Videos, keine lizenzierten Assets, keine Tokens.**

**Referenz-Edit**, so sieht ein Ergebnis aus diesem Setup aus: [Instagram Reel](https://www.instagram.com/reel/DferjFygIH8/)

Ich arbeite dabei hauptsächlich in der **Claude Desktop App**: ein Projekt mit meinem Master-Prompt als Anweisungen, und jeder Schnitt-Job läuft dort als eigener Chat. Unter der Haube führt Claude Code auf dem Mac die Befehle aus (Whisper, HyperFrames, Editor-MCP). Das Terminal (`claude`) geht genauso, ist aber eher für Entwickler.

> **Einrichtung per Agent:** [AGENTS.md](AGENTS.md) führt Claude Schritt für Schritt durch die Einrichtung. Repo herunterladen, in Claude Desktop (Code-Tab, Ordner = Repo) oder im Terminal mit `claude` öffnen und sagen: *"Richte das Setup nach AGENTS.md ein."*

---

## Inhalt

1. [Architektur](#1-architektur)
2. [Repo-Struktur](#2-repo-struktur)
3. [Benötigte Software](#3-benötigte-software)
4. [Einrichtung](#4-einrichtung)
5. [Der Schnitt-Workflow mit Edits](#5-der-schnitt-workflow-mit-edits)
6. [Bekannte Grenzen und Troubleshooting](#6-bekannte-grenzen-und-troubleshooting)
7. [Skills und Credits](#7-skills-und-credits)
8. [Lizenz](#lizenz)

---

## 1. Architektur

```
 Rohmaterial (/Volumes/SSD/<Reise>/<Spot>/, iPhone, DJI Action)
        │
        ▼
 Claude Desktop: Projekt mit Master-Prompt, ein Chat pro Job
 (führt Claude Code auf dem Mac aus; alternativ Terminal. Vom Handy über die Claude App)
        │  liest ──► ~/Movies/AI Editing/CLAUDE.md   (Regeln, Stil, Pfade, Likes/Dislikes)
        │            ~/Movies/AI Editing/asset-index.md (SFX- und FX-Bibliothek)
        │
        ├─ mlx-whisper / whisper.cpp ─► Transkript mit Wort-Zeitstempeln (kein Wort wird angeschnitten)
        ├─ Storyboard-MCP (lokal) ────► Browser-Seite: pro Szene Varianten wählen, liken, ablehnen
        ├─ HyperFrames CLI + Skills ──► transparente Motion Graphics (ProRes 4444 .mov / VP9 .webm)
        ├─ /effects Skill ────────────► Social-Effekte (backdrop-word, lean-in, slow-push, the-bill …)
        └─ Editor-MCP ────────────────► baut das ECHTE Projekt: Clips, Captions, Titel, SFX auf eigenen Spuren
              ├─ Option A: Concat (concat --mcp, stdio, über tools/concat-adapter)
              └─ Option B: Meta Edits (metapilot-native, HTTP auf 127.0.0.1:19501, Bearer-Token)
        │
        ▼
 Ich öffne das Projekt im Editor, Feinschliff, Export
```

Die Grundideen:

- **Nie ein fertiges MP4 am Projekt vorbei rendern.** Claude baut ein Projekt im Editor, alles bleibt editierbar.
- **Ein Master-Prompt** (`CLAUDE.md` im Arbeitsordner) hält Pfade, Format, Stil, Regeln und meine Likes/Dislikes. Claude liest ihn vor jedem Job und pflegt die Listen nach jedem Feedback.
- **Storyboard vor dem Schnitt.** Claude zeigt pro Key Moment 2 bis 3 Design-Varianten im Browser, ich klicke, erst dann wird geschnitten.
- **Transkript-genaue Schnitte.** Jeder Schnitt wird gegen Wort-Zeitstempel geprüft.

| Komponente | Rolle | Wo es lebt |
| --- | --- | --- |
| Master-Prompt | Regeln, Stil, Workflow | `~/Movies/AI Editing/CLAUDE.md` (Kopie: [workspace/CLAUDE.md](workspace/CLAUDE.md)) |
| Asset-Index | Liste aller SFX/FX mit Dauer | `~/Movies/AI Editing/asset-index.md` (Kopie: [workspace/asset-index.md](workspace/asset-index.md)) |
| Storyboard-MCP | Review-Seite + Feedback als JSON | `~/Movies/AI Editing/_tools/storyboard/` (Quelle: [tools/storyboard](tools/storyboard)) |
| Concat-Adapter | Ergänzt fehlende Cache-Felder in Concats `tools/list` | `~/.claude/mcp-adapters/concat-adapter/adapter.py` (Quelle: [tools/concat-adapter](tools/concat-adapter)) |
| Edits-MCP | Bridge zur Meta-Edits-App | `http://127.0.0.1:19501/mcp`, läuft nur bei offener App |
| HyperFrames | Motion Graphics in HTML/GSAP, transparenter Render | CLI global (npm), Claude-Plugin `hyperframes@hyperframes` |
| /effects | 51 Social-Video-Effekte | `~/Documents/claude-skills/claude-video-effects`, Symlink `~/.claude/skills/effects` |
| effects-Tweaks | Projektspezifische Varianten ohne den Skill zu ändern | [tools/effects-tweaks/fx_wrap.py](tools/effects-tweaks/fx_wrap.py) |

---

## 2. Repo-Struktur

```
.
├── README.md                 ← diese Datei (Deutsch)
├── README.en.md              ← English version
├── AGENTS.md                 ← Schritt-für-Schritt-Anleitung für einen Einrichtungs-Agent
├── CLAUDE.md                 ← verweist Claude Code auf AGENTS.md
├── .env.example              ← Platzhalter für Edits-MCP-URL und Token (echte Werte nur in .env)
├── .gitignore                ← Medien, Assets, .env, Caches bleiben draußen
├── workspace/
│   ├── CLAUDE.md             ← mein eigener Master-Prompt als Beispiel (install-workspace.sh --example)
│   ├── CLAUDE.template.md    ← neutrale Vorlage, Standard für neue Nutzer
│   └── asset-index.md        ← Index meiner SFX/FX (nur Dateinamen, die Dateien selbst nicht)
├── tools/
│   ├── storyboard/           ← Storyboard-MCP-Server (Python stdlib) + HTML-Vorlage
│   ├── concat-adapter/       ← stdio-Adapter für Concat
│   └── effects-tweaks/       ← fx_wrap.py (pastel-word ohne Karte, slow-push tiefer)
├── skills/
│   ├── style-onboarding/     ← eigener Skill: Stil mit dem Nutzer erarbeiten + Einführungs-Storyboard
│   ├── effects/              ← claude-video-effects (MIT), Stand 93140a9
│   └── hyperframes/          ← HyperFrames-Skills (Apache 2.0), Stand 0.9.19
└── scripts/
    ├── doctor.sh             ← prüft, was installiert ist und was fehlt
    ├── install-workspace.sh  ← legt ~/Movies/AI Editing an und kopiert Tools/Prompt hinein
    └── register-mcp.sh       ← registriert die MCP-Server in Claude Code (liest .env)
```

---

## 3. Benötigte Software

Stand Dezember 2026, auf meinem Mac geprüft. Basics wie Homebrew, Node.js, Python 3.11+ und Google Chrome werden vorausgesetzt.

| Software | Version bei mir | Wofür | Installation |
| --- | --- | --- | --- |
| Claude Code | aktuell halten (`claude update`) | Agent, MCP-Client | `curl -fsSL https://claude.ai/install.sh \| bash` |
| ffmpeg | 8.0.1 | Probe, Standbilder, HDR-Tonemapping | `brew install ffmpeg` |
| mlx-whisper | 0.4.3 | Transkript mit Wort-Zeitstempeln (Modell `small`) | `uv tool install mlx-whisper` |
| whisper.cpp | 1.9.5 | Captions für HyperFrames | `brew install whisper-cpp` |
| HyperFrames CLI | 0.9.19 | Motion Graphics, transparenter Render | `npm install -g hyperframes` |
| **Editor A: Meta Edits** | 454.0.0 | Mein aktueller Haupt-Editor | Mac App Store / Meta |
| Edits-MCP-Bridge (`metapilot-native`) | – | ~270 Tools für Edits | inoffizielle Bridge, URL + Token aus ihrer Companion-App. Ohne Bridge: Concat nutzen |
| Claude Desktop | aktuell | Projekt + Chats (Weg A) | <https://claude.com/download> |
| **Editor B: Concat** | 0.2.8 getestet | Desktop-Editor mit eingebautem MCP | <https://github.com/jub0t/Concat/releases> |

Die Skills (HyperFrames, /effects) liegen im Repo unter [skills/](skills), siehe [Abschnitt 7](#7-skills-und-credits).

## 4. Einrichtung

Es gibt zwei Wege, Claude zu benutzen. Die Installation (4.1 bis 4.5) ist für beide gleich, der Unterschied ist, wo du danach arbeitest:

| | **Weg A: Claude Desktop (empfohlen für Einsteiger)** | Weg B: Terminal (Claude Code CLI) |
| --- | --- | --- |
| Für wen | Alle ohne Terminal-Erfahrung | Entwickler |
| Wo der Master-Prompt lebt | Als **Projekt-Anweisungen** in einem Claude-Projekt, plus `~/Movies/AI Editing/CLAUDE.md` | `~/Movies/AI Editing/CLAUDE.md`, wird beim Start im Ordner automatisch geladen |
| Ein Schnitt-Job | Neuer Chat im Projekt | `cd ~/Movies/AI\ Editing && claude` |
| Vom Handy | Claude App, Projekt öffnen (Mac muss an sein) | Remote Control |

Am einfachsten lässt du die Einrichtung von Claude machen: Repo herunterladen, in Claude Desktop im **Code-Tab** eine Session mit dem Repo-Ordner starten (oder im Terminal `claude` im Repo) und *"Richte das Setup nach AGENTS.md ein"* sagen. Von Hand geht es so:

### 4.1 Repo holen und prüfen

```bash
git clone https://github.com/DaVinci7070/ai-video-editing-setup.git ~/Documents/Projects/ai-video-editing-setup
cd ~/Documents/Projects/ai-video-editing-setup
./scripts/doctor.sh
```

`doctor.sh` listet, was da ist und was fehlt. Fehlendes mit den Befehlen aus Abschnitt 3 installieren.

### 4.2 Arbeitsordner anlegen

```bash
./scripts/install-workspace.sh
```

Das legt `~/Movies/AI Editing/` mit `Assets/`, `Projekte/`, `Exports/`, `_tests/`, `_tools/` an, kopiert den Storyboard-Server nach `_tools/storyboard/`, den Concat-Adapter nach `~/.claude/mcp-adapters/concat-adapter/` und die neutrale Master-Prompt-Vorlage als `CLAUDE.md` in den Arbeitsordner. Mit `./scripts/install-workspace.sh --example` bekommst du stattdessen meinen eigenen Master-Prompt mit meinem Surf/Travel-Stil als Startpunkt. **Bestehende Dateien werden nie überschrieben**, das Skript legt dann eine `.new`-Datei daneben.

Danach fehlt nur noch deine eigene Effects-Bibliothek (nächster Schritt).

### 4.3 Eigene Effects-Bibliothek anlegen (Sounds und Video-FX)

Meine Sound- und Video-Effekte sind gekaufte bzw. lizenzierte Packs und deshalb **nicht im Repo**. Du brauchst eine eigene Sammlung. Ohne sie funktioniert alles, nur Sounddesign und Film-Look fallen weg.

**So legst du sie an:**

```
~/Movies/AI Editing/Assets/
├── sound effects/
│   ├── Whooshs/            ← Übergänge, Text-Pops
│   ├── Camera Sounds/      ← Klick bei Uhrzeit-Pops, Fotos, Freeze-Frames
│   ├── Ocean Sounds/       ← Atmo unter Wellen- und Strand-Szenen
│   ├── Impacts/ Drops/ Risers/ Keyboard Typing/ Mechanical/ …
└── video effects/
    ├── Film Burns/         ← Übergänge zwischen Szenen
    ├── Light Leaks/        ← warmer Look bei Sonnenaufgang, Reveals
    ├── Super 8/ Dirty Film/ Scratch/   ← Retro-Textur für Throwbacks
```

Ordnernamen sind frei wählbar, Unterordner pro Kategorie helfen Claude beim Aussuchen. Gute kostenlose Quellen: Pixabay, Mixkit, freesound.org (Lizenz pro Datei prüfen).

**So nutzt Claude die Bibliothek:**

1. **Index:** Claude scannt `Assets/` und schreibt `asset-index.md`: jede Datei mit Dauer (`ffprobe`) und ob ein Video-FX einen Alpha-Kanal hat. Den Index liest Claude vor jedem Schnitt, statt jedes Mal die Ordner zu durchsuchen. Prompt dafür:

   ```text
   Scanne ~/Movies/AI Editing/Assets und schreib asset-index.md neu: ein Abschnitt
   pro Ordner, jede Datei mit Dauer (ffprobe), bei Video-FX ob ein Alpha-Kanal da ist.
   Nichts verschieben oder umbenennen.
   ```

2. **Storyboard:** Pro Szene schlägt Claude eine SFX-Idee aus dem Index vor (z. B. Whoosh auf dem Hook-Text, Kamera-Klick auf "05:30", Meeresrauschen unter den Wellen). Du bestätigst oder streichst sie im Storyboard.
3. **Schnitt:** Sounds landen auf der Spur `SFX`, leise gemischt. Video-FX haben meist **kein Alpha** und kommen auf eine eigene Overlay-Spur: in Concat mit Blend-Modus **Screen**, in Edits (kein Screen-Modus) als Overlay mit reduzierter Deckkraft oder vorher per ffmpeg (`blend=all_mode=screen`) auf den Clip gerechnet.
4. **Lernschleife:** Welche Sounds du magst oder ablehnst, schreibt Claude in die Likes/Dislikes im Master-Prompt (bei mir: nur Whoosh, Kamera-Klick, Meer, keine Cinematic-Riser).

Kopiere die Packs nach `~/Movies/AI Editing/Assets/` und lass Claude danach den Index schreiben. `workspace/asset-index.md` im Repo zeigt als Beispiel, wie meiner aussieht.

### 4.4 HyperFrames und /effects

Beide Skills liegen im Repo (ohne Mediendateien). Offizielle Installation, empfohlen, weil sie Updates und Beispiel-Sounds mitbringt:

```bash
npm install -g hyperframes            # bei esbuild-Fehler: npm install -g --allow-scripts=esbuild hyperframes
claude plugin marketplace add heygen-com/hyperframes
claude plugin install hyperframes@hyperframes
hyperframes doctor

git clone https://github.com/Vibha-Ramprakash/claude-video-effects ~/Documents/claude-skills/claude-video-effects
ln -s ~/Documents/claude-skills/claude-video-effects ~/.claude/skills/effects
```

Offline oder auf genau dem getesteten Stand geht es auch aus dem Repo:

```bash
mkdir -p ~/.claude/skills
cp -R skills/effects ~/.claude/skills/effects
for s in skills/hyperframes/*/; do cp -R "$s" ~/.claude/skills/; done
```

Für /effects danach die Python-Abhängigkeiten laut `skills/effects/README.md` installieren (`scripts/setup.sh`, MediaPipe, OpenCV).

### 4.5 MCP-Server registrieren

```bash
cp .env.example .env      # dann EDITS_MCP_TOKEN in .env eintragen, .env wird nie committed
./scripts/register-mcp.sh
```

Das Skript registriert in Claude Code (User-Scope):

| Name | Typ | Ziel |
| --- | --- | --- |
| `concat` | stdio | `python3 -I ~/.claude/mcp-adapters/concat-adapter/adapter.py` (startet `concat --mcp`) |
| `storyboard` | stdio | `python3 -I ~/Movies/AI Editing/_tools/storyboard/server.py` |
| `metapilot-native` | http | `$EDITS_MCP_URL` mit `Authorization: Bearer $EDITS_MCP_TOKEN` |

Danach Claude Code neu starten und mit `/mcp` prüfen. Concat muss offen sein und unter **Settings → Automation → "Scripts and apps"** freigegeben sein, Edits muss offen sein, sonst sind die Server weg.

Für Claude Desktop den `storyboard`- und `concat`-Eintrag analog in `~/Library/Application Support/Claude/claude_desktop_config.json` unter `mcpServers` eintragen.

### 4.6 Claude-Desktop-Projekt anlegen (Weg A)

1. **Claude Desktop** installieren (<https://claude.com/download>) und anmelden. Der Code-Tab nutzt dieselben MCP-Server wie Claude Code, deshalb reicht Schritt 4.5.
2. In Claude ein neues **Projekt** anlegen, z. B. "Social Media Editing".
3. In die **Projekt-Anweisungen** den Master-Prompt einfügen: den kompletten Inhalt von `~/Movies/AI Editing/CLAUDE.md`. Alternativ nur einen Verweis, damit du die Datei nur an einer Stelle pflegst:

   ```text
   Vor jedem Videoschnitt- oder Editing-Job zuerst ~/Movies/AI Editing/CLAUDE.md
   lesen und deren Regeln befolgen (Assets: ~/Movies/AI Editing/Assets, Storyboard
   vor dem Schnitt, editierbare Elemente auf eigenen Spuren).
   ```

4. Dem Projekt den Ordner `~/Movies/AI Editing` als Arbeitsordner geben, damit Claude dort lesen und schreiben darf.
5. Jeden Schnitt-Job als neuen Chat im Projekt starten, z. B. mit dem Brief aus Abschnitt 5. Die Mac-Apps (Edits oder Concat) müssen dabei offen sein.

Wichtig: Wenn Claude nach Feedback deine Likes/Dislikes in `CLAUDE.md` nachträgt und du den Prompt in die Projekt-Anweisungen kopiert hast, kopier ihn ab und zu neu hinein. Mit der Verweis-Variante entfällt das.

### 4.7 Stil erarbeiten (Style Onboarding)

Bevor du dein erstes Video schneiden lässt, erarbeitet der Skill [style-onboarding](skills/style-onboarding/SKILL.md) mit dir deinen Look. Installieren:

```bash
cp -R skills/style-onboarding ~/.claude/skills/style-onboarding
```

Dann im Claude-Projekt (oder Terminal) sagen: *"Lass uns meinen Stil erarbeiten"* oder `/style-onboarding`. Ablauf:

1. **Kurzes Interview:** Nische, Plattform, Vibe in drei Wörtern, Creator die du magst, Sound-Vorlieben.
2. **Optional Referenz-Reels:** Leg Videos, die du gut oder schlecht findest, nach `Assets/references/good` und `/bad`. Claude analysiert Hook, Captions, Fonts, Farben, Tempo.
3. **Stil-Storyboard:** Claude zeigt im Storyboard-Tool [ein Einführungs-Storyboard](skills/style-onboarding/style-intro.storyboard.json) mit 7 Fonts, 8 Farben und 7 Stil-Fragen (Hook, Captions, Ort, Zahlen-Pop, Humor-Label, Action, Outro), je 3 Varianten, auf Wunsch mit Standbildern aus deinem eigenen Material. Du klickst "Nehmen", "Like" oder "Nein".
4. **Ergebnis:** Claude trägt deinen Look und deine Likes/Dislikes in `CLAUDE.md` ein. Ab dann gilt dieser Stil für jeden Schnitt und wird mit jedem Feedback genauer.

### 4.8 Smoke-Test

Im Claude-Projekt einen neuen Chat starten (oder im Arbeitsordner `claude`) und:

```text
Lies CLAUDE.md. Mach einen Smoke-Test: Transkribiere einen kurzen Testclip mit
mlx-whisper small (Wort-Zeitstempel), zeig ein Mini-Storyboard mit einer Szene
über das Storyboard-Tool und leg in Edits (oder Concat) ein Testprojekt in
_tests/ mit einem Titel "HELLO" an. Prüf mit preview_frame und schließ das Projekt.
```

---

## 5. Der Schnitt-Workflow mit Edits

Referenz für das Ergebnis: [dieses Reel](https://www.instagram.com/reel/DferjFygIH8/). Die vollständigen Regeln stehen in [workspace/CLAUDE.md](workspace/CLAUDE.md).

```mermaid
flowchart TD
    A["Rohmaterial<br/>SSD, iPhone, DJI"] --> B["1 Brief<br/>Spot, Story, Länge, Hook, Format"]
    B --> C["2 Sichten und transkribieren<br/>ffprobe, mlx-whisper (Wort-Zeitstempel)"]
    C --> D["3 Schnittplan<br/>chronologisch, Schnitttabelle gegen Transkript"]
    L[("Assets<br/>Sounds und Video-FX<br/>asset-index.md")] -.-> D
    D --> E["4 Storyboard im Browser<br/>Standbilder, 2-3 Varianten pro Szene, SFX-Ideen"]
    E -- "Nein / Kommentare" --> D
    E -- "Varianten gewählt" --> F["5 Edits-Projekt bauen<br/>über metapilot-native MCP"]
    F --> G["Rohschnitt + Originalton<br/>Captions Wort für Wort<br/>Titel, Hook, Lower-Thirds"]
    G --> H["Grafiken: HyperFrames, /effects<br/>Sounds und FX aus Assets"]
    H --> I["6 Prüfen<br/>Preview-Frames, speichern, schließen"]
    I --> J["7 Feinschliff in Edits<br/>von Hand"]
    J -- "Feedback" --> K["Neue Version als eigenes Projekt<br/>Likes/Dislikes in CLAUDE.md"]
    K --> F
    J -- "passt" --> M["8 Export<br/>nur auf Zuruf"]
```

**Die Schritte im Detail:**

1. **Brief:** Ich sage Claude Spot, Story, Länge (max. 60 s), Hook-Idee, Collab und Format (9:16 oder 16:9, 60 fps). Claude fragt nach, was fehlt.
2. **Sichten und transkribieren:** Claude prüft jeden Clip und transkribiert alles mit Ton mit Wort-Zeitstempeln (mlx-whisper oder die Transkription von Edits). So wird nie ein Wort angeschnitten.
3. **Schnittplan:** Segmente in logischer Reihenfolge (Morgen, kurze Anfahrt, Strand, Boot, Wellen, Wipeout, Outro), dazu eine Schnitttabelle mit In/Out und erstem/letztem Wort. Sound- und FX-Momente kommen aus `asset-index.md`.
4. **Storyboard:** Claude öffnet eine lokale Seite mit einem Standbild pro Key Moment und 2 bis 3 Design-Varianten (Text, Motion Graphic, Platzierung, Animation), Font- und Farbvorschau und SFX-Ideen. Ich klicke "Nehmen", "Like" oder "Nein" und schreibe Kommentare. Erst wenn alles gewählt ist, geht es weiter.
5. **Edits-Projekt bauen:** Über den Edits-MCP legt Claude ein neues Projekt an: Rohschnitt mit Originalton (Talking voll, Atmo leiser, nie stumm), Wort-für-Wort-Captions, native Titel und Hooks, Grafiken aus HyperFrames oder /effects als Overlay, Sounds und Video-FX aus der Bibliothek.
6. **Prüfen:** Claude kontrolliert Hook, Titel und Grafiken mit Preview-Frames, speichert und schließt das Projekt.
7. **Feinschliff:** Ich öffne das Projekt in Edits und passe von Hand an. Bei Feedback baut Claude eine neue Version als eigenes Projekt und trägt meine Likes/Dislikes in den Master-Prompt ein. So lernt das Setup meinen Stil.
8. **Export:** Nur wenn ich es sage, nach `~/Movies/AI Editing/Exports/`. Trending Sounds füge ich direkt in Instagram/TikTok/Edits hinzu.

---

## 6. Bekannte Grenzen und Troubleshooting

| Problem | Lösung |
| --- | --- |
| MCP-Server fehlt in Claude Code | Claude Code neu starten (Server laden beim Sessionstart), `/mcp` prüfen, `claude update`. |
| `concat`: Connection closed | Concat installiert? Pfad im Adapter: `/Applications/Concat.app/Contents/MacOS/concat`. |
| Concat-Tool-Liste lädt nicht | Genau dafür ist `tools/concat-adapter` da (Concat 0.2.8 schickt `ttlMs`/`cacheScope` nicht). |
| Claude kann das offene Concat-Projekt nicht ändern | Settings → Automation → "Scripts and apps" an. Projekte mit `concat.lock` nie per API ändern, neue Version anlegen. |
| `metapilot-native`: ECONNREFUSED | Edits ist zu, oder die Bridge läuft nicht. App öffnen, Session neu starten. |
| Overlays haben andere Farben als iPhone-Material | iPhone ist HLG HDR. Vorher SDR-Proxies: `ffmpeg -i in.mov -vf "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" -c:v libx264 -crf 16 out.mp4` |
| /effects-Clips sind 30 fps | Erwartet, für Overlays okay. |
| Titel verschwinden bei animiertem Y (Concat) | Fade/Pop statt Y-Animation. |
| Speed-Ramps per MCP (Concat) | Clip splitten und Speed pro Stück setzen. |
| Overlay mit schwarzem Hintergrund | ProRes 4444 `.mov` oder VP9 `.webm` rendern. Video-FX aus `Assets/video effects` haben kein Alpha: eigene Spur, Blend "Screen". |
| Storyboard öffnet viele Tabs | `storyboard_show` nur einmal pro Version aufrufen. |

---

## 7. Skills und Credits

Dieses Setup steht auf der Arbeit anderer. Die Skills in [skills/](skills) sind unveränderte Kopien der Originale, jeweils mit ihrer Lizenz. Mediendateien (Beispiel-Sounds, Vorschaubilder) habe ich weggelassen, die kommen mit der offiziellen Installation.

| Skill / Tool | Von | Lizenz | Im Repo |
| --- | --- | --- | --- |
| [HyperFrames](https://github.com/heygen-com/hyperframes) und seine Skills (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `figma`, `remotion-to-hyperframes`, `reverse-any-video`, `slideshow`, `style-sampling`) | HeyGen | Apache 2.0 | `skills/hyperframes/` (+ `LICENSE`) |
| [claude-video-effects](https://github.com/Vibha-Ramprakash/claude-video-effects) (`/effects`, 51 Effekte) | Vibha Ramprakash ([@vibha.in.progress](https://instagram.com/vibha.in.progress)) | MIT, Fonts OFL, Modelle siehe `models/NOTICE.md` | `skills/effects/` |
| style-onboarding | dieses Repo | MIT + Commons Clause | `skills/style-onboarding/` |
| [Concat](https://github.com/jub0t/Concat) | jub0t | AGPL-3.0 | nur verlinkt |
| [mlx-whisper](https://github.com/ml-explore/mlx-examples) | Apple ML Explore | MIT | nur verlinkt |
| [whisper.cpp](https://github.com/ggerganov/whisper.cpp) | Georgi Gerganov | MIT | nur verlinkt |
| [Claude Code](https://claude.com/claude-code) | Anthropic | – | nur verlinkt |

Danke an alle! Wenn du die Skills nutzt, gib den Originalen einen Stern.

---

## Lizenz

**Frei nutzbar, aber nicht verkaufbar.** Du darfst das Setup nutzen, anpassen, weitergeben und damit auch Geld verdienen, z. B. mit Videos, die du damit schneidest, oder als Creator-Agentur für eigene Kunden. Was nicht erlaubt ist: das Setup selbst (oder einen nur leicht veränderten Ableger) als Produkt, Kurs, Template-Paket oder Bezahl-Download zu verkaufen.

Rechtlich: [MIT mit Commons Clause](LICENSE). Die Skills in `skills/hyperframes/` und `skills/effects/` behalten ihre eigenen Lizenzen (Apache 2.0 bzw. MIT).
