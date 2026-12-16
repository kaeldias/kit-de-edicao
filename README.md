# Local Video Editing Kit

[![Installation checks](https://github.com/kaeldias/kit-de-edicao/actions/workflows/install.yml/badge.svg)](https://github.com/kaeldias/kit-de-edicao/actions/workflows/install.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB)](https://www.python.org/downloads/)
[![Platforms](https://img.shields.io/badge/platforms-Windows%20%7C%20macOS%20%7C%20Linux-555)](#installation)
[![Code: MIT](https://img.shields.io/badge/code-MIT-green)](LICENSES/MIT.txt)
[![Texts: CC BY 4.0](https://img.shields.io/badge/texts-CC%20BY%204.0-lightgrey)](LICENSES/CC-BY-4.0.txt)

Prepare short videos with Python, FFmpeg, and optional AI-assisted workflows. This toolkit provides media preparation, audio loudness normalization, silence cutting, subtitle drafting and validation, reference analysis, and contact sheets. Commands run locally; personal files do not need to be sent to outside services.

[Português brasileiro](README.pt-BR.md) · [Download ZIP](https://github.com/kaeldias/kit-de-edicao/archive/refs/heads/main.zip) · [Step-by-step tutorial](docs/tutorial.en.md) · [All documentation](docs/README.md) · [AI handoff](AGENTS.md) · [Changelog](CHANGELOG.md)

## Contents

- [Get started in three steps](#get-started-in-three-steps)
- [Example: O Soldado Desarmado](#example-o-soldado-desarmado)
- [Use with your AI assistant](#use-with-your-ai-assistant)
- [What is included](#what-is-included)
- [Installation](#installation)
- [Try without personal files](#try-without-personal-files)
- [Editing workflow](#editing-workflow)
- [Additional tools](#additional-tools)
- [Test a scene without personal media](#test-a-scene-without-personal-media)
- [Research and media search](#research-and-media-search)
- [Documentation](#documentation)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [Use, publishing and license](#use-publishing-and-license)

## Get started in three steps

1. [Download the ZIP](https://github.com/kaeldias/kit-de-edicao/archive/refs/heads/main.zip) and extract it.
2. Open a terminal in the extracted folder and run the installer for your system:

   ```powershell
   # Windows
   powershell -ExecutionPolicy Bypass -File ./instalar.ps1 -Teste
   ```

   ```bash
   # macOS or Linux
   bash instalar.sh --test
   ```

3. Open the entire folder in your assistant and ask: “I have an idea for a Reel and have never written a script. Walk me through my first cut.”

**Prefer to install from chat?** Extract the ZIP, open the entire folder in your assistant and paste: “Read this folder’s README.md, run the installer for my operating system, then guide me through my first exercise.” If the app asks for terminal access, review the command it displays.

## Example: O Soldado Desarmado

From scene to cut.

![Animated opening showing Desmond in the barracks and a close-up of his reaction](exemplos/soldado-desarmado/abertura.gif)

“See that guy about to get a boot in the face? Yeah, that’s me.” In Sael Dias’s opening, we see Desmond from the outside before we learn he is telling the story. Watch the cut to his face and how his expression changes while the question is still on screen. Silent excerpt from Part 1 with the original Portuguese captions. The script for this opening is discussed in the [writing kit](https://github.com/kaeldias/kit-de-escrita).

## Use with your AI assistant

[Instruções em português brasileiro](README.pt-BR.md#use-com-sua-ia)

After running the installer, open the **entire extracted folder** in your app. Skills are registered inside this workspace.

| App | Where to start |
|---|---|
| Codex | Open the folder as a project and start a chat. Codex discovers skills in `.agents/skills`. |
| Claude Code | Open a terminal in the folder and run `claude`. Skills are registered in `.claude/skills`. |
| VS Code with GitHub Copilot | Use **File → Open Folder**, then open Copilot Chat in agent mode. The kit registers skills in `.github/skills`. |
| Google Antigravity | Open the folder as a workspace and start an agent chat. Skills are registered in `.agents/skills`. |

Try **“I have an idea for a Reel and have never written a script. Walk me through my first cut.”** If you already have footage, try **“I recorded two takes. Help me pick an opening.”** The assistant works with the material you have, explains one decision at a time and records where you stopped. If the skill isn't visible, start a fresh chat in the folder and ask it to read `AGENTS.md` and `skills/kit-editing-coach/SKILL.md`. Use the account or extension for your chosen assistant.

To learn step by step, this first message works in any of these apps:

> Use kit-editing-coach. Walk me through the first example one step at a time. Explain what each step changes and let me inspect the result. Save our progress in my project’s CONTINUAR.md so I can continue with another assistant.

| Skill | What it does |
|---|---|
| [kit-editing-coach](skills/kit-editing-coach/SKILL.md) | Guides beginners from an idea or raw footage to an export and records the handoff in `CONTINUAR.md`. |
| [brag-slim](skills/brag-slim/SKILL.md) | Plans a short demo video for a website or app. Third-party skill under the [MIT license](skills/brag-slim/LICENSE). |

## What is included

| Task | Tool | Needs |
|---|---|---|
| Inventory recordings | `ferramentas/inventariar_midia.py` | FFprobe |
| Prepare edit copies on GPU or CPU | `ferramentas/preparar_midia.py` | FFmpeg |
| Cut silences | `ferramentas/cortar_silencios.py` | FFmpeg |
| Two-pass loudness normalization | `ferramentas/normalizar_audio_2passos.py` | FFmpeg |
| Transcribe speech | `ferramentas/transcrever.py`, `ferramentas/transcrever_openvino.py` | Optional: faster-whisper or OpenVINO |
| Find spoken notes in a recording | `ferramentas/notas_gravacao.py` | A JSON transcript |
| Draft and check SRT subtitles | `ferramentas/gerar_srt.py`, `ferramentas/validar_srt.py` | Included |
| Synthesize sound effects | `ferramentas/gerar_sfx.py` | Included |
| Review an edit as frames | `ferramentas/folha_revisao.py`, `ferramentas/juntar_quadros.py` | FFmpeg and Pillow |
| Check an export for Reels, TikTok, Shorts or YouTube | `ferramentas/verificar_entrega.py` | FFmpeg |
| Analyze a reference video | `ferramentas/analisar_referencia.py` | FFmpeg |
| Plan scenes for AI generation | `ferramentas/prompt_cinema_json.py`, `ferramentas/curvas_movimento.py` | Included |
| Measure pitch, detect beats, separate vocals | `ferramentas/medir_tom.py`, `ferramentas/batidas.py`, `ferramentas/separar_audio.py` | Optional: librosa or Demucs |
| Save a project style profile | `ferramentas/configurar_perfil.py` | Included |
| Check the encoder, NPU and helper apps | `ferramentas/hardware.py`, `tools/npu.py`, `tools/add_tool.py` | Included |

The [task catalog](docs/tools.en.md) gives the full command for each row and what to check in the result. Script names, options and messages are in Portuguese.

These tools help with editing and review. The SRT checker does not verify speech timing. Audio normalization does not remove noise. The optional [local AI guide](docs/local-ai.en.md) describes model and hardware limitations.

## Installation

The core tools run on Windows, macOS and Linux with Python 3.10+ and FFmpeg/FFprobe. A CPU and an FFmpeg build with libx264 are sufficient for H.264 export.

### Windows

Open PowerShell in the repository folder and run:

    powershell -ExecutionPolicy Bypass -File ./instalar.ps1 -Teste

### macOS and Linux

Open a terminal in the repository folder and run:

    bash instalar.sh --test

### Installer options

| Windows | macOS and Linux | What it does |
|---|---|---|
| `-Teste` | `--test` | Creates a four-second synthetic clip under `saidas` and checks media preparation. |
| `-Drivers` | `--drivers` | Opens the system's driver updates. See [hardware](docs/hardware.en.md). |
| `-PularSkills` | `--skip-skills` | Installs without registering skills in the assistants' folders. |

The installer also answers to `install.ps1` and `install.sh`, the names used by the writing kit, with the same options. On Windows, `-Test` and `-SkipSkills` work as `-Teste` and `-PularSkills`.

### What the installer does

The installer creates a local Python environment, installs Python dependencies, and checks FFmpeg. It tries to install missing Python 3.10+, venv support and FFmpeg with winget, Homebrew, apt or dnf. Follow their prompts and system instructions. Other systems need these dependencies installed separately. It runs the bundled skills installer and creates a four-second synthetic test clip under saidas. Downloading packages needs internet access. Existing test outputs are preserved. See the [installation checks](https://github.com/kaeldias/kit-de-edicao/actions/workflows/install.yml) for the latest run on all three platforms.

It also creates projeto-inicial with folders for original media, edits and exports, plus a continuity note for AI handoffs. Re-running the installer preserves the note and existing work. This starter project is ignored by Git.

Use .venv/Scripts/python.exe on Windows or .venv/bin/python on macOS and Linux. To export entirely on the CPU, run the environment’s Python with `ferramentas/preparar_midia.py input.mp4 output.mp4 --cpu`. Video preparation tests hardware encoding and can fall back to CPU encoding.

### Requirements

- Python 3.10 or newer and FFmpeg/FFprobe available on PATH. For HDR, FFmpeg needs the `zscale` and `tonemap` filters.
- Install dependencies in the project folder: `python -m pip install -r requirements.txt`. Installation downloads packages from the internet; it does not include AI models.
- Preparation tests the available encoders and falls back to the CPU when needed. The installer also checks for an NPU.

## Try without personal files

In a terminal, in the kit folder, create a synthetic video and run:

```powershell
mkdir saidas
ffmpeg -f lavfi -i testsrc2=size=360x640:rate=24:duration=4 -f lavfi -i sine=frequency=440:sample_rate=48000:duration=4 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest saidas/exemplo.mp4
python ferramentas/preparar_midia.py saidas/exemplo.mp4 saidas/preparado.mp4
python ferramentas/normalizar_audio_2passos.py saidas/preparado.mp4 saidas/normalizado.mp4
python ferramentas/folha_revisao.py saidas/normalizado.mp4 saidas/revisao --passo 1
python ferramentas/gerar_sfx.py saidas/efeitos
```

The tools require new destinations. The review sheet gathers frames with timestamps and creates a review form. Effects are synthesized locally. Normalization sets the volume but does not remove noise; listen and check the final audio, including after AAC compression. For other formats and targets: `python ferramentas/normalizar_audio_2passos.py --help`.

The [tutorial](docs/tutorial.en.md) continues from here: it cuts a section of the synthetic clip and exports a new MP4.

## Editing workflow

1. Keep originals in a separate folder. Prepare copies for editing; check any HDR to SDR conversion visually.
2. Assemble the video in your editor. Plan the opening, preserve the meaning of what was said, and use cuts and effects in service of the story.
3. Add reviewed subtitles that are legible and kept clear of the edges and platform controls. To draft them, transcribe the audio and turn the segments into SRT with the commands in the [task catalog](docs/tools.en.md).
4. Normalize if needed, generate the review sheet, then watch and listen to the whole video. Check sync, cuts, text, privacy and quality on a small screen. The sheet does not replace this review.
5. Export a copy suited to its destination and check the exported file with `python ferramentas/verificar_entrega.py video.mp4 --plataforma reels` (or `tiktok`, `shorts`, `youtube`). It flags size, aspect ratio, duration, phone rotation, color format, codec and loudness that miss the target, and says how to fix each one. See the [review checklist](docs/review.en.md).

## Additional tools

```powershell
# The input folder must contain MP4 files and no previous results
python ferramentas/analisar_referencia.py reference_folder --gerar-guia
python ferramentas/prompt_cinema_json.py --teste
python ferramentas/curvas_movimento.py
python ferramentas/validar_srt.py exemplos/legenda.srt
```

Reference analysis samples frames and estimates cuts, colors and visual variation; it does not transcribe or identify the real intention or camera movement. Measurements are approximations that need human review. The prompt example describes a fictional character and works as a starting point, without guaranteeing consistency. Bézier curves are functions for use in scripts; they do not create real motion in a static scene. The SRT validator checks structure, order and overlaps, but does not check the text, sync with speech or visual fit.

Read [local video and AI workflow](docs/local-ai.en.md) for optional tools and hardware limits. No model is included or downloaded automatically.

## Test a scene without personal media

Run `python tools/check_creative.py` to list locally available tools and styles. Once you trust your installed Lemo Opuscar library, use `python tools/check_creative.py --render` to generate and check a temporary clip. [Setup, checks and style selection](docs/extensoes.en.md#scene-test).

## Research and media search

Run from the kit root with Python 3.10+. [Search examples, licensing and offline use](docs/sources.md).

Try `python -X utf8 tools/kit_sources.py audio rain`. Run `python -X utf8 tools/retention.py` to compare two fictional openings. [How to measure retention](docs/retention.md).

## Documentation

| Guide | What for |
|---|---|
| [Tutorial: from recording to export](docs/tutorial.en.md) | A first edit with a synthetic clip. |
| [Tools by task](docs/tools.en.md) | The right command for each task. |
| [Production roles](docs/roles.en.md) | Working with an AI across production roles. |
| [Short video review](docs/review.en.md) | Checks before approving and publishing. |
| [Pitfalls](docs/pitfalls.md) | When something turns out differently than expected. |
| [Hardware, NPUs and drivers](docs/hardware.en.md) | Using a GPU or NPU. |
| [Analysis and audio tools](docs/extensoes.en.md) | Pitch, beats, frame grids and vocal separation. |
| [Local video and AI](docs/local-ai.en.md) | Generating images and video on your own computer. |
| [Skills and handoff](docs/skills.en.md) | Passing a project from one AI to another. |

The [documentation index](docs/README.md) lists every guide in English and Portuguese.

## Troubleshooting

Start with the readiness check. It changes nothing and tells you what is missing and how to fix it:

```bash
python tools/diagnostico.py
```

- Preparation is slow, audio drifts out of sync, or a tool refuses the output path: see [pitfalls](docs/pitfalls.md).
- The GPU or NPU was not used: see [hardware](docs/hardware.en.md) and run `ferramentas/hardware.py` with the kit's Python.
- The skill does not show up in your assistant: start a fresh chat in the folder and ask it to read `AGENTS.md` and `skills/kit-editing-coach/SKILL.md`.

If the problem persists, [open an issue](https://github.com/kaeldias/kit-de-edicao/issues/new/choose) with the command, the error message and the summary at the end of the readiness check.

## Contributing

Fixes, bug reports and ideas are welcome. See [how to contribute](CONTRIBUTING.md) to run the checks on your computer before sending a change. Changes in each version are listed in the [changelog](CHANGELOG.md). Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md).

## Use, publishing and license

`saidas/` and common media formats are ignored by Git, but review every file before publishing: ignore rules do not guarantee privacy, and files that are already tracked need extra attention. Author-owned code uses MIT. Author-owned documentation and templates use CC BY 4.0. Third-party materials keep their own terms. See [LICENSE.md](LICENSE.md).

The companion [writing kit](https://github.com/kaeldias/kit-de-escrita) provides briefs, scripts and handoff templates.
