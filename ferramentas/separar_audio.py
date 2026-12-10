"""Separa voz e acompanhamento com Demucs na CPU, em uma nova pasta de saída."""
import argparse
import importlib.util
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("saida", type=Path, help="Pasta que ainda não exista")
    args = parser.parse_args()
    if not args.entrada.is_file():
        parser.error("arquivo de entrada não encontrado")
    if args.saida.exists():
        parser.error("escolha uma pasta de saída que ainda não exista")
    if importlib.util.find_spec("demucs") is None:
        parser.error("Falta instalar Demucs: python -m pip install demucs")
    with tempfile.TemporaryDirectory(prefix="kit-demucs-") as folder:
        temp = Path(folder)
        audio = temp / "entrada.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(args.entrada), "-vn", "-ac", "2",
                        "-ar", "44100", str(audio)], check=True)
        try:
            subprocess.run([sys.executable, "-m", "demucs", "--two-stems", "vocals", "-d", "cpu",
                            "-o", str(temp / "out"), str(audio)], check=True)
        except subprocess.CalledProcessError:
            parser.error("Demucs falhou; confira a instalação com python -m pip install demucs")
        stems = list((temp / "out").glob("*/entrada"))
        if len(stems) != 1:
            raise RuntimeError("Demucs não produziu as faixas esperadas")
        args.saida.mkdir(parents=True, exist_ok=False)
        shutil.copyfile(stems[0] / "vocals.wav", args.saida / "voz.wav")
        shutil.copyfile(stems[0] / "no_vocals.wav", args.saida / "fundo.wav")
    print(f"Faixas criadas em {args.saida}")


if __name__ == "__main__":
    main()
