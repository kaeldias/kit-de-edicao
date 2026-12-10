"""Corta trechos de silêncio de um vídeo ou áudio com FFmpeg.

Detecta os silêncios com silencedetect, mantém uma margem de silêncio em
cada lado da fala e corta o resto. Vídeo e áudio saem sincronizados.
Nunca sobrescreve a entrada nem uma saída existente.
"""
import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path


def rodar(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(r.stderr[-2200:])
    return r.stderr


def provar(cmd):
    # ffprobe escreve o JSON na saída padrão; ffmpeg, no erro padrão.
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(r.stderr[-2200:])
    return r.stdout


def duracao(entrada):
    saida = provar(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                    "-of", "json", str(entrada)])
    valor = float(json.loads(saida)["format"]["duration"])
    if not math.isfinite(valor) or valor <= 0:
        raise RuntimeError("Não foi possível medir a duração do arquivo.")
    return valor


def tem_fluxo(entrada, tipo):
    saida = provar(["ffprobe", "-v", "error", "-select_streams", f"{tipo}:0",
                    "-show_entries", "stream=codec_type", "-of", "json", str(entrada)])
    return bool(json.loads(saida).get("streams"))


def detectar_silencios(entrada, limiar, duracao_minima, total):
    log = rodar(["ffmpeg", "-hide_banner", "-nostats", "-i", str(entrada),
                 "-map", "0:a:0", "-af",
                 f"silencedetect=noise={limiar}dB:d={duracao_minima}",
                 "-f", "null", "-"])
    inicios = [float(v) for v in re.findall(r"silence_start: ([0-9.]+)", log)]
    fins = [float(v) for v in re.findall(r"silence_end: ([0-9.]+)", log)]
    silencios = []
    for i, inicio in enumerate(inicios):
        fim = fins[i] if i < len(fins) else total
        if fim - inicio >= duracao_minima:
            silencios.append((inicio, min(fim, total)))
    return silencios


def intervalos_manter(silencios, total, margem):
    removidos = []
    for inicio, fim in silencios:
        inicio_c, fim_c = inicio + margem, fim - margem
        if fim_c > inicio_c:
            removidos.append((inicio_c, fim_c))
    manter = []
    cursor = 0.0
    for inicio, fim in removidos:
        if inicio > cursor:
            manter.append((cursor, inicio))
        cursor = max(cursor, fim)
    if cursor < total:
        manter.append((cursor, total))
    return [m for m in manter if m[1] - m[0] > 0.01]


def expressao(intervalos):
    return "+".join(f"between(t,{inicio:.3f},{fim:.3f})" for inicio, fim in intervalos)


def cortar(entrada, saida, intervalos, com_video):
    expr = expressao(intervalos)
    cmd = ["ffmpeg", "-n", "-hide_banner", "-nostats", "-i", str(entrada)]
    if com_video:
        cmd += ["-map", "0:v:0", "-map", "0:a:0?",
                "-vf", f"select='{expr}',setpts=N/FRAME_RATE/TB",
                "-af", f"aselect='{expr}',asetpts=N/SR/TB",
                "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p"]
    else:
        cmd += ["-map", "0:a:0", "-af", f"aselect='{expr}',asetpts=N/SR/TB"]
    if saida.suffix.lower() == ".wav":
        cmd += ["-c:a", "pcm_s24le"]
    else:
        cmd += ["-c:a", "aac", "-b:a", "192k"]
        if com_video:
            cmd += ["-movflags", "+faststart"]
    cmd += [str(saida)]
    rodar(cmd)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("entrada", type=Path)
    ap.add_argument("saida", type=Path, nargs="?")
    ap.add_argument("--limiar", type=float, default=-40.0,
                    help="limiar de silêncio em dB (padrão: -40)")
    ap.add_argument("--duracao-minima", type=float, default=0.5,
                    help="silêncio mínimo em segundos para cortar (padrão: 0.5)")
    ap.add_argument("--margem", type=float, default=0.1,
                    help="silêncio mantido em cada lado da fala, em segundos (padrão: 0.1)")
    ap.add_argument("--listar", action="store_true",
                    help="só lista os silêncios, sem cortar")
    a = ap.parse_args()
    if not a.entrada.is_file():
        ap.error("A entrada precisa existir.")
    if a.limiar >= 0:
        ap.error("O limiar precisa ser negativo, em dB.")
    if a.duracao_minima <= 0 or a.margem < 0:
        ap.error("A duração mínima precisa ser positiva e a margem não pode ser negativa.")
    if a.listar:
        if a.saida is not None:
            ap.error("--listar não usa arquivo de saída.")
    elif a.saida is None:
        ap.error("Informe o arquivo de saída ou use --listar.")
    elif a.saida.exists() or a.entrada.resolve() == a.saida.resolve():
        ap.error("A saída precisa ser um arquivo novo e diferente da entrada.")
    elif a.saida.suffix.lower() not in {".mp4", ".m4a", ".wav"}:
        ap.error("Saída suportada: .mp4, .m4a ou .wav.")
    try:
        if not tem_fluxo(a.entrada, "a"):
            raise RuntimeError("O arquivo não tem áudio para analisar.")
        total = duracao(a.entrada)
        silencios = detectar_silencios(a.entrada, a.limiar, a.duracao_minima, total)
        manter = intervalos_manter(silencios, total, a.margem)
        removido = total - sum(fim - inicio for inicio, fim in manter)
        resumo = {"entrada": str(a.entrada), "duracao_total": round(total, 2),
                  "silencios": [[round(i, 2), round(f, 2)] for i, f in silencios],
                  "manter": [[round(i, 2), round(f, 2)] for i, f in manter],
                  "segundos_removidos": round(removido, 2)}
        if a.listar:
            print(json.dumps(resumo, ensure_ascii=False, indent=2))
            return
        if not silencios:
            print("Nenhum silêncio encontrado com esses parâmetros. Nada foi cortado.")
            return
        fala = total - sum(fim - inicio for inicio, fim in silencios)
        if fala <= 0.01:
            raise RuntimeError("O arquivo é só silêncio com esses parâmetros. Nada foi cortado.")
        if not manter:
            raise RuntimeError("O arquivo é só silêncio com esses parâmetros. Nada foi cortado.")
        com_video = tem_fluxo(a.entrada, "v")
        if com_video and a.saida.suffix.lower() != ".mp4":
            ap.error("Com vídeo, a saída precisa ser .mp4.")
        a.saida.parent.mkdir(parents=True, exist_ok=True)
        cortar(a.entrada, a.saida, manter, com_video)
        resumo["saida"] = str(a.saida)
        resumo["duracao_saida"] = round(duracao(a.saida), 2)
        print(json.dumps(resumo, ensure_ascii=False, indent=2))
        print("Ouça o resultado antes de usar.")
    except RuntimeError as e:
        print(f"Erro: {e}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
