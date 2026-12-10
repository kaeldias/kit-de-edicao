"""Indice compacto de segmentos Whisper. Use --contexto ID para ler os vizinhos."""
import argparse
import hashlib
import json
import math
from pathlib import Path

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("transcricao", type=Path)
    p.add_argument("--contexto")
    args = p.parse_args()
    dados = args.transcricao.read_bytes()
    fonte = hashlib.sha256(dados).hexdigest()[:12]
    linhas = []
    for i, s in enumerate(json.loads(dados.decode("utf-8-sig")), 1):
        a, b = float(s["start"]), float(s["end"])
        if not (math.isfinite(a) and math.isfinite(b) and 0 <= a <= b):
            p.error(f"Intervalo inválido no segmento {i}")
        linhas.append((f"{fonte}-{i:04d}", a, b, s["text"].strip()))
    if args.contexto:
        ids = [r[0] for r in linhas]
        if args.contexto not in ids:
            p.error("ID ausente nesta versão da transcrição")
        i = ids.index(args.contexto)
        linhas = linhas[max(i-1, 0):i+2]
    for identificador, a, b, texto in linhas:
        print(f"{identificador}\t{a:.2f}\t{b:.2f}\t{texto}")

if __name__ == "__main__":
    main()
