"""Transcreve com OpenVINO GenAI a partir de um modelo já baixado.

A saída traz "words": [] em cada segmento (sem tempos por palavra) e não serve
para notas_gravacao.py; use transcrever.py quando precisar de palavras com tempos.
"""
import argparse
import json
from pathlib import Path
import subprocess

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("saida", type=Path)
    parser.add_argument("--modelo", type=Path, required=True, help="Pasta de um modelo Whisper para OpenVINO")
    parser.add_argument("--dispositivo", choices=["CPU", "GPU", "NPU"], default="CPU")
    parser.add_argument("--idioma", default="pt")
    args = parser.parse_args()
    if not args.entrada.is_file() or not args.modelo.is_dir():
        parser.error("Informe uma mídia e uma pasta de modelo existentes.")
    if args.saida.exists():
        parser.error("Escolha uma saída que ainda não exista.")
    try:
        import numpy as np
        import openvino_genai as ov_genai
    except ImportError:
        parser.exit(1, "Instale openvino-genai e numpy no ambiente Python.\n")
    try:
        raw = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(args.entrada), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
            capture_output=True, check=True,
        ).stdout
    except subprocess.CalledProcessError:
        parser.error(f"Não foi possível decodificar {args.entrada}; confira se é uma mídia válida.")
    pcm = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    if pcm.size == 0:
        parser.error(f"Nenhum áudio decodificado de {args.entrada}.")
    pipe = ov_genai.WhisperPipeline(str(args.modelo), args.dispositivo)
    config = pipe.get_generation_config()
    config.language = f"<|{args.idioma}|>"
    config.task = "transcribe"
    config.return_timestamps = True
    result = pipe.generate(pcm, config)
    segments = [
        {"start": round(chunk.start_ts, 2), "end": round(chunk.end_ts, 2),
         "text": chunk.text.strip(), "words": []}
        for chunk in (result.chunks or [])
    ]
    with args.saida.open("x", encoding="utf-8") as output:
        json.dump(segments, output, ensure_ascii=False, indent=2)
    print(f"Gerados {len(segments)} segmentos em {args.saida}; sem tempos por palavra.")
    for segment in segments:
        print(f"[{segment['start']:.2f}-{segment['end']:.2f}] {segment['text']}")

if __name__ == "__main__":
    main()
