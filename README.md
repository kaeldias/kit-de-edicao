# Local Video Editing Kit

[Download ZIP](https://github.com/kaeldias/kit-de-edicao/archive/refs/heads/main.zip) · [Installation checks](https://github.com/kaeldias/kit-de-edicao/actions/workflows/install.yml) · [AI handoff](AGENTS.md)

## O Soldado Desarmado · From scene to cut

![Animated opening showing Desmond in the barracks and a close-up of his reaction](exemplos/soldado-desarmado/abertura.gif)

“See that guy about to get a boot in the face? Yeah, that’s me.” In Sael Dias’s opening, we see Desmond from the outside before we learn he is telling the story. Watch the cut to his face and how his expression changes while the question is still on screen. Silent excerpt from Part 1 with the original Portuguese captions.

First time here? Extract the ZIP, open a terminal in the extracted folder, and run the installer below for your operating system.

**Prefer to install from chat?** Extract the ZIP, open the entire folder in your assistant and paste: “Read this folder’s README.md, run the installer for my operating system, then guide me through my first exercise.” If the app asks for terminal access, review the command it displays.

Prepare short videos with Python, FFmpeg, and optional AI-assisted workflows. This toolkit provides media preparation, audio loudness normalization, subtitle validation, reference analysis, and contact sheets. The core tools run on Windows, macOS and Linux with Python 3.10+ and FFmpeg/FFprobe. A CPU and an FFmpeg build with libx264 are sufficient for H.264 export.

[Português brasileiro](README.pt-BR.md) · [Step-by-step tutorial](docs/tutorial.en.md) · [AI and skills](docs/skills.en.md) · [Review checklist](docs/review.en.md)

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

[Tools by task](docs/tools.en.md) · [Hardware, NPUs and drivers](docs/hardware.en.md) · [Writing kit in English](https://github.com/kaeldias/kit-de-escrita)

## Install on your computer

Clone the repository, open PowerShell in its folder, and run:

    powershell -ExecutionPolicy Bypass -File ./instalar.ps1 -Teste

The installer creates a local Python environment, installs Python dependencies, and checks FFmpeg. If FFmpeg is missing, it uses Windows Package Manager (winget). It runs the bundled skills installer and creates a four-second synthetic test clip under saidas. Downloading packages needs internet access. Existing test outputs are preserved.

It also creates projeto-inicial with folders for original media, edits and exports, plus a continuity note for AI handoffs. Re-running the installer preserves the note and existing work. This starter project is ignored by Git.

On macOS or Linux, run the equivalent command:

    bash instalar.sh --test

The installers try to install missing Python 3.10+, venv support and FFmpeg with winget, Homebrew, apt or dnf. Follow their prompts and system instructions. Other systems need these dependencies installed separately. Video preparation tests hardware encoding and can fall back to CPU encoding. See the installation checks linked above for the latest run on all three platforms.

Use .venv/Scripts/python.exe on Windows or .venv/bin/python on macOS and Linux. To export entirely on the CPU, run the environment’s Python with `ferramentas/preparar_midia.py input.mp4 output.mp4 --cpu`. Script names, options and messages are in Portuguese. See the [tutorial](docs/tutorial.en.md) for cutting and exporting a sample video.

## Requirements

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

## Additional tools

```powershell
# The input folder must contain MP4 files and no previous results
python ferramentas/analisar_referencia.py reference_folder --gerar-guia
python ferramentas/prompt_cinema_json.py --teste
python ferramentas/curvas_movimento.py
python ferramentas/validar_srt.py exemplos/legenda.srt
```

Reference analysis samples frames and estimates cuts, colors and visual variation; it does not transcribe or identify the real intention or camera movement. Measurements are approximations that need human review. The prompt example describes a fictional character and works as a starting point, without guaranteeing consistency. Bézier curves are functions for use in scripts; they do not create real motion in a static scene. The SRT validator checks structure, order and overlaps, but does not check the text, sync with speech or visual fit.

Read [local video and AI workflow](docs/video-ia-local.md) for optional tools and hardware limits. No model is included or downloaded automatically.

## What is included

- Media preparation with a tested hardware encoder or CPU encoding with libx264.
- Two-pass loudness normalization, synthetic sound effects, contact sheets and SRT structural validation.
- Reference-video sampling and a structured fictional cinema prompt.
- Bundled brag-slim and kit-editing-coach skills, registered in this workspace for compatible agents, plus a continuity handoff pattern.

These tools help with editing and review. The SRT checker does not verify speech timing. Audio normalization does not remove noise. To draft captions, transcribe the audio and turn the segments into SRT with the commands in the [task catalog](docs/tools.en.md). The optional [local AI guide](docs/local-ai.en.md) describes model and hardware limitations.

## License

Author-owned code uses MIT. Author-owned documentation and templates use CC BY 4.0. Third-party materials keep their own terms. See [LICENSE.md](LICENSE.md). The companion [writing kit](https://github.com/kaeldias/kit-de-escrita) provides briefs and scripts.

## Learn with an assistant

Open this repository folder in Codex, Claude Code or Antigravity after setup. Try this first message:

> Use kit-editing-coach. Walk me through the first example one step at a time. Explain what each step changes and let me inspect the result. Save our progress in my project’s CONTINUAR.md so I can continue with another assistant.

## Test a scene without personal media

Run `python tools/check_creative.py` to list locally available tools and styles. Once you trust your installed Lemo Opuscar library, use `python tools/check_creative.py --render` to generate and check a temporary clip. [Setup, checks and style selection](docs/extensoes.en.md#scene-test).

## Research and media search

Run from the kit root with Python 3.10+. [Search examples, licensing and offline use](docs/sources.md).

Try `python -X utf8 tools/kit_sources.py audio rain`. Run `python -X utf8 tools/retention.py` to compare two fictional openings. [How to measure retention](docs/retention.md).

- [Local comparison and optional TokenEconomizer](docs/local-comparison.md)
- [Six editable Manim scenes](exemplos/manim/README.md)
