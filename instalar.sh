#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
test_mode=0
skip_skills=0
drivers=0
for arg in "$@"; do
  case "$arg" in
    --test) test_mode=1 ;;
    --skip-skills) skip_skills=1 ;;
    --drivers) drivers=1 ;;
    *) printf 'Unknown option: %s\n' "$arg" >&2; exit 2 ;;
  esac
done

install_packages() {
  if [ "$(uname -s)" = Darwin ] && command -v brew >/dev/null 2>&1; then
    brew install "$@"
  elif [ "$(uname -s)" = Linux ] && command -v apt-get >/dev/null 2>&1; then
    if [ "$(id -u)" -eq 0 ]; then prefix=; elif command -v sudo >/dev/null 2>&1; then prefix=sudo; else echo 'Administrator access is needed to install packages.' >&2; return 1; fi
    $prefix apt-get update
    $prefix apt-get install -y "$@"
  elif [ "$(uname -s)" = Linux ] && command -v dnf >/dev/null 2>&1; then
    if [ "$(id -u)" -eq 0 ]; then prefix=; elif command -v sudo >/dev/null 2>&1; then prefix=sudo; else echo 'Administrator access is needed to install packages.' >&2; return 1; fi
    $prefix dnf install -y "$@"
  else
    echo 'Install Python 3.10+, venv and FFmpeg using your package manager, then retry.' >&2
    return 1
  fi
}
if ! command -v python3 >/dev/null 2>&1 || ! python3 -c 'import sys; assert sys.version_info >= (3, 10)' 2>/dev/null; then
  if [ "$(uname -s)" = Darwin ]; then install_packages python; else install_packages python3; fi
fi
python3 -c 'import sys; assert sys.version_info >= (3, 10)' || { echo 'Python 3.10+ is still unavailable; install a supported version and retry.' >&2; exit 1; }
if ! python3 -c 'import venv, ensurepip' 2>/dev/null; then
  if command -v apt-get >/dev/null 2>&1; then install_packages python3-venv
  elif command -v dnf >/dev/null 2>&1; then install_packages python3
  else echo 'Install Python with venv and pip support, then retry.' >&2; exit 1; fi
fi
if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
  install_packages ffmpeg || { echo 'Install FFmpeg and FFprobe with your package manager, then retry.' >&2; exit 1; }
fi
command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null || { echo 'FFmpeg and FFprobe are required in PATH.' >&2; exit 1; }
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv || { echo 'Could not create venv. On Debian/Ubuntu install python3-venv and retry.' >&2; exit 1; }
fi
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python tools/npu.py --setup || echo 'NPU setup failed; the kit can still run on CPU.' >&2
if [ "$drivers" -eq 1 ]; then
  .venv/bin/python ferramentas/hardware.py --drivers || echo 'Hardware check or driver settings could not be opened.' >&2
else
  .venv/bin/python ferramentas/hardware.py || echo 'Hardware check failed; the kit can still run on CPU.' >&2
fi
if [ "$skip_skills" -eq 0 ]; then
  test -f tools/install_skills.py || { echo 'Missing tools/install_skills.py. Restore the complete repository.' >&2; exit 1; }
  .venv/bin/python tools/install_skills.py
fi
mkdir -p projeto-inicial/originais projeto-inicial/edicoes projeto-inicial/exportacoes
if [ ! -e projeto-inicial/CONTINUAR.md ]; then
  (set -C; cat docs/handoff-template.md > projeto-inicial/CONTINUAR.md)
fi
echo 'Installed. Project folder: projeto-inicial'
echo 'Follow docs/tutorial.pt-BR.md or docs/tutorial.en.md. Use .venv/bin/python for the kit scripts.'
echo 'Open this folder in Codex, Claude Code, VS Code (Copilot) or Antigravity. Ask: Guide me through my first edit.'
echo 'Abra esta pasta na sua IA e diga: Me guie na primeira edição. Guias: README.md / README.pt-BR.md.'
if [ "$test_mode" -eq 1 ]; then
  mkdir -p saidas
  sample=$(mktemp -d saidas/teste-XXXXXXXX)
  ffmpeg -loglevel error -f lavfi -i 'testsrc2=size=360x640:rate=24:duration=4' -f lavfi -i 'sine=frequency=440:sample_rate=48000:duration=4' -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest "$sample/exemplo.mp4"
  .venv/bin/python ferramentas/preparar_midia.py "$sample/exemplo.mp4" "$sample/preparado.mp4"
  .venv/bin/python ferramentas/validar_srt.py exemplos/legenda.srt
  printf 'Synthetic test completed in %s\n' "$sample"
fi
