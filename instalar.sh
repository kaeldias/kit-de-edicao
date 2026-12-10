#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
test_mode=0
skip_skills=0
for arg in "$@"; do
  case "$arg" in
    --test) test_mode=1 ;;
    --skip-skills) skip_skills=1 ;;
    *) printf 'Unknown option: %s\n' "$arg" >&2; exit 2 ;;
  esac
done

if ! command -v python3 >/dev/null 2>&1; then
  printf '%s\n' 'Python 3.10+ is required. Install it using your operating system package manager.' >&2
  exit 1
fi
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || { echo 'Python 3.10+ is required.' >&2; exit 1; }
if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
  if [ "$(uname -s)" = Darwin ] && command -v brew >/dev/null 2>&1; then
    brew install ffmpeg
  elif [ "$(uname -s)" = Linux ] && command -v apt-get >/dev/null 2>&1 && command -v sudo >/dev/null 2>&1; then
    sudo apt-get update
    sudo apt-get install -y ffmpeg
  else
    echo 'Install FFmpeg and FFprobe with your package manager, then retry.' >&2
    exit 1
  fi
fi
command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null || { echo 'FFmpeg and FFprobe are required in PATH.' >&2; exit 1; }
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv || { echo 'Could not create venv. On Debian/Ubuntu install python3-venv and retry.' >&2; exit 1; }
fi
.venv/bin/python -m pip install -r requirements.txt
if [ "$skip_skills" -eq 0 ]; then
  test -f tools/install_skills.py || { echo 'Missing tools/install_skills.py. Restore the complete repository.' >&2; exit 1; }
  .venv/bin/python tools/install_skills.py
fi
mkdir -p projeto-inicial/originais projeto-inicial/edicoes projeto-inicial/exportacoes
if [ ! -e projeto-inicial/CONTINUAR.md ]; then
  cat > projeto-inicial/CONTINUAR.md <<'EOF'
# Continuidade do projeto

- Objetivo:
- Versão aprovada e por quem:
- O que preservar:
- Próximo teste e resultado esperado:
- Arquivos necessários:
EOF
fi
echo 'Installed. Project folder: projeto-inicial'
echo 'Follow docs/tutorial.pt-BR.md or docs/tutorial.en.md. Use .venv/bin/python for the kit scripts.'
if [ "$test_mode" -eq 1 ]; then
  mkdir -p saidas
  sample=$(mktemp -d saidas/teste-XXXXXXXX)
  ffmpeg -loglevel error -f lavfi -i 'testsrc2=size=360x640:rate=24:duration=4' -f lavfi -i 'sine=frequency=440:sample_rate=48000:duration=4' -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest "$sample/exemplo.mp4"
  .venv/bin/python ferramentas/preparar_midia_galaxy.py "$sample/exemplo.mp4" "$sample/preparado.mp4"
  .venv/bin/python ferramentas/validar_srt.py exemplos/legenda.srt
  printf 'Synthetic test completed in %s\n' "$sample"
fi
