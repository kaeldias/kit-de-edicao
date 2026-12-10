"""Combina imagens numa grade. Uso: juntar_quadros.py saída.jpg foto1.jpg [foto2.jpg ...]."""
import argparse
from pathlib import Path

from PIL import Image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("saida", type=Path)
    parser.add_argument("fotos", nargs="+", type=Path)
    parser.add_argument("--colunas", type=int, default=6)
    parser.add_argument("--altura", type=int, default=640)
    args = parser.parse_args()
    if args.colunas <= 0 or args.altura <= 0:
        parser.error("colunas e altura devem ser positivas")
    if args.saida.exists():
        parser.error("escolha um arquivo de saída que ainda não exista")
    for path in args.fotos:
        if not path.is_file():
            parser.error(f"Imagem não encontrada: {path}")
    images = []
    for path in args.fotos:
        with Image.open(path) as image:
            image = image.convert("RGB")
            images.append(image.resize((max(1, round(image.width * args.altura / image.height)), args.altura)))
    width = max(image.width for image in images)
    rows = (len(images) + args.colunas - 1) // args.colunas
    sheet = Image.new("RGB", (width * min(args.colunas, len(images)), args.altura * rows))
    for index, image in enumerate(images):
        sheet.paste(image, ((index % args.colunas) * width, (index // args.colunas) * args.altura))
    with args.saida.open("xb") as output:
        sheet.save(output, format=Image.registered_extensions().get(args.saida.suffix.lower(), "JPEG"), quality=85)
    print(args.saida, sheet.size)


if __name__ == "__main__":
    main()
