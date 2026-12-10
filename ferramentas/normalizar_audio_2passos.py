"""Loudnorm em duas passagens. Nunca sobrescreve a entrada nem uma saída existente."""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess
import sys


def rodar(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(r.stderr[-2200:])
    return r.stderr


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("entrada", type=Path)
    ap.add_argument("saida", type=Path)
    ap.add_argument("--lufs", type=float, default=-14)
    ap.add_argument("--pico", type=float, default=-1.5)
    ap.add_argument("--lra", type=float, default=11)
    a = ap.parse_args()
    if not a.entrada.is_file() or a.entrada.resolve() == a.saida.resolve() or a.saida.exists():
        ap.error("Entrada precisa existir e saída deve ser um arquivo novo e diferente.")
    if a.saida.suffix.lower() not in {".wav", ".mp4", ".m4a", ".flac"}:
        ap.error("Saída suportada: .wav, .flac, .m4a ou .mp4.")
    base = f"loudnorm=I={a.lufs}:TP={a.pico}:LRA={a.lra}"
    log = rodar(["ffmpeg", "-hide_banner", "-nostats", "-i", str(a.entrada),
                 "-map", "0:a:0", "-vn", "-af", base + ":print_format=json", "-f", "null", "-"])
    blocos = re.findall(r'\{\s*"input_i".*?\}', log, re.S)
    if not blocos:
        raise RuntimeError("FFmpeg não devolveu a medição loudnorm.")
    m = json.loads(blocos[-1])
    campos = {"measured_I": "input_i", "measured_TP": "input_tp", "measured_LRA": "input_lra",
              "measured_thresh": "input_thresh", "offset": "target_offset"}
    if not all(math.isfinite(float(m[k])) for k in campos.values()):
        raise RuntimeError("Medição não finita; verifique se há áudio ou silêncio total.")
    filtro = base + "".join(f":{k}={m[v]}" for k, v in campos.items()) + ":linear=true:print_format=json"
    cmd = ["ffmpeg", "-n", "-hide_banner", "-nostats", "-i", str(a.entrada)]
    if a.saida.suffix.lower() == ".mp4":
        # "?" porque a entrada pode ser só áudio, sem fluxo de vídeo.
        cmd += ["-map", "0:v:0?", "-map", "0:a:0", "-c:v", "copy"]
    else:
        cmd += ["-map", "0:a:0", "-vn"]
    cmd += ["-af", filtro, "-ar", "48000"]
    if a.saida.suffix.lower() in {".mp4", ".m4a"}:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    elif a.saida.suffix.lower() == ".wav":
        cmd += ["-c:a", "pcm_s24le"]
    cmd += [str(a.saida)]
    a.saida.parent.mkdir(parents=True, exist_ok=True)
    log_final = rodar(cmd)
    final = re.findall(r'\{\s*"input_i".*?\}', log_final, re.S)
    print(json.dumps({"saida": str(a.saida), "alvo_lufs": a.lufs,
                      "medicao": json.loads(final[-1]) if final else None}, ensure_ascii=False, indent=2))
    # O AAC pode alterar o pico: conferir o arquivo exportado com folha_revisao.py.


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as e:
        print(f"Erro: {e}", file=sys.stderr)
        raise SystemExit(1)
