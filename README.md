# Local Video Editing Kit

[Download ZIP](https://github.com/kaeldias/kit-de-edicao/archive/refs/heads/main.zip) · [Installation checks](https://github.com/kaeldias/kit-de-edicao/actions/workflows/install.yml) · [AI handoff](AGENTS.md)

First time here? Extract the ZIP, open a terminal in the extracted folder, and run the installer below for your operating system.

Prepare short videos with Python, FFmpeg, and optional AI-assisted workflows. This toolkit provides media preparation, audio loudness normalization, subtitle validation, reference analysis, and contact sheets. The core tools run on Windows, macOS and Linux with Python 3.10+ and FFmpeg/FFprobe. A CPU and an FFmpeg build with libx264 are sufficient for H.264 export.

[Português brasileiro](README.pt-BR.md) · [Step-by-step tutorial](docs/tutorial.en.md) · [AI and skills](docs/skills.en.md) · [Review checklist](docs/review.en.md)

## Install on your computer

Clone the repository, open PowerShell in its folder, and run:

    powershell -ExecutionPolicy Bypass -File ./instalar.ps1 -Teste

The installer creates a local Python environment, installs Python dependencies, and checks FFmpeg. If FFmpeg is missing, it uses Windows Package Manager (winget). It runs the bundled skills installer and creates a four-second synthetic test clip under saidas. Downloading packages needs internet access. Existing test outputs are preserved.

It also creates projeto-inicial with folders for original media, edits and exports, plus a continuity note for AI handoffs. Re-running the installer preserves the note and existing work. This starter project is ignored by Git.

On macOS or Linux, run the equivalent command:

    bash instalar.sh --test

The installers try to install missing Python 3.10+, venv support and FFmpeg with winget, Homebrew, apt or dnf. Follow their prompts and system instructions. Other systems need these dependencies installed separately. If Intel Quick Sync is unavailable, video preparation falls back to CPU encoding. See the installation checks linked above for the latest run on all three platforms.

Use .venv/Scripts/python.exe on Windows or .venv/bin/python on macOS and Linux. To export entirely on the CPU, run the environment’s Python with `ferramentas/preparar_midia.py input.mp4 output.mp4 --cpu`. Script names, options and messages are in Portuguese. See the [tutorial](docs/tutorial.en.md) for cutting and exporting a sample video. The [Portuguese guide](README.pt-BR.md) includes additional commands.

## What is included

- Media preparation with Intel Quick Sync Video when available, otherwise libx264.
- Two-pass loudness normalization, synthetic sound effects, contact sheets and SRT structural validation.
- Reference-video sampling and a structured fictional cinema prompt.
- Bundled brag-slim and kit-editing-coach skills, registered in this workspace for compatible agents, plus a continuity handoff pattern.

These tools help with editing and review. The SRT checker does not verify speech timing. Audio normalization does not remove noise. The tools do not create captions or animate still images automatically. NPU acceleration is not automatic. The optional [local AI guide](docs/local-ai.en.md) describes model and hardware limitations.

## License

Author-owned code uses MIT. Author-owned documentation and templates use CC BY 4.0. Third-party materials keep their own terms. See [LICENSE.md](LICENSE.md). The companion [writing kit](https://github.com/kaeldias/kit-de-escrita) provides briefs and scripts.

## Learn with an assistant

Open this repository folder in Codex, Claude Code or Antigravity after setup. Try this first message:

> Use kit-editing-coach. Walk me through the first example one step at a time. Explain what each step changes and let me inspect the result. Save our progress in my project’s CONTINUAR.md so I can continue with another assistant.
