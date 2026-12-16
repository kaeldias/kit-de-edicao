"""Comparação descritiva de retenção. Arquivo CSV separado por ponto e vírgula."""

import csv
import math
import sys
from collections import defaultdict
from pathlib import Path

campos = "serie plataforma formato janela_h ponto_s definicao publicacao variante duracao_s retencao_pct visualizacoes observacao".split()


def analisar(path):
    grupos = defaultdict(dict)
    with path.open(encoding="utf-8-sig", newline="") as f:
        c = csv.DictReader(f, delimiter=";")
        if c.fieldnames != campos:
            raise ValueError("Cabeçalho diferente de retention.csv")
        for n, x in enumerate(c, 2):
            if not any(x.values()):
                continue
            if None in x or any(not (x[k] or "").strip() for k in campos[:10]):
                raise ValueError(f"Linha {n} incompleta. Omita pontos sem medição.")
            x = {k: (v or "").strip() for k, v in x.items()}
            h, p, d, v = [
                float(x[k].replace(",", "."))
                for k in ("janela_h", "ponto_s", "duracao_s", "retencao_pct")
            ]
            if (
                not all(map(math.isfinite, (h, p, d, v)))
                or not (h > 0 and 0 < p <= d and 0 <= v <= 100)
                or x["variante"] not in ("A", "B", "C")
            ):
                raise ValueError(
                    f"Dados inválidos na linha {n}. Use percentuais de 0 a 100."
                )
            if x["visualizacoes"] and (
                not x["visualizacoes"].isdecimal() or int(x["visualizacoes"]) < 1
            ):
                raise ValueError(f"Amostra inválida na linha {n}")
            chave = (x["serie"], x["plataforma"], x["formato"], h, p, x["definicao"])
            if x["publicacao"] in grupos[chave]:
                raise ValueError(f"Publicação duplicada no mesmo ponto, linha {n}")
            grupos[chave][x["publicacao"]] = (
                x["variante"],
                v,
                x["visualizacoes"] or "n/d",
            )
    if not grupos:
        return "Sem medição."
    saida = []
    for (serie, rede, formato, h, p, definicao), itens in grupos.items():
        saida.append(f"{serie} · {rede} · {formato} · {h:g} h · {p:g} s · {definicao}")
        for nome, (var, v, views) in itens.items():
            saida.append(f"{var} · {nome} · {v:g}% · visualizações {views}")
        if len({z[0] for z in itens.values()}) < 2:
            saida.append("Sem outra variante comparável.")
        else:
            valores = [z[1] for z in itens.values()]
            saida.append(
                f"Amplitude observada entre publicações: {max(valores) - min(valores):.2f} pontos percentuais."
            )
    return "\n".join(saida)


if __name__ == "__main__":
    try:
        print(
            analisar(
                Path(sys.argv[1])
                if len(sys.argv) > 1
                else Path(__file__).with_suffix(".csv")
            )
        )
    except (ValueError, OSError) as e:
        sys.exit(str(e))
