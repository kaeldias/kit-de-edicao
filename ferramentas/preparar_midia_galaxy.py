"""Prepara mídia de celular para edição local, preservando o original."""

import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import codificador


def preparar(entrada: Path, saida: Path) -> None:
    if saida.suffix.lower() != ".mp4":
        raise ValueError("A saída deve ter extensão .mp4.")
    if saida.exists() or entrada.resolve() == saida.resolve():
        raise FileExistsError(f"Escolha uma saída nova: {saida}")
    probe = subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=color_transfer", "-of", "json", str(entrada)],
        encoding="utf-8",
    )
    streams = json.loads(probe)["streams"]
    if not streams:
        raise ValueError(f"O arquivo não contém vídeo: {entrada}")

    transfer = streams[0].get("color_transfer")
    filters = ["scale=trunc(iw/2)*2:trunc(ih/2)*2", "setsar=1"]
    color = []
    if transfer in {"arib-std-b67", "smpte2084"}:
        npl = 155 if transfer == "arib-std-b67" else 100
        filters[:0] = [
            f"zscale=t=linear:npl={npl}", "format=gbrpf32le", "zscale=p=bt709",
            "tonemap=hable:desat=2", "zscale=t=bt709:m=bt709:r=tv", "format=yuv420p",
        ]
        color = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]

    saida.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=saida.parent, prefix=".preparo-") as folder:
        temporary = Path(folder) / "preparado.mp4"
        subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-i", str(entrada),
             "-map", "0:v:0", "-map", "0:a:0?", "-vf", ",".join(filters),
             *codificador.args(19), "-pix_fmt", "yuv420p", *color,
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(temporary)],
            check=True,
        )
        temporary.rename(saida)
    print(f"{saida} ({transfer or 'transferência não informada'})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("saida", type=Path)
    options = parser.parse_args()
    try:
        preparar(options.entrada, options.saida)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Falha ao preparar mídia: {error}\n")


if __name__ == "__main__":
    main()
