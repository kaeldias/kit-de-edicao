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
    try:
        brutos = args.transcricao.read_bytes()
    except OSError as e:
        p.error(f"Não foi possível ler a transcrição: {e}")
    try:
        dados = json.loads(brutos.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        p.error(f"Não foi possível ler a transcrição JSON: {e}")
    if not isinstance(dados, list):
        p.error("A transcrição precisa ser uma lista de segmentos.")
    fonte = hashlib.sha256(brutos).hexdigest()[:12]
    linhas = []
    for i, s in enumerate(dados, 1):
        if not isinstance(s, dict) or not all(k in s for k in ("start", "end", "text")):
            p.error(f"Segmento {i} precisa ter start, end e text.")
        try:
            a, b = float(s["start"]), float(s["end"])
        except (TypeError, ValueError):
            p.error(f"Intervalo inválido no segmento {i}")
        if not (math.isfinite(a) and math.isfinite(b) and 0 <= a <= b):
            p.error(f"Intervalo inválido no segmento {i}")
        linhas.append((f"{fonte}-{i:04d}", a, b, str(s["text"]).strip()))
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
