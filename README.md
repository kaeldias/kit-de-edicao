# Local Video Editing Kit

Prepare short videos with Python, FFmpeg, and optional AI-assisted workflows. This toolkit provides media preparation, audio loudness normalization, subtitle validation, reference analysis, and contact sheets. It was developed on Windows with Intel graphics and can fall back to CPU encoding.

[Português brasileiro](README.pt-BR.md) · [Step-by-step tutorial](docs/tutorial.en.md) · [AI and skills](docs/skills.en.md) · [Review checklist](docs/revisao.md)

## Start on Windows

Install Python 3.10 or later with Python available on PATH. Clone the repository, open PowerShell in its folder, and run:

    powershell -ExecutionPolicy Bypass -File ./instalar.ps1 -Teste

The installer creates a local Python environment, installs Python dependencies, and checks FFmpeg. If FFmpeg is missing, it uses Windows Package Manager (winget). It runs the bundled skills installer and creates a four-second synthetic test clip under saidas. Downloading packages needs internet access. Existing test outputs are preserved.

On macOS or Linux, run the equivalent command:

    bash instalar.sh --test

The shell installer uses Homebrew on macOS or apt with sudo on supported Linux systems to install FFmpeg if missing. Install Python 3.10+, its venv support and the appropriate package manager first. Other Linux distributions can install FFmpeg and FFprobe through their own package manager. If Intel Quick Sync is unavailable, video preparation falls back to CPU encoding. The installers have been tested on Windows; macOS and Linux execution needs verification.

Use .venv/Scripts/python.exe to run the scripts. Script names, options and messages are in Portuguese. See the [tutorial](docs/tutorial.en.md) for cutting and exporting a sample video. The [Portuguese guide](README.pt-BR.md) includes additional commands.

## What is included

- Media preparation with Intel Quick Sync Video when available, otherwise libx264.
- Two-pass loudness normalization, synthetic sound effects, contact sheets and SRT structural validation.
- Reference-video sampling and a structured fictional cinema prompt.
- Bundled brag-slim and kit-editing-coach skills, registered in this workspace for compatible agents, plus a continuity handoff pattern.

These tools help with editing and review. The SRT checker does not verify speech timing. Audio normalization does not remove noise. The tools do not create captions or animate still images automatically. NPU acceleration is not automatic. The optional [local AI guide](docs/local-ai.en.md) describes model and hardware limitations.

## License

Author-owned code uses MIT. Author-owned documentation and templates use CC BY 4.0. Third-party materials keep their own terms. See [LICENSE.md](LICENSE.md). The companion [writing kit](https://github.com/kaeldias/kit-de-escrita) provides briefs and scripts.
