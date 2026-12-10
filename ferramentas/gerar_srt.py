"""Cria legendas SRT a partir dos trechos de uma transcrição JSON."""
import argparse
import json
import math
from pathlib import Path

def tempo(segundos):
    milissegundos = round(segundos * 1000)
    horas, resto = divmod(milissegundos, 3600000)
    minutos, resto = divmod(resto, 60000)
    segundos, ms = divmod(resto, 1000)
    return f"{horas:02d}:{minutos:02d}:{segundos:02d},{ms:03d}"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transcricao", type=Path)
    parser.add_argument("saida", type=Path)
    args = parser.parse_args()
    if args.saida.exists():
        parser.error("Escolha uma saída que ainda não exista.")
    try:
        dados = json.loads(args.transcricao.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as e:
        parser.error(f"Não foi possível ler a transcrição JSON: {e}")
    if not isinstance(dados, list):
        parser.error("A transcrição precisa ser uma lista de segmentos.")
    blocos = []
    for segmento in dados:
        if not isinstance(segmento, dict) or not all(k in segmento for k in ("start", "end", "text")):
            parser.error("Cada segmento precisa ter start, end e text.")
        try:
            inicio, fim = float(segmento["start"]), float(segmento["end"])
            texto = str(segmento["text"]).strip()
        except (TypeError, ValueError):
            parser.error("Cada segmento precisa ter start e end numéricos e text.")
        if not (math.isfinite(inicio) and math.isfinite(fim) and 0 <= inicio < fim):
            parser.error("A transcrição contém um intervalo inválido.")
        if texto:
            blocos.append(f"{len(blocos) + 1}\n{tempo(inicio)} --> {tempo(fim)}\n{texto}\n")
    if not blocos:
        parser.error("Nenhuma legenda gerada: a transcrição não tem trechos com texto.")
    with args.saida.open("x", encoding="utf-8") as arquivo:
        arquivo.write("\n".join(blocos))
    print(f"Geradas {len(blocos)} legendas em {args.saida}. Revise texto e sincronia.")

if __name__ == "__main__":
    main()
