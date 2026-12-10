"""Cria um perfil de estilo para o projeto (ritmo, legenda, volume, fontes e cores).

Pergunta cada valor com um padrão sugerido ou aceita todos por flags com
--nao-interativo. Grava perfil.json na pasta do projeto. Nunca sobrescreve
um perfil existente sem --sobrescrever.
"""
import argparse
import json
import sys
from pathlib import Path


PADRAO = {
    "ritmo_palavras_por_minuto": 140,
    "estilo_legenda": "longa",
    "alvo_lufs": -14.0,
    "fontes": "",
    "cores": "",
}


def inteiro_positivo(valor):
    numero = int(valor)
    if numero <= 0:
        raise ValueError("precisa ser um número inteiro positivo")
    return numero


def lufs(valor):
    numero = float(valor)
    if not -60 <= numero <= 0:
        raise ValueError("precisa estar entre -60 e 0")
    return numero


def estilo(valor):
    texto = valor.strip().lower()
    if texto not in {"curta", "longa"}:
        raise ValueError("precisa ser curta ou longa")
    return texto


def perguntar(texto, padrao, validar):
    while True:
        try:
            resposta = input(f"{texto} [{padrao}]: ").strip()
        except EOFError:
            raise RuntimeError("entrada interativa indisponível; use --nao-interativo.")
        if not resposta:
            return padrao
        try:
            return validar(resposta)
        except ValueError as e:
            print(f"Valor inválido: {e}. Tente de novo.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("projeto", type=Path, help="pasta do projeto")
    ap.add_argument("--perfil", type=Path, default=None,
                    help="arquivo do perfil (padrão: <projeto>/perfil.json)")
    ap.add_argument("--nao-interativo", action="store_true",
                    help="usa os valores das flags ou os padrões, sem perguntas")
    ap.add_argument("--ritmo", type=inteiro_positivo, default=None,
                    help="palavras por minuto (padrão: 140)")
    ap.add_argument("--estilo-legenda", type=estilo, default=None,
                    help="curta (1 a 3 palavras) ou longa (padrão: longa)")
    ap.add_argument("--alvo-lufs", type=lufs, default=None,
                    help="alvo de volume em LUFS (padrão: -14)")
    ap.add_argument("--fontes", default=None, help="fontes usadas no projeto")
    ap.add_argument("--cores", default=None, help="cores usadas no projeto")
    ap.add_argument("--sobrescrever", action="store_true",
                    help="substitui um perfil existente")
    a = ap.parse_args()
    if not a.projeto.is_dir():
        ap.error("A pasta do projeto precisa existir.")
    saida = a.perfil or a.projeto / "perfil.json"
    if saida.exists() and not a.sobrescrever:
        ap.error(f"O perfil já existe: {saida}. Use --sobrescrever para substituir.")
    valores = {
        "ritmo_palavras_por_minuto": a.ritmo if a.ritmo is not None else PADRAO["ritmo_palavras_por_minuto"],
        "estilo_legenda": a.estilo_legenda or PADRAO["estilo_legenda"],
        "alvo_lufs": a.alvo_lufs if a.alvo_lufs is not None else PADRAO["alvo_lufs"],
        "fontes": a.fontes if a.fontes is not None else PADRAO["fontes"],
        "cores": a.cores if a.cores is not None else PADRAO["cores"],
    }
    try:
        if not a.nao_interativo:
            if a.ritmo is None:
                valores["ritmo_palavras_por_minuto"] = perguntar(
                    "Ritmo da fala, em palavras por minuto", PADRAO["ritmo_palavras_por_minuto"],
                    inteiro_positivo)
            if a.estilo_legenda is None:
                valores["estilo_legenda"] = perguntar(
                    "Estilo da legenda (curta ou longa)", PADRAO["estilo_legenda"], estilo)
            if a.alvo_lufs is None:
                valores["alvo_lufs"] = perguntar(
                    "Alvo de volume, em LUFS", PADRAO["alvo_lufs"], lufs)
            if a.fontes is None:
                valores["fontes"] = input(f"Fontes usadas [{PADRAO['fontes'] or 'nenhuma'}]: ").strip()
            if a.cores is None:
                valores["cores"] = input(f"Cores usadas [{PADRAO['cores'] or 'nenhuma'}]: ").strip()
    except RuntimeError as e:
        print(f"Erro: {e}", file=sys.stderr)
        raise SystemExit(1)
    saida.parent.mkdir(parents=True, exist_ok=True)
    with saida.open("w" if a.sobrescrever else "x", encoding="utf-8") as arquivo:
        json.dump({"versao": 1, **valores}, arquivo, ensure_ascii=False, indent=2)
        arquivo.write("\n")
    print(f"Perfil gravado em {saida}:")
    print(json.dumps(valores, ensure_ascii=False, indent=2))
    print("Use esses valores nas outras ferramentas do kit para manter o padrão do projeto.")


if __name__ == "__main__":
    main()
