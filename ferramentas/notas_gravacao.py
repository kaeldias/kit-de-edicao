"""Acha recados de edição falados durante a gravação.

Durante a gravação a pessoa diz "nota de edição", fala o que quer e termina com "fim da nota".
Sem o "fim da nota", o recado vai até uma pausa de 2 s. O trecho do recado deve ser cortado do vídeo.

Uso: python -X utf8 notas_gravacao.py transcricao.json [saida.json] [--inicio "nota de edição"] [--fim "fim da nota"]
A transcrição é a saída do transcrever.py (segmentos com words [{w, s, e}]).
A saída de transcrever_openvino.py não traz words com tempos; use transcrever.py.
"""
import argparse
import json
import re
import unicodedata
from pathlib import Path

PAUSA = 2.0


def limpa(t):
    t = unicodedata.normalize("NFKD", t.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in t if not unicodedata.combining(c)))


def acha(palavras, i, frase):
    alvo = [limpa(p) for p in frase.split()]
    return [limpa(p["w"]) for p in palavras[i:i + len(alvo)]] == alvo


def notas(segmentos, inicio="nota de edição", fim="fim da nota"):
    palavras = [w for s in segmentos for w in s.get("words", [])]
    ni, nf = len(inicio.split()), len(fim.split())
    res, i = [], 0
    while i < len(palavras):
        if not acha(palavras, i, inicio):
            i += 1
            continue
        j, corpo, fechou = i + ni, [], False
        while j < len(palavras):
            if acha(palavras, j, fim):
                fechou = True
                break
            if acha(palavras, j, inicio):
                break
            if corpo and palavras[j]["s"] - corpo[-1]["e"] >= PAUSA:
                break
            corpo.append(palavras[j])
            j += 1
        ultimo = palavras[j + nf - 1] if fechou and j + nf - 1 < len(palavras) else (corpo[-1] if corpo else palavras[i + ni - 1])
        # sem o "fim da nota" falado, o corte pode levar fala boa junto: conferir antes de cortar
        res.append({"cortar_de": round(palavras[i]["s"], 2), "cortar_ate": round(ultimo["e"], 2),
                    "recado": " ".join(w["w"] for w in corpo).strip(" ,."), "fechado_com_fim_da_nota": fechou})
        i = j + (nf if fechou else 0)
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("transcricao")
    ap.add_argument("saida", nargs="?")
    ap.add_argument("--inicio", default="nota de edição")
    ap.add_argument("--fim", default="fim da nota")
    a = ap.parse_args()
    if not a.inicio.strip() or not a.fim.strip():
        ap.error('Informe marcadores de início e fim com palavras.')
    if a.saida and Path(a.saida).exists():
        ap.error("Escolha um arquivo de saída que ainda não exista.")
    try:
        dados = json.loads(Path(a.transcricao).read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as e:
        ap.error(f"Não foi possível ler a transcrição JSON: {e}")
    if not isinstance(dados, list):
        ap.error("A transcrição precisa ser uma lista de segmentos.")
    for i, s in enumerate(dados, 1):
        if not isinstance(s, dict):
            ap.error(f"Segmento {i} precisa ser um objeto com words.")
        for w in s.get("words", []):
            if not isinstance(w, dict) or not all(k in w for k in ("w", "s", "e")):
                ap.error(f"Segmento {i} tem palavra sem w, s ou e.")
    if not any(s.get("words") for s in dados):
        print("Aviso: a transcrição não tem palavras com tempos (campo words vazio); nenhum recado pode ser encontrado.")
    r = notas(dados, a.inicio, a.fim)
    for n in r:
        aviso = "" if n["fechado_com_fim_da_nota"] else "  [sem 'fim da nota': conferir o corte]"
        print(f"{n['cortar_de']:7.2f}-{n['cortar_ate']:7.2f}  {n['recado']}{aviso}")
    print(f"{len(r)} recado(s)")
    if a.saida:
        Path(a.saida).open("x", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
