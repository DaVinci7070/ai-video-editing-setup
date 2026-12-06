# AI Video Editing Setup

🇩🇪 **Deutsche Version: [README.md](README.md)**

My setup for having Claude pre-edit short surf and travel videos (Reels, TikToks, Shorts): rough cut, captions, titles, sound design and motion graphics. The result is always a **real, editable project** in a video editor (Concat or Meta Edits). I do the final polish myself.

This repo contains the docs, my master prompt, the tools I built and scripts to rebuild the setup on a new Mac. **No videos, no licensed assets, no tokens.**

**Reference edit**, this is what a result from this setup looks like: [Instagram Reel](https://www.instagram.com/reel/DferjFygIH8/)

I mainly work in the **Claude Desktop app**: one project with my master prompt as its instructions, and every edit job runs there as its own chat. Under the hood, Claude Code runs the commands on the Mac (Whisper, HyperFrames, editor MCP). The terminal (`claude`) works just as well, but is more for developers.

> **Setup by agent:** [AGENTS.md](AGENTS.md) walks Claude through the setup step by step (the file is in German, Claude understands it either way). Download the repo, open it in Claude Desktop (Code tab, folder = repo) or in the terminal with `claude`, and say: *"Set up everything according to AGENTS.md."*

---

## Contents

1. [Architecture](#1-architecture)
2. [Repo structure](#2-repo-structure)
3. [Required software](#3-required-software)
4. [Setup](#4-setup)
5. [The edit workflow with Edits](#5-the-edit-workflow-with-edits)
6. [Known limits and troubleshooting](#6-known-limits-and-troubleshooting)
7. [Skills and credits](#7-skills-and-credits)
8. [License](#license)

---

## 1. Architecture

```
 Raw footage (/Volumes/SSD/<trip>/<spot>/, iPhone, DJI Action)
        │
        ▼
 Claude Desktop: project with master prompt, one chat per job
 (runs Claude Code on the Mac; alternatively the terminal. From your phone via the Claude app)
        │  reads ──► ~/Movies/AI Editing/CLAUDE.md      (rules, style, paths, likes/dislikes)
        │            ~/Movies/AI Editing/asset-index.md (SFX and FX library)
        │
        ├─ mlx-whisper / whisper.cpp ─► transcript with word timestamps (no word ever gets clipped)
        ├─ Storyboard MCP (local) ────► browser page: pick, like or reject variants per scene
        ├─ HyperFrames CLI + skills ──► transparent motion graphics (ProRes 4444 .mov / VP9 .webm)
        ├─ /effects skill ────────────► social effects (backdrop-word, lean-in, slow-push, the-bill …)
        └─ Editor MCP ────────────────► builds the REAL project: clips, captions, titles, SFX on separate tracks
              ├─ Option A: Concat (concat --mcp, stdio, via tools/concat-adapter)
              └─ Option B: Meta Edits (metapilot-native, HTTP on 127.0.0.1:19501, bearer token)
        │
        ▼
 I open the project in the editor, polish, export
```

The core ideas:

- **Never render a "finished" MP4 behind the project's back.** Claude builds a project in the editor, so everything stays editable.
- **One master prompt** (`CLAUDE.md` in the workspace) holds paths, format, style, rules and my likes/dislikes. Claude reads it before every job and updates the lists after every round of feedback.
- **Storyboard before cut.** Claude shows 2 to 3 design variants per key moment in the browser, I click, and only then does it cut.
- **Transcript-aligned cuts.** Every cut is checked against word timestamps.

| Component | Role | Where it lives |
| --- | --- | --- |
| Master prompt | Rules, style, workflow | `~/Movies/AI Editing/CLAUDE.md` (copy: [workspace/CLAUDE.md](workspace/CLAUDE.md)) |
| Asset index | List of all SFX/FX with duration | `~/Movies/AI Editing/asset-index.md` (copy: [workspace/asset-index.md](workspace/asset-index.md)) |
| Storyboard MCP | Review page + feedback as JSON | `~/Movies/AI Editing/_tools/storyboard/` (source: [tools/storyboard](tools/storyboard)) |
| Concat adapter | Adds missing cache fields to Concat's `tools/list` | `~/.claude/mcp-adapters/concat-adapter/adapter.py` (source: [tools/concat-adapter](tools/concat-adapter)) |
| Edits MCP | Bridge to the Meta Edits app | `http://127.0.0.1:19501/mcp`, only runs while the app is open |
| HyperFrames | Motion graphics in HTML/GSAP, transparent render | Global CLI (npm), Claude plugin `hyperframes@hyperframes` |
| /effects | 51 social video effects | `~/Documents/claude-skills/claude-video-effects`, symlink `~/.claude/skills/effects` |
| effects tweaks | Project-specific variants without changing the skill | [tools/effects-tweaks/fx_wrap.py](tools/effects-tweaks/fx_wrap.py) |

---

## 2. Repo structure

```
.
├── README.md                 ← German version
├── README.en.md              ← this file
├── AGENTS.md                 ← step-by-step guide for a setup agent (German)
├── CLAUDE.md                 ← points Claude Code to AGENTS.md
├── .env.example              ← placeholders for the Edits MCP URL and token (real values only in .env)
├── .gitignore                ← keeps media, assets, .env and caches out
├── workspace/
│   ├── CLAUDE.md             ← my own master prompt as an example (install-workspace.sh --example)
│   ├── CLAUDE.template.md    ← neutral template, the default for new users
│   └── asset-index.md        ← index of my SFX/FX (file names only, not the files)
├── tools/
│   ├── storyboard/           ← storyboard MCP server (Python stdlib) + HTML template
│   ├── concat-adapter/       ← stdio adapter for Concat
│   └── effects-tweaks/       ← fx_wrap.py (pastel-word without card, slow-push anchored lower)
├── skills/
│   ├── style-onboarding/     ← own skill: work out the user's style + intro storyboard
│   ├── effects/              ← claude-video-effects (MIT), commit 93140a9
│   └── hyperframes/          ← HyperFrames skills (Apache 2.0), version 0.9.19
└── scripts/
    ├── doctor.sh             ← checks what is installed and what is missing
    ├── install-workspace.sh  ← creates ~/Movies/AI Editing and copies tools/prompt into it
    └── register-mcp.sh       ← registers the MCP servers in Claude Code (reads .env)
```

The master prompts and script output are in German. Claude works fine with that, and you can ask it to translate your `CLAUDE.md`.

---

## 3. Required software

As of December 2026, checked on my Mac. Basics like Homebrew, Node.js, Python 3.11+ and Google Chrome are assumed.

| Software | My version | Used for | Install |
| --- | --- | --- | --- |
| Claude Desktop | latest | Project + chats (route A) | <https://claude.com/download> |
| Claude Code | keep it updated (`claude update`) | Agent, MCP client | `curl -fsSL https://claude.ai/install.sh \| bash` |
| ffmpeg | 8.0.1 | Probing, stills, HDR tone mapping | `brew install ffmpeg` |
| mlx-whisper | 0.4.3 | Transcripts with word timestamps (model `small`) | `uv tool install mlx-whisper` |
| whisper.cpp | 1.9.5 | Captions for HyperFrames | `brew install whisper-cpp` |
| HyperFrames CLI | 0.9.19 | Motion graphics, transparent render | `npm install -g hyperframes` |
| **Editor A: Meta Edits** | 454.0.0 | My current main editor | Mac App Store / Meta |
| Edits MCP bridge (`metapilot-native`) | – | ~270 tools for Edits | Unofficial bridge, URL + token from its companion app. No bridge: use Concat |
| **Editor B: Concat** | 0.2.8 tested | Desktop editor with a built-in MCP | <https://github.com/jub0t/Concat/releases> |

The skills (HyperFrames, /effects) are in this repo under [skills/](skills), see [section 7](#7-skills-and-credits).

---

## 4. Setup

There are two ways to use Claude. Installation (4.1 to 4.5) is the same for both. The difference is where you work afterwards:

| | **Route A: Claude Desktop (recommended for beginners)** | Route B: Terminal (Claude Code CLI) |
| --- | --- | --- |
| For whom | Anyone without terminal experience | Developers |
| Where the master prompt lives | As **project instructions** in a Claude project, plus `~/Movies/AI Editing/CLAUDE.md` | `~/Movies/AI Editing/CLAUDE.md`, loaded automatically when started in that folder |
| One edit job | New chat in the project | `cd ~/Movies/AI\ Editing && claude` |
| From your phone | Claude app, open the project (Mac must be on) | Remote Control |

The easiest way is to let Claude do the setup: download the repo, start a session with the repo folder in the **Code tab** of Claude Desktop (or run `claude` in the repo in a terminal) and say *"Set up everything according to AGENTS.md"*. By hand it works like this:

### 4.1 Get the repo and check your Mac

```bash
git clone https://github.com/DaVinci7070/ai-video-editing-setup.git ~/Documents/Projects/ai-video-editing-setup
cd ~/Documents/Projects/ai-video-editing-setup
./scripts/doctor.sh
```

`doctor.sh` lists what is there and what is missing. Install missing pieces with the commands from section 3.

### 4.2 Create the workspace

```bash
./scripts/install-workspace.sh
```

This creates `~/Movies/AI Editing/` with `Assets/`, `Projekte/`, `Exports/`, `_tests/`, `_tools/`, copies the storyboard server to `_tools/storyboard/`, the Concat adapter to `~/.claude/mcp-adapters/concat-adapter/` and the neutral master prompt template as `CLAUDE.md` into the workspace. With `./scripts/install-workspace.sh --example` you get my own master prompt with my surf/travel style as a starting point instead. **Existing files are never overwritten**; the script puts a `.new` file next to them.

After that, only your own effects library is missing (next step).

### 4.3 Add your own effects library (sounds and video FX)

My sound and video effects are bought or licensed packs, so they are **not in this repo**. You need your own collection. Everything works without it, you just lose sound design and the film look.

**How to set it up:**

```
~/Movies/AI Editing/Assets/
├── sound effects/
│   ├── Whooshs/            ← transitions, text pops
│   ├── Camera Sounds/      ← click on time pops, photos, freeze frames
│   ├── Ocean Sounds/       ← ambience under wave and beach scenes
│   ├── Impacts/ Drops/ Risers/ Keyboard Typing/ Mechanical/ …
└── video effects/
    ├── Film Burns/         ← transitions between scenes
    ├── Light Leaks/        ← warm look at sunrise, reveals
    ├── Super 8/ Dirty Film/ Scratch/   ← retro texture for throwbacks
```

Folder names are up to you; subfolders per category help Claude pick. Good free sources: Pixabay, Mixkit, freesound.org (check the license per file).

**How Claude uses the library:**

1. **Index:** Claude scans `Assets/` and writes `asset-index.md`: every file with its duration (`ffprobe`) and whether a video FX has an alpha channel. Claude reads the index before every edit instead of searching the folders each time. Prompt:

   ```text
   Scan ~/Movies/AI Editing/Assets and rewrite asset-index.md: one section per
   folder, every file with its duration (ffprobe), for video FX whether it has an
   alpha channel. Don't move or rename anything.
   ```

2. **Storyboard:** For each scene Claude suggests an SFX idea from the index (e.g. a whoosh on the hook text, a camera click on "05:30", ocean sounds under the waves). You confirm or drop it in the storyboard.
3. **Edit:** Sounds go on the `SFX` track, mixed quietly. Video FX usually have **no alpha** and go on their own overlay track: in Concat with blend mode **Screen**; in Edits (no Screen mode) as an overlay with reduced opacity, or blended onto the clip beforehand with ffmpeg (`blend=all_mode=screen`).
4. **Learning loop:** Which sounds you like or reject, Claude writes into the likes/dislikes in the master prompt (mine: only whoosh, camera click, ocean, no cinematic risers).

Copy your packs into `~/Movies/AI Editing/Assets/` and then let Claude write the index. `workspace/asset-index.md` in this repo shows what mine looks like.

### 4.4 HyperFrames and /effects

Both skills are in the repo (without media files). The official install is recommended because it brings updates and example sounds:

```bash
npm install -g hyperframes            # on esbuild errors: npm install -g --allow-scripts=esbuild hyperframes
claude plugin marketplace add heygen-com/hyperframes
claude plugin install hyperframes@hyperframes
hyperframes doctor

git clone https://github.com/Vibha-Ramprakash/claude-video-effects ~/Documents/claude-skills/claude-video-effects
ln -s ~/Documents/claude-skills/claude-video-effects ~/.claude/skills/effects
```

Offline, or pinned to exactly the tested version, you can install from the repo:

```bash
mkdir -p ~/.claude/skills
cp -R skills/effects ~/.claude/skills/effects
for s in skills/hyperframes/*/; do cp -R "$s" ~/.claude/skills/; done
```

For /effects, then install the Python dependencies as described in `skills/effects/README.md` (`scripts/setup.sh`, MediaPipe, OpenCV).

### 4.5 Register the MCP servers

```bash
cp .env.example .env      # then put EDITS_MCP_TOKEN into .env; .env is never committed
./scripts/register-mcp.sh
```

The script registers in Claude Code (user scope):

| Name | Type | Target |
| --- | --- | --- |
| `concat` | stdio | `python3 -I ~/.claude/mcp-adapters/concat-adapter/adapter.py` (starts `concat --mcp`) |
| `storyboard` | stdio | `python3 -I ~/Movies/AI Editing/_tools/storyboard/server.py` |
| `metapilot-native` | http | `$EDITS_MCP_URL` with `Authorization: Bearer $EDITS_MCP_TOKEN` |

Then restart Claude Code and check with `/mcp`. Concat must be open with **Settings → Automation → "Scripts and apps"** enabled, and Edits must be open, otherwise the servers are gone.

For Claude Desktop's Chat side, add the `storyboard` and `concat` entries the same way under `mcpServers` in `~/Library/Application Support/Claude/claude_desktop_config.json`.

### 4.6 Create a Claude Desktop project (route A)

1. Install **Claude Desktop** (<https://claude.com/download>) and sign in. The Code tab uses the same MCP servers as Claude Code, so step 4.5 is enough.
2. Create a new **project** in Claude, e.g. "Social Media Editing".
3. Paste the master prompt into the **project instructions**: the full content of `~/Movies/AI Editing/CLAUDE.md`. Or just a pointer, so you only maintain the file in one place:

   ```text
   Before every video editing job, first read ~/Movies/AI Editing/CLAUDE.md and
   follow its rules (assets: ~/Movies/AI Editing/Assets, storyboard before the cut,
   editable elements on their own tracks).
   ```

4. Give the project the folder `~/Movies/AI Editing` as its working folder, so Claude can read and write there.
5. Start every edit job as a new chat in the project, e.g. with the brief from section 5. The Mac apps (Edits or Concat) must be open.

Note: if you pasted the full prompt into the project instructions, Claude's updates to the likes/dislikes in `CLAUDE.md` won't show up there automatically. Paste it again now and then, or use the pointer instead.

### 4.7 Find your style (style onboarding)

Before your first edit, the [style-onboarding](skills/style-onboarding/SKILL.md) skill works out your look with you. Install:

```bash
cp -R skills/style-onboarding ~/.claude/skills/style-onboarding
```

Then say in the Claude project (or terminal): *"Let's work out my style"* or `/style-onboarding`. How it works:

1. **Short interview:** niche, platform, vibe in three words, creators you like, sound preferences.
2. **Optional reference reels:** put videos you like or dislike into `Assets/references/good` and `/bad`. Claude analyzes hook, captions, fonts, colors, pacing.
3. **Style storyboard:** Claude shows [an intro storyboard](skills/style-onboarding/style-intro.storyboard.json) in the storyboard tool with 7 fonts, 8 colors and 7 style questions (hook, captions, location, number pop, joke label, action, outro), 3 variants each, optionally on stills from your own footage. You click "Take", "Like" or "No".
4. **Result:** Claude writes your look and your likes/dislikes into `CLAUDE.md`. From then on that style applies to every edit and gets sharper with every round of feedback.

The skill and storyboard are in German; Claude adapts the texts to your language.

### 4.8 Smoke test

Start a new chat in the Claude project (or run `claude` in the workspace) and say:

```text
Read CLAUDE.md. Run a smoke test: transcribe a short test clip with mlx-whisper
small (word timestamps), show a mini storyboard with one scene using the
storyboard tool, and create a test project in Edits (or Concat) in _tests/
with a title "HELLO". Check it with preview_frame and close the project.
```

---

## 5. The edit workflow with Edits

Reference for the result: [this reel](https://www.instagram.com/reel/DferjFygIH8/). The full rules are in [workspace/CLAUDE.md](workspace/CLAUDE.md).

```mermaid
flowchart TD
    A["Raw footage<br/>SSD, iPhone, DJI"] --> B["1 Brief<br/>spot, story, length, hook, format"]
    B --> C["2 Review and transcribe<br/>ffprobe, mlx-whisper (word timestamps)"]
    C --> D["3 Cut plan<br/>chronological, cut table checked against transcript"]
    L[("Assets<br/>sounds and video FX<br/>asset-index.md")] -.-> D
    D --> E["4 Storyboard in the browser<br/>stills, 2-3 variants per scene, SFX ideas"]
    E -- "No / comments" --> D
    E -- "Variants picked" --> F["5 Build the Edits project<br/>via metapilot-native MCP"]
    F --> G["Rough cut + original audio<br/>word-by-word captions<br/>titles, hook, lower thirds"]
    G --> H["Graphics: HyperFrames, /effects<br/>sounds and FX from Assets"]
    H --> I["6 Check<br/>preview frames, save, close"]
    I --> J["7 Final polish in Edits<br/>by hand"]
    J -- "Feedback" --> K["New version as its own project<br/>likes/dislikes into CLAUDE.md"]
    K --> F
    J -- "Done" --> M["8 Export<br/>only when asked"]
```

**The steps in detail:**

1. **Brief:** I tell Claude the spot, story, length (max. 60 s), hook idea, collab and format (9:16 or 16:9, 60 fps). Claude asks about anything missing.
2. **Review and transcribe:** Claude checks every clip and transcribes everything with sound, with word timestamps (mlx-whisper or Edits' own transcription). That way no word ever gets clipped.
3. **Cut plan:** Segments in a logical order (morning, short drive, beach, boat, waves, wipeout, outro), plus a cut table with in/out points and first/last word. Sound and FX moments come from `asset-index.md`.
4. **Storyboard:** Claude opens a local page with one still per key moment and 2 to 3 design variants (text, motion graphic, placement, animation), a font and color preview and SFX ideas. I click "Take", "Like" or "No" and add comments. Nothing gets cut until everything is picked.
5. **Build the Edits project:** Through the Edits MCP, Claude creates a new project: rough cut with original audio (talking at full volume, ambience lower, never muted), word-by-word captions, native titles and hooks, graphics from HyperFrames or /effects as overlays, sounds and video FX from the library.
6. **Check:** Claude checks the hook, titles and graphics with preview frames, saves and closes the project.
7. **Final polish:** I open the project in Edits and adjust by hand. On feedback, Claude builds a new version as its own project and adds my likes/dislikes to the master prompt. That's how the setup learns my style.
8. **Export:** Only when I say so, into `~/Movies/AI Editing/Exports/`. I add trending sounds directly in Instagram/TikTok/Edits.

---

## 6. Known limits and troubleshooting

| Problem | Fix |
| --- | --- |
| MCP server missing in Claude Code | Restart Claude Code (servers load at session start), check `/mcp`, `claude update`. |
| `concat`: connection closed | Is Concat installed? Path in the adapter: `/Applications/Concat.app/Contents/MacOS/concat`. |
| Concat tool list doesn't load | That's what `tools/concat-adapter` is for (Concat 0.2.8 doesn't send `ttlMs`/`cacheScope`). |
| Claude can't change the project open in Concat | Turn on Settings → Automation → "Scripts and apps". Never change projects with a `concat.lock` via the API; create a new version. |
| `metapilot-native`: ECONNREFUSED | Edits is closed or the bridge isn't running. Open the app, start a new session. |
| Overlays look different in color than iPhone footage | iPhone footage is HLG HDR. Make SDR proxies first: `ffmpeg -i in.mov -vf "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" -c:v libx264 -crf 16 out.mp4` |
| /effects clips are 30 fps | Expected; fine for overlays. |
| Titles disappear when Y is animated (Concat) | Use fade/pop instead of animating Y. |
| Speed ramps via MCP (Concat) | Split the clip and set the speed per piece. |
| Overlay has a black background | Render ProRes 4444 `.mov` or VP9 `.webm`. Video FX from `Assets/video effects` have no alpha: own track, blend "Screen". |
| Storyboard opens many tabs | Call `storyboard_show` only once per version. |

---

## 7. Skills and credits

This setup is built on other people's work. The skills in [skills/](skills) are unmodified copies of the originals, each with its license. I left out media files (example sounds, preview images); they come with the official install.

| Skill / tool | By | License | In this repo |
| --- | --- | --- | --- |
| [HyperFrames](https://github.com/heygen-com/hyperframes) and its skills (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `figma`, `remotion-to-hyperframes`, `reverse-any-video`, `slideshow`, `style-sampling`) | HeyGen | Apache 2.0 | `skills/hyperframes/` (+ `LICENSE`) |
| [claude-video-effects](https://github.com/Vibha-Ramprakash/claude-video-effects) (`/effects`, 51 effects) | Vibha Ramprakash ([@vibha.in.progress](https://instagram.com/vibha.in.progress)) | MIT, fonts OFL, models see `models/NOTICE.md` | `skills/effects/` |
| style-onboarding | this repo | MIT + Commons Clause | `skills/style-onboarding/` |
| [Concat](https://github.com/jub0t/Concat) | jub0t | AGPL-3.0 | linked only |
| [mlx-whisper](https://github.com/ml-explore/mlx-examples) | Apple ML Explore | MIT | linked only |
| [whisper.cpp](https://github.com/ggerganov/whisper.cpp) | Georgi Gerganov | MIT | linked only |
| [Claude Code](https://claude.com/claude-code) | Anthropic | – | linked only |

Thanks to all of them! If you use the skills, give the originals a star.

---

## License

**Free to use, not for sale.** You may use, adapt and share this setup, and make money with it, e.g. with videos you edit using it, or as a creator agency for your own clients. What's not allowed: selling the setup itself (or a lightly modified copy) as a product, course, template pack or paid download.

Legally: [MIT with Commons Clause](LICENSE). The skills in `skills/hyperframes/` and `skills/effects/` keep their own licenses (Apache 2.0 and MIT).
