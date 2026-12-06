# AI Video Editing Setup

Mein Setup, mit dem Claude Code kurze Surf- und Travel-Videos (Reels, TikToks, Shorts) vorschneidet: Rohschnitt, Captions, Titel, Sounddesign und Motion Graphics. Das Ergebnis ist immer ein **echtes, editierbares Projekt** in einem Editor (Concat oder Meta Edits), den Feinschliff mache ich selbst.

Dieses Repo enthält die Doku, meinen Master-Prompt, die selbstgebauten Tools und Skripte, um das Setup auf einem neuen Mac wieder aufzubauen. **Keine Videos, keine lizenzierten Assets, keine Tokens.**

> Agent-Einrichtung: Ein Agent (Claude Code o. ä.) richtet das Setup mit [AGENTS.md](AGENTS.md) Schritt für Schritt ein. Einfach im Repo-Ordner `claude` starten und sagen: *"Richte das Setup nach AGENTS.md ein."*

---

## Inhalt

1. [Architektur](#1-architektur)
2. [Repo-Struktur](#2-repo-struktur)
3. [Benötigte Software](#3-benötigte-software)
4. [Einrichtung](#4-einrichtung)
5. [Der Schnitt-Workflow](#5-der-schnitt-workflow)
6. [Bekannte Grenzen und Troubleshooting](#6-bekannte-grenzen-und-troubleshooting)
7. [Sicherheit](#7-sicherheit)
8. [Skills und Credits](#8-skills-und-credits)

---

## 1. Architektur

```
 Rohmaterial (/Volumes/SSD/<Reise>/<Spot>/, iPhone, DJI Action)
        │
        ▼
 Claude Code (Mac, optional per Remote Control vom Handy)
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
├── README.md                 ← diese Datei
├── AGENTS.md                 ← Schritt-für-Schritt-Anleitung für einen Einrichtungs-Agent
├── CLAUDE.md                 ← verweist Claude Code auf AGENTS.md
├── .env.example              ← Platzhalter für Edits-MCP-URL und Token (echte Werte nur in .env)
├── .gitignore                ← Medien, Assets, .env, Caches bleiben draußen
├── workspace/
│   ├── CLAUDE.md             ← mein aktueller Master-Prompt (Stand siehe Changelog darin)
│   ├── CLAUDE.template.md    ← neutrale Vorlage für einen frischen Start
│   └── asset-index.md        ← Index meiner SFX/FX (nur Dateinamen, die Dateien selbst nicht)
├── tools/
│   ├── storyboard/           ← Storyboard-MCP-Server (Python stdlib) + HTML-Vorlage
│   ├── concat-adapter/       ← stdio-Adapter für Concat
│   └── effects-tweaks/       ← fx_wrap.py (pastel-word ohne Karte, slow-push tiefer)
├── skills/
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
| Edits-MCP-Bridge (`metapilot-native`) | – | ~270 Tools für Edits | inoffizielle Bridge, URL + Token aus ihrer Companion-App |
| **Editor B: Concat** | 0.2.8 getestet | Desktop-Editor mit eingebautem MCP | <https://github.com/jub0t/Concat/releases> |

Die Skills (HyperFrames, /effects) liegen im Repo unter [skills/](skills), siehe [Abschnitt 8](#8-skills-und-credits).

## 4. Einrichtung

Der schnellste Weg ist ein Agent: im Repo `claude` starten und *"Richte das Setup nach AGENTS.md ein"* sagen. Von Hand geht es so:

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

Das legt `~/Movies/AI Editing/` mit `Assets/`, `Projekte/`, `Exports/`, `_tests/`, `_tools/` an, kopiert den Storyboard-Server nach `_tools/storyboard/`, den Concat-Adapter nach `~/.claude/mcp-adapters/concat-adapter/` und `workspace/CLAUDE.md` + `asset-index.md` in den Arbeitsordner. **Bestehende Dateien werden nie überschrieben**, das Skript legt dann eine `.new`-Datei daneben.

Die Asset-Packs (SFX, Film Burns, Light Leaks …) sind lizenziert und nicht im Repo. Sie kommen von Hand nach `~/Movies/AI Editing/Assets/sound effects/` und `.../video effects/`. Danach Claude den `asset-index.md` neu schreiben lassen.

### 4.3 HyperFrames und /effects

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

### 4.4 MCP-Server registrieren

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

### 4.5 Smoke-Test

Im Arbeitsordner `claude` starten und:

```text
Lies CLAUDE.md. Mach einen Smoke-Test: Transkribiere einen kurzen Testclip mit
mlx-whisper small (Wort-Zeitstempel), zeig ein Mini-Storyboard mit einer Szene
über das Storyboard-Tool und leg in Edits (oder Concat) ein Testprojekt in
_tests/ mit einem Titel "HELLO" an. Prüf mit preview_frame und schließ das Projekt.
```

---

## 5. Der Schnitt-Workflow

Kurzfassung, die vollständigen Regeln stehen in [workspace/CLAUDE.md](workspace/CLAUDE.md):

1. **Brief:** Spot, Story, Länge (max. 60 s), Hook, Collab, Format (9:16 oder 16:9, 60 fps).
2. **Sichten und transkribieren:** `media_probe`, mlx-whisper small mit Wort-Zeitstempeln.
3. **Schnittplan:** chronologisch (Morgen, Anfahrt kurz, Strand, Boot, Wellen, Wipeout, Outro), Schnitttabelle gegen das Transkript.
4. **Storyboard** mit `storyboard_show`, Feedback mit `storyboard_wait_feedback` (max. 45 s pro Aufruf, wiederholen).
5. **Projekt bauen:** jedes Element auf eigener benannter Spur, Captions editierbar, Titel nativ, komplexe Grafiken als transparente HyperFrames- oder /effects-Clips.
6. **Prüfen** mit `preview_frame`, speichern, schließen, übergeben.
7. **Export nur auf Zuruf** nach `~/Movies/AI Editing/Exports/`.
8. **Lernschleife:** Likes/Dislikes aus dem Feedback in `CLAUDE.md` nachtragen.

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

## 7. Sicherheit

- **Tokens nie committen.** Der Edits-Token gehört nur in `.env` (gitignored) bzw. in die Claude-Code-Config. Wenn er irgendwo gelandet ist: in der Bridge neu erzeugen und `register-mcp.sh` erneut laufen lassen.
- Alle lokalen MCP-Server lauschen nur auf `127.0.0.1`.
- Community-Skills führen Code aus. `SKILL.md` und Skripte vorher lesen.
- Lizenzierte Musik und SFX gehören nicht ins Repo. Trending Sounds direkt in Instagram/TikTok/Edits hinzufügen.

---

## 8. Skills und Credits

Dieses Setup steht auf der Arbeit anderer. Die Skills in [skills/](skills) sind unveränderte Kopien der Originale, jeweils mit ihrer Lizenz. Mediendateien (Beispiel-Sounds, Vorschaubilder) habe ich weggelassen, die kommen mit der offiziellen Installation.

| Skill / Tool | Von | Lizenz | Im Repo |
| --- | --- | --- | --- |
| [HyperFrames](https://github.com/heygen-com/hyperframes) und seine Skills (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `figma`, `remotion-to-hyperframes`, `reverse-any-video`, `slideshow`, `style-sampling`) | HeyGen | Apache 2.0 | `skills/hyperframes/` (+ `LICENSE`) |
| [claude-video-effects](https://github.com/Vibha-Ramprakash/claude-video-effects) (`/effects`, 51 Effekte) | Vibha Ramprakash ([@vibha.in.progress](https://instagram.com/vibha.in.progress)) | MIT, Fonts OFL, Modelle siehe `models/NOTICE.md` | `skills/effects/` |
| [Concat](https://github.com/jub0t/Concat) | jub0t | AGPL-3.0 | nur verlinkt |
| [mlx-whisper](https://github.com/ml-explore/mlx-examples) | Apple ML Explore | MIT | nur verlinkt |
| [whisper.cpp](https://github.com/ggerganov/whisper.cpp) | Georgi Gerganov | MIT | nur verlinkt |
| [Claude Code](https://claude.com/claude-code) | Anthropic | – | nur verlinkt |

Danke an alle! Wenn du die Skills nutzt, gib den Originalen einen Stern.
