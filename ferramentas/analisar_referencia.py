"""Analisa vídeos de referência por amostragem: duração, cortes filtrados (>0,15s), preto puro, cor de sombra, paleta e diferenças visuais aproximadas.

Uso:
  python -X utf8 analisar_referencia.py pasta_com_videos [--gerar-guia]

Grava <pasta>/analise.json, <pasta>/<video>_quadros.jpg e (com --gerar-guia) <pasta>/guia_estilo_medido.md.
"""
import argparse
import json
import re
import statistics
import subprocess
from collections import Counter
from pathlib import Path

import numpy as np


def _para_hex(rgb) -> str:
    r, g, b = (max(0, min(255, int(round(c)))) for c in rgb)
    return f"#{r:02x}{g:02x}{b:02x}"


def _filtrar_cortes(cortes: list[float], gap_min: float = 0.15) -> list[float]:
    filtrados = []
    for t in sorted(cortes):
        if not filtrados or (t - filtrados[-1]) >= gap_min:
            filtrados.append(t)
    return filtrados


def _medir_visual(video: Path, dur: float, n_amostras: int = 16) -> dict:
    w, h = 160, 90
    fps_amostra = max(n_amostras / max(dur, 0.5), 0.1)
    raw = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-i", str(video),
            "-vf", f"fps={fps_amostra:.6f},scale={w}:{h}",
            "-frames:v", str(n_amostras), "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ],
        capture_output=True,
    ).stdout
    tam_frame = w * h * 3
    qtd = len(raw) // tam_frame
    if qtd == 0:
        return {"preto_puro_pct": 0.0, "sombra_hex": "#101014", "paleta_hex": [], "movimento_camera": 0.0, "classe_movimento": "estatico"}

    frames = np.frombuffer(raw[: qtd * tam_frame], dtype=np.uint8).reshape(qtd, h, w, 3)
    pixels = frames.reshape(-1, 3)

    # Porcentagem de preto puro (R,G,B < 12)
    mask_preto = np.all(pixels < 12, axis=1)
    preto_pct = round(float(np.mean(mask_preto)) * 100.0, 2)

    # Cor mediana das sombras reais (luma < 55, fallback 10% mais escuros)
    luma = 0.2126 * pixels[:, 0] + 0.7152 * pixels[:, 1] + 0.0722 * pixels[:, 2]
    escuros = pixels[luma < 55]
    if len(escuros) < 32:
        limiar = np.percentile(luma, 10)
        escuros = pixels[luma <= limiar]
    sombra_rgb = np.median(escuros, axis=0) if len(escuros) else np.array([16, 16, 20])
    sombra_hex = _para_hex(sombra_rgb)

    # Top 5 cores dominantes quantizadas em blocos de 24
    q = (pixels[::4] // 24) * 24 + 12
    cont = Counter(map(tuple, q))
    paleta_hex = [_para_hex(cor) for cor, _ in cont.most_common(5)]

    # Movimento medio por amostragem entre amostras consecutivas
    if qtd > 1:
        diffs = np.abs(frames[1:].astype(np.float32) - frames[:-1].astype(np.float32))
        mov = round(float(np.mean(diffs)), 2)
    else:
        mov = 0.0
    classe = "estatico" if mov < 4.0 else ("suave_glide" if mov < 16.0 else "dinamico")

    return {
        "preto_puro_pct": preto_pct,
        "sombra_hex": sombra_hex,
        "paleta_hex": paleta_hex,
        "movimento_camera": mov,
        "classe_movimento": classe,
    }


def _escrever_guia(pasta: Path, res: dict) -> Path:
    itens = list(res.values())
    durs = [x["duracao"] for x in itens]
    segs = [x["seg_por_plano"] for x in itens]
    pretos = [x["preto_puro_pct"] for x in itens]
    movs = [x["movimento_camera"] for x in itens]
    sombras = [x["sombra_hex"] for x in itens if x.get("sombra_hex")]
    paleta = Counter(c for x in itens for c in x.get("paleta_hex", []))
    classes = Counter(x["classe_movimento"] for x in itens)

    guia = [
        "# Guia de Estilo Medido Quantitativamente",
        f"\nAnalisados **{len(itens)}** vídeo(s) em `{pasta}`.\n",
        "## Parâmetros Mensurados (Regra numérica para Skill / Prompt)",
        f"- **Duração mediana dos vídeos:** {statistics.median(durs):.1f} s",
        f"- **Ritmo de corte (seg/plano):** mediana {statistics.median(segs):.2f} s (intervalo {min(segs):.2f}–{max(segs):.2f} s)",
        f"- **Movimento médio de câmera:** mediana {statistics.median(movs):.2f} (classe predominante: `{classes.most_common(1)[0][0]}`)",
        f"- **Preto puro (`R,G,B < 12`):** mediana {statistics.median(pretos):.2f}% {'(evitar #000000 chapado; usar sombras tintadas)' if statistics.median(pretos) < 5 else '(contraste escuro forte)'}",
        f"- **Cor real das sombras:** {', '.join(f'`{s}`' for s in dict.fromkeys(sombras))}",
        f"- **Paleta dominante (Top 5):** {', '.join(f'`{c}`' for c, _ in paleta.most_common(5))}",
    ]
    guia.append("\n## Detalhe por Vídeo\n")
    for nome, d in res.items():
        guia.append(
            f"- `{nome}`: {d['duracao']}s | {d['cortes']} cortes ({d['seg_por_plano']}s/plano) | "
            f"preto={d['preto_puro_pct']}% | sombra=`{d['sombra_hex']}` | mov={d['movimento_camera']} (`{d['classe_movimento']}`)"
        )
    out = pasta / "guia_estilo_medido.md"
    out.write_text("\n".join(guia) + "\n", encoding="utf-8")
    return out


def analisar_pasta(pasta: Path, gerar_guia: bool = False) -> dict:
    if not pasta.is_dir():
        raise FileNotFoundError(f"Pasta não encontrada: {pasta}")
    videos = sorted(p for p in pasta.iterdir()
                    if p.is_file() and p.suffix.lower() in {".mp4", ".mov", ".mkv"})
    if not videos:
        raise FileNotFoundError(f"Nenhum vídeo (.mp4, .mov, .mkv) encontrado em {pasta}")
    ignorados = sorted(p.name for p in pasta.iterdir()
                       if p.is_file() and p.suffix.lower() in {".avi", ".webm", ".m4v", ".flv", ".wmv"})
    if ignorados:
        print(f"Aviso: ignorados (formatos não analisados): {', '.join(ignorados)}")

    destinos = [pasta / "analise.json"] + [pasta / f"{v.stem}_quadros.jpg" for v in videos]
    if gerar_guia:
        destinos.append(pasta / "guia_estilo_medido.md")
    existentes = [str(d) for d in destinos if d.exists()]
    if existentes:
        raise FileExistsError(f"Resultados já existem: {', '.join(existentes)}")
    res = {}
    for v in videos:
        dur = float(
            subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(v)],
                capture_output=True, text=True, check=True,
            ).stdout.strip()
        )
        r = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", str(v), "-vf", "select='gt(scene,0.32)',showinfo", "-an", "-f", "null", "-"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        cortes_brutos = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
        cortes = _filtrar_cortes(cortes_brutos, gap_min=0.15)

        lo = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", str(v), "-af", "ebur128", "-f", "null", "-"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        ).stderr
        lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", lo)

        vis = _medir_visual(v, dur)

        subprocess.run(
            [
                "ffmpeg", "-n", "-loglevel", "error", "-i", str(v),
                "-vf", f"fps={12 / max(dur, 0.5):.4f},scale=180:-1,tile=6x2",
                "-frames:v", "1", "-update", "1", str(pasta / f"{v.stem}_quadros.jpg"),
            ],
            check=True,
        )

        res[v.name] = dict(
            duracao=round(dur, 1),
            cortes=len(cortes),
            seg_por_plano=round(dur / max(1, len(cortes) + 1), 2),
            primeiro_corte=round(cortes[0], 2) if cortes else None,
            lufs=float(lufs[-1]) if lufs else None,
            **vis,
        )
        print(v.name, json.dumps(res[v.name], ensure_ascii=False), flush=True)

    (pasta / "analise.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    if gerar_guia:
        guia = _escrever_guia(pasta, res)
        print("GUIA_GERADO:", guia, flush=True)
    return res


def main():
    ap = argparse.ArgumentParser(description="Analisa vídeos de referência por amostragem.")
    ap.add_argument("pasta", type=Path, help="Pasta contendo vídeos (.mp4, .mov, .mkv)")
    ap.add_argument("--gerar-guia", action="store_true", help="Gera <pasta>/guia_estilo_medido.md com métricas numéricas")
    args = ap.parse_args()
    try:
        analisar_pasta(args.pasta, gerar_guia=args.gerar_guia)
    except FileNotFoundError as erro:
        ap.error(str(erro))


if __name__ == "__main__":
    main()
