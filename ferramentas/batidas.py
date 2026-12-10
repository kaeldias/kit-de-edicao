"""Estima batidas e ataques em música usando librosa e FFmpeg."""
import argparse
import json
import subprocess
from pathlib import Path

try:
    import librosa
except ImportError:
    raise SystemExit("Falta instalar librosa: python -m pip install librosa")
import numpy as np

SR = 22050


def analisar(path):
    audio = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-vn", "-f", "f32le",
                            "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    samples = np.frombuffer(audio, np.float32).copy()
    if samples.size == 0:
        raise ValueError("O arquivo não contém amostras de áudio.")
    bpm, frames = librosa.beat.beat_track(y=samples, sr=SR)
    beats = librosa.frames_to_time(frames, sr=SR)
    onsets = librosa.onset.onset_detect(y=samples, sr=SR, units="time")
    def rounded(values):
        return [round(float(value), 3) for value in values]
    return {"bpm": round(float(np.atleast_1d(bpm)[0]), 1), "batidas": rounded(beats),
            "compassos": rounded(beats[::4]), "ataques": rounded(onsets)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path)
    parser.add_argument("saida", nargs="?", type=Path, help="Novo arquivo JSON opcional")
    args = parser.parse_args()
    if args.saida and args.saida.exists():
        parser.error("escolha um arquivo de saída que ainda não exista")
    result = analisar(args.audio)
    if args.saida:
        with args.saida.open("x", encoding="utf-8") as output:
            json.dump(result, output, ensure_ascii=False, indent=2)
    print(f"{result['bpm']} bpm, {len(result['batidas'])} batidas, {len(result['ataques'])} ataques")


if __name__ == "__main__":
    main()
