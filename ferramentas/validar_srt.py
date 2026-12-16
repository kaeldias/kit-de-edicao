"""Confere sintaxe e tempos de arquivos SRT; não valida o conteúdo falado."""
import argparse
from pathlib import Path
import re
import sys

TIME = r"(\d{2,}):(\d{2}):(\d{2}),(\d{3})"
LINE = re.compile(rf"^{TIME}\s+-->\s+{TIME}$")


def millis(parts):
    h, m, s, ms = map(int, parts)
    if m >= 60 or s >= 60:
        raise ValueError("minutos ou segundos fora do intervalo")
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def validar(texto):
    erros = []
    anterior = 0
    blocos = re.split(r"\n\s*\n", texto.strip().replace("\r\n", "\n").replace("\r", "\n")) if texto.strip() else []
    if not blocos:
        return ["Arquivo vazio"]
    for numero, bloco in enumerate(blocos, 1):
        linhas = bloco.splitlines()
        if len(linhas) < 3 or linhas[0].strip() != str(numero) or not any(x.strip() for x in linhas[2:]):
            erros.append(f"Bloco {numero}: índice sequencial ou texto ausente")
            continue
        match = LINE.fullmatch(linhas[1].strip())
        if not match:
            erros.append(f"Bloco {numero}: tempos inválidos")
            continue
        try:
            inicio, fim = millis(match.groups()[:4]), millis(match.groups()[4:])
        except ValueError as exc:
            erros.append(f"Bloco {numero}: {exc}")
            continue
        if fim <= inicio:
            erros.append(f"Bloco {numero}: término deve ser posterior ao início")
        if inicio < anterior:
            erros.append(f"Bloco {numero}: sobreposição ou ordem incorreta")
        anterior = max(anterior, fim)
    return erros


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("arquivo", type=Path)
    args = p.parse_args()
    if not args.arquivo.is_file():
        p.error(f"Arquivo SRT não encontrado: {args.arquivo}")
    try:
        erros = validar(args.arquivo.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError) as exc:
        p.exit(2, f"Falha ao ler SRT: {exc}\n")
    if erros:
        print("\n".join(erros))
        return 1
    print("SRT: tempos e estrutura válidos; revise texto e sincronia no vídeo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
