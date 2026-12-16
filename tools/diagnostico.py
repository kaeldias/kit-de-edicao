"""Confere se o kit está pronto para uso e mostra o que falta.

Checks whether the kit is ready and shows what is missing. Rode a partir de
qualquer Python 3: python tools/diagnostico.py. Cole o resumo final ao abrir
uma issue. Não altera nenhum arquivo.
"""
import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
VENV = RAIZ / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
INSTALADOR = "instalar.ps1" if os.name == "nt" else "instalar.sh"


def primeira_linha(comando):
    try:
        saida = subprocess.run(comando, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if saida.returncode != 0:
        return None
    texto = (saida.stdout or saida.stderr or "").strip()
    return texto.splitlines()[0].split(" Copyright")[0].strip() if texto else ""


def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    itens = []

    def conferir(nome, ok, detalhe, conserto):
        itens.append((nome, ok, detalhe, conserto))

    versao = sys.version.split()[0]
    conferir("Python 3.10+", sys.version_info >= (3, 10), versao,
             "Instale o Python 3.10 ou mais novo e rode o instalador de novo. / Install Python 3.10+ and rerun the installer.")
    for programa in ["ffmpeg", "ffprobe"]:
        caminho = shutil.which(programa)
        linha = primeira_linha([programa, "-version"]) if caminho else None
        conferir(programa, bool(linha), linha or "não encontrado / not found",
                 f"Rode {INSTALADOR} ou instale o FFmpeg e reabra o terminal. / Run {INSTALADOR} or install FFmpeg and reopen the terminal.")
    pacotes = None
    if VENV.is_file():
        pacotes = primeira_linha([str(VENV), "-c", "import PIL, numpy, scipy; print('Pillow', PIL.__version__, 'numpy', numpy.__version__, 'scipy', scipy.__version__)"])
    conferir("Ambiente do kit (.venv)", bool(pacotes), pacotes or "ausente ou incompleto / missing or incomplete",
             f"Rode {INSTALADOR} na pasta do kit. / Run {INSTALADOR} in the kit folder.")
    pastas = [".agents", ".claude", ".github"]
    faltando = [p for p in pastas if not (RAIZ / p / "skills" / "kit-editing-coach" / "SKILL.md").is_file()]
    conferir("Skills para assistentes", not faltando, "registradas / registered" if not faltando else "faltam em / missing in " + ", ".join(faltando),
             f"Rode {INSTALADOR} sem a opção de pular skills. / Run {INSTALADOR} without skipping skills.")
    projeto = RAIZ / "projeto-inicial"
    conferir("Projeto inicial", projeto.is_dir(), str(projeto.relative_to(RAIZ)) if projeto.is_dir() else "ausente / missing",
             f"Rode {INSTALADOR} para criar projeto-inicial. / Run {INSTALADOR} to create projeto-inicial.")

    for nome, ok, detalhe, conserto in itens:
        print(f"[{'ok' if ok else 'FALTA'}] {nome}: {detalhe}")
        if not ok:
            print(f"       {conserto}")
    pendentes = sum(1 for item in itens if not item[1])
    print()
    print("Tudo pronto. / Everything is ready." if not pendentes else f"{pendentes} item(ns) para resolver. / {pendentes} item(s) to fix.")
    print()
    print("Resumo para issues / Summary for issues:")
    print(f"  sistema / system: {platform.system()} {platform.release()} ({platform.machine()})")
    print(f"  python: {versao}")
    print(f"  ffmpeg: {itens[1][2]}")
    return 1 if pendentes else 0


if __name__ == "__main__":
    sys.exit(main())
