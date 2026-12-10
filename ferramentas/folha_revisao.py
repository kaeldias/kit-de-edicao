"""Folhas de quadros com o tempo escrito, para a revisão com nota antes de entregar.

Uso: python -X utf8 folha_revisao.py video.mp4 [pasta_saida] [--passo 1.0]
Grava abertura.jpg (primeiros 3 s, a cada 0,25 s), folha_NN.jpg (vídeo todo) e notas.json (rubrica em branco).
Depois: olhar as folhas, dar nota de 0 a 10 em cada item de notas.json, corrigir o que ficar abaixo de 7
(no máximo 3 voltas). Ver docs/revisao.md; os 9 itens e as notas ficam em notas.json.
"""
import argparse
import io
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ITENS = ["abertura", "leitura_do_texto", "rosto_sem_cobertura", "ritmo", "imagem", "som_junto_da_imagem",
         "fidelidade_ao_que_foi_dito", "cara_de_ia", "privacidade"]


def duracao(v):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(v)],
                                capture_output=True, text=True, check=True).stdout)


def quadro(v, t, larg):
    b = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(v), "-frames:v", "1",
                        "-vf", f"scale={larg}:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(b)).convert("RGB") if b else None


def folha(v, tempos, destino, colunas, larg):
    try:
        fonte = ImageFont.truetype("arialbd.ttf", 22)
    except OSError:
        fonte = ImageFont.load_default()
    imgs = [(t, q) for t in tempos if (q := quadro(v, t, larg)) is not None]
    if not imgs:
        return
    alt = imgs[0][1].height
    linhas = (len(imgs) + colunas - 1) // colunas
    tela = Image.new("RGB", (colunas * (larg + 6), linhas * (alt + 6)), (40, 40, 40))
    for k, (t, q) in enumerate(imgs):
        d = ImageDraw.Draw(q)
        rotulo = f"{t:.2f}s"
        d.rectangle([0, q.height - 30, d.textlength(rotulo, font=fonte) + 12, q.height], fill=(0, 0, 0))
        d.text((6, q.height - 27), rotulo, font=fonte, fill=(255, 230, 0))
        tela.paste(q, ((k % colunas) * (larg + 6), (k // colunas) * (alt + 6)))
    tela.save(destino, quality=88)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video")
    ap.add_argument("saida", nargs="?")
    ap.add_argument("--passo", type=float, default=1.0)
    a = ap.parse_args()
    v = Path(a.video)
    saida = Path(a.saida) if a.saida else v.with_name(v.stem + "_revisao")
    if a.passo <= 0:
        ap.error("--passo deve ser positivo")
    if not v.is_file():
        ap.error(f"Vídeo não encontrado: {v}")
    try:
        dur = duracao(v)
    except subprocess.CalledProcessError:
        ap.error(f"Não foi possível ler a duração de {v}; confira se é um vídeo válido.")
    if saida.exists():
        ap.error("Escolha uma pasta de saída que ainda não exista")
    saida.mkdir(parents=True)
    folha(v, [k * 0.25 for k in range(12) if k * 0.25 < dur], saida / "abertura.jpg", 6, 270)
    tempos, t = [], 0.0
    while t < dur - 0.05:
        tempos.append(round(t, 3))
        t += a.passo
    for n in range(0, len(tempos), 24):
        folha(v, tempos[n:n + 24], saida / f"folha_{n // 24 + 1:02d}.jpg", 8, 216)
    notas = saida / "notas.json"
    if not notas.exists():
        notas.write_text(json.dumps({"video": v.name, "voltas": [{"notas": {i: None for i in ITENS}, "corrigir": []}]},
                                    ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{dur:.1f}s -> {saida}")
    for f in sorted(saida.glob("*.jpg")):
        print(" ", f.name)


if __name__ == "__main__":
    main()
