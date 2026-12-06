# AGENTS.md: Setup einrichten, Schritt für Schritt

Diese Datei ist für einen Agent (Claude Code im Terminal oder im Code-Tab der Claude Desktop App), der das AI-Video-Editing-Setup auf einem Mac einrichtet. Architektur und Hintergrund stehen in [README.md](README.md).

## Grundregeln für den Agent

1. Arbeite die Schritte **der Reihe nach** ab. Nach jedem Schritt kurz berichten: was war schon da, was hast du installiert, was fehlt noch.
2. **Frag vor jeder Installation**, die nicht in dieser Datei steht. Was hier steht, darfst du nach einem einmaligen "Ja" des Nutzers für den ganzen Ablauf installieren.
3. **Nichts überschreiben.** Existiert eine Zieldatei schon (`CLAUDE.md`, `asset-index.md`, Server, Adapter), lass sie stehen und lege die neue Version als `<datei>.new` daneben. Unterschiede zeigen.
4. **Keine Secrets anfassen oder ausgeben.** Den Edits-MCP-Token gibt der Nutzer selbst in `.env` ein. Lies ihn nie laut vor, schreib ihn in keine Datei außer `.env`, und committe `.env` nie.
5. **Keine `sudo`-Befehle.** Wenn etwas Admin-Rechte braucht, gib dem Nutzer den Befehl.
6. Wenn ein Befehl fehlschlägt, die aktuelle Doku des jeweiligen Projekts prüfen (Versionen ändern sich schnell), nicht raten.
7. Nach dem Registrieren von MCP-Servern muss Claude Code **neu gestartet** werden. Sag das dem Nutzer und mach danach mit Schritt 8 weiter.

## Schritt 0: Bestandsaufnahme

```bash
./scripts/doctor.sh
```

Zeig dem Nutzer die Tabelle. Frag danach einmal: "Soll ich alles Fehlende aus AGENTS.md installieren?" und welchen Editor er nutzen will: **Meta Edits** (aktueller Standard), **Concat** oder beide.

## Schritt 1: Basis-Tools

Nur installieren, was `doctor.sh` als fehlend meldet:

```bash
# Homebrew fehlt? Dem Nutzer den Befehl von https://brew.sh geben, nicht selbst ausführen.
brew install node ffmpeg whisper-cpp uv
brew install python@3.13        # nur wenn kein Python >= 3.11 da ist
```

Google Chrome muss installiert sein (HyperFrames rendert damit). Wenn nicht: Nutzer bitten, es zu installieren.

Claude Code aktuell halten: `claude update`.

## Schritt 2: Transkription

```bash
uv tool install mlx-whisper
mlx_whisper --help | head -1
```

Das Modell `small` lädt beim ersten Lauf (einige hundert MB). Auf langsamer Leitung den Nutzer warnen.

## Schritt 3: Arbeitsordner

Frag vorher: neutrale Vorlage (Standard) oder der Beispiel-Master-Prompt mit Surf/Travel-Stil (`--example`)?

```bash
./scripts/install-workspace.sh            # oder: ./scripts/install-workspace.sh --example
```

Prüfe danach:

- `~/Movies/AI Editing/CLAUDE.md` existiert (oder `CLAUDE.md.new` liegt daneben).
- `~/Movies/AI Editing/_tools/storyboard/server.py` existiert.
- `~/.claude/mcp-adapters/concat-adapter/adapter.py` existiert.

### Schritt 3b: Effects-Bibliothek (Sounds und Video-FX)

Die Sound- und Video-Effekte sind lizenziert und nicht im Repo. Erklär dem Nutzer kurz, wofür sie da sind (Whoosh auf Übergängen und Text-Pops, Kamera-Klick auf Uhrzeit-Pops, Meeresrauschen als Atmo, Film Burns und Light Leaks als Overlay) und bitte ihn, seine eigenen Packs abzulegen:

- Sounds nach `~/Movies/AI Editing/Assets/sound effects/<Kategorie>/`
- Video-FX nach `~/Movies/AI Editing/Assets/video effects/<Kategorie>/`

Hat er noch keine, nenne kostenlose Quellen (Pixabay, Mixkit, freesound.org, Lizenz pro Datei prüfen). Der Schritt darf offen bleiben, das Setup funktioniert auch ohne.

Sobald Dateien da sind: `asset-index.md` neu schreiben. Pro Ordner ein Abschnitt, jede Datei mit Dauer (`ffprobe`), bei Video-FX ob ein Alpha-Kanal da ist (`ffprobe -show_entries stream=pix_fmt`, Alpha bei `yuva*`, `argb`, `rgba`, ProRes 4444). Dateien nicht verschieben oder umbenennen. `workspace/asset-index.md` dient als Formatbeispiel.

## Schritt 4: HyperFrames

```bash
npm install -g hyperframes
hyperframes --version
claude plugin marketplace add heygen-com/hyperframes
claude plugin install hyperframes@hyperframes
hyperframes doctor
```

Ohne Plugin-Installation gehen auch die Kopien im Repo: `for s in skills/hyperframes/*/; do cp -R "$s" ~/.claude/skills/; done` (ohne die Beispiel-Sounds von `media-use`). Bei esbuild-Fehler: `npm install -g --allow-scripts=esbuild hyperframes`. Optionale Extras aus `hyperframes doctor` (TTS, MusicGen, Docker) dürfen fehlen.

## Schritt 5: /effects-Skill

```bash
mkdir -p ~/Documents/claude-skills ~/.claude/skills
git clone https://github.com/Vibha-Ramprakash/claude-video-effects ~/Documents/claude-skills/claude-video-effects
ln -sfn ~/Documents/claude-skills/claude-video-effects ~/.claude/skills/effects
```

Ohne Internet oder für genau den getesteten Stand: `cp -R skills/effects ~/.claude/skills/effects` (Kopie im Repo, ohne Vorschaubild). Existiert der Ordner schon, nur `git -C ~/Documents/claude-skills/claude-video-effects pull` vorschlagen. Danach die Python-Abhängigkeiten nach dem `README.md` des Skills installieren (eigene venv, `requirements.txt`). Den Skill selbst nie verändern; projektspezifische Varianten laufen über [tools/effects-tweaks/fx_wrap.py](tools/effects-tweaks/fx_wrap.py), das in den jeweiligen Projektordner kopiert wird.

## Schritt 6: Editor

**Meta Edits:** muss installiert und beim Arbeiten offen sein. Die MCP-Bridge `metapilot-native` ist nicht offiziell. Frag den Nutzer nach URL und Token der Bridge (Standard-URL `http://127.0.0.1:19501/mcp`) und lass ihn beides selbst in `.env` eintragen:

```bash
cp -n .env.example .env
open -e .env
```

**Concat:** Nutzer bitten, die macOS-Version von <https://github.com/jub0t/Concat/releases> nach `/Applications` zu legen. Danach in Concat **Settings → Automation → "Scripts and apps"** einschalten lassen. Prüfen:

```bash
test -x /Applications/Concat.app/Contents/MacOS/concat && echo ok
```

## Schritt 7: MCP-Server registrieren

```bash
./scripts/register-mcp.sh            # alle drei, metapilot-native nur wenn .env einen Token hat
./scripts/register-mcp.sh --dry-run  # vorher anzeigen, ohne Token im Klartext
```

Das Skript entfernt vorhandene Einträge gleichen Namens nicht. Wenn ein Name schon existiert, meldet es das; frag den Nutzer, bevor du mit `claude mcp remove --scope user <name>` ersetzt.

Dann: "Bitte Claude Code neu starten und im Ordner `~/Movies/AI Editing` wieder öffnen."

## Schritt 8: Prüfen (nach dem Neustart)

1. `/mcp`: `storyboard` verbunden, je nach Editor `metapilot-native` und/oder `concat` verbunden.
2. Storyboard: `storyboard_show` mit einer Mini-Szene und `projectDir` = `~/Movies/AI Editing/_tests/setup-check`, dann `storyboard_wait_feedback` (max. 45 s, wiederholen).
3. Transkript: kurzen Testclip vom Nutzer erfragen, mit `mlx_whisper --model mlx-community/whisper-small-mlx --word-timestamps True` transkribieren, erste 10 Wörter mit Zeiten zeigen.
4. Editor: Testprojekt in `_tests/` anlegen, Titel "HELLO" 2 s, `preview_frame`, speichern, schließen.
5. HyperFrames: 3-s-Lower-Third "SETUP OK" als transparentes ProRes 4444 `.mov` nach `_tests/` rendern und auf eigener Spur ins Testprojekt legen. Mit `preview_frame` prüfen, dass der Hintergrund transparent bleibt.

## Schritt 8b: Claude-Desktop-Projekt (empfohlen für Einsteiger)

Frag den Nutzer, ob er mit der Claude Desktop App arbeiten will (empfohlen, wenn er kein Terminal nutzt). Wenn ja, führ ihn durch diese Schritte, die er selbst in der App macht:

1. Neues Projekt anlegen, z. B. "Social Media Editing".
2. In die Projekt-Anweisungen den Inhalt von `~/Movies/AI Editing/CLAUDE.md` einfügen, oder nur den Verweis "Vor jedem Videoschnitt- oder Editing-Job zuerst ~/Movies/AI Editing/CLAUDE.md lesen und deren Regeln befolgen." (empfohlen, dann gibt es nur eine Quelle). Gib ihm den Text zum Kopieren.
3. Den Ordner `~/Movies/AI Editing` als Arbeitsordner des Projekts freigeben.
4. Einen neuen Chat im Projekt starten und den Smoke-Test aus Schritt 8 dort wiederholen.

## Schritt 8c: Stil erarbeiten

```bash
mkdir -p ~/.claude/skills && cp -R skills/style-onboarding ~/.claude/skills/style-onboarding
```

Wenn `~/Movies/AI Editing/CLAUDE.md` noch die neutrale Vorlage mit Platzhaltern in spitzen Klammern ist: dem Nutzer anbieten, jetzt mit dem Skill `style-onboarding` seinen Stil zu erarbeiten (neue Session nötig, damit der Skill geladen ist). Erst danach das erste echte Video schneiden.

## Schritt 9: Abschluss

Kurze Tabelle an den Nutzer: Komponente, Status, Version. Offene Punkte (z. B. Effects-Bibliothek fehlt noch, Concat nicht installiert) klar nennen. Nichts exportieren, nichts committen.

## Wenn sich das Setup ändert

Neue Tools, Pfade oder Regeln in `README.md`, dieser Datei und `workspace/CLAUDE.md` nachziehen. Den aktuellen Master-Prompt aus `~/Movies/AI Editing/CLAUDE.md` nach `workspace/CLAUDE.md` kopieren, bevor committet wird. Vor jedem Commit `git status` prüfen: keine `.env`, keine Medien, keine Assets.
