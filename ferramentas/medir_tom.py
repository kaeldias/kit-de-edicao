"""Estima a frequência fundamental por trechos de áudio. Uso: medir_tom.py áudio [segundos]."""
import argparse
import subprocess
from pathlib import Path

import numpy as np

SR = 16000


def tom(samples):
    """Devolve a mediana em Hz, ou zero quando não há quadros suficientes."""
    length = int(0.04 * SR)
    values = []
    for start in range(0, len(samples) - length, length // 2):
        frame = samples[start:start + length]
        if np.sqrt(np.mean(frame ** 2)) < 0.02:
            continue
        frame = frame - frame.mean()
        correlation = np.correlate(frame, frame, "full")[length - 1:]
        low, high = SR // 350, SR // 70
        lag = low + int(np.argmax(correlation[low:high]))
        if correlation[lag] > 0.45 * correlation[0]:
            values.append(SR / lag)
    return int(np.median(values)) if len(values) > 8 else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio")
    parser.add_argument("segundos", nargs="?", type=int, default=10)
    args = parser.parse_args()
    if args.segundos <= 0:
        parser.error("segundos deve ser positivo")
    if not Path(args.audio).is_file():
        parser.error(f"Arquivo de áudio não encontrado: {args.audio}")
    try:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", args.audio,
                              "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                             capture_output=True, check=True).stdout
    except subprocess.CalledProcessError:
        parser.error(f"Não foi possível decodificar {args.audio}; confira se é um áudio válido.")
    samples = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    print([(start // SR, tom(samples[start:start + args.segundos * SR]))
           for start in range(0, len(samples), args.segundos * SR)])


if __name__ == "__main__":
    main()
