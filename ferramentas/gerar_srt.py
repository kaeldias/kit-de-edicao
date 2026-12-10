"""Cria legendas SRT a partir dos trechos de uma transcrição JSON.

Com --palavras-por-legenda N, cada trecho é dividido em legendas de até N
palavras, com o tempo distribuído conforme a quantidade de palavras.
"""


def dividir(inicio, fim, texto, max_palavras):
    palavras = texto.split()
    if not max_palavras or len(palavras) <= max_palavras:
        return [(inicio, fim, texto)]
    grupos = [palavras[i:i + max_palavras] for i in range(0, len(palavras), max_palavras)]
    if (fim - inicio) * 1000 < len(grupos):
        return [(inicio, fim, texto)]
    duracao = fim - inicio
    limites = [inicio]
    acumulado = 0
    for grupo in grupos[:-1]:
        acumulado += len(grupo)
        limites.append(inicio + duracao * acumulado / len(palavras))
    limites.append(fim)
    partes = []
    for i, grupo in enumerate(grupos):
        ini, fim_parte = limites[i], limites[i + 1]
        if round((fim_parte - ini) * 1000) < 1 and partes:
            ini_ant, _, texto_ant = partes[-1]
            partes[-1] = (ini_ant, fim_parte, texto_ant + " " + " ".join(grupo))
        else:
            partes.append((ini, fim_parte, " ".join(grupo)))
    return partes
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
    parser.add_argument("--palavras-por-legenda", type=int, default=None,
                        help="divide cada trecho em legendas de até N palavras")
    args = parser.parse_args()
    if args.saida.exists():
        parser.error("Escolha uma saída que ainda não exista.")
    if args.palavras_por_legenda is not None and args.palavras_por_legenda < 1:
        parser.error("--palavras-por-legenda precisa ser ao menos 1.")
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
            for ini, fim, pedaco in dividir(inicio, fim, texto, args.palavras_por_legenda):
                blocos.append(f"{len(blocos) + 1}\n{tempo(ini)} --> {tempo(fim)}\n{pedaco}\n")
    if not blocos:
        parser.error("Nenhuma legenda gerada: a transcrição não tem trechos com texto.")
    with args.saida.open("x", encoding="utf-8") as arquivo:
        arquivo.write("\n".join(blocos))
    print(f"Geradas {len(blocos)} legendas em {args.saida}. Revise texto e sincronia.")

if __name__ == "__main__":
    main()
