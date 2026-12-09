"""Escolhe H.264 Intel QSV, com fallback para libx264."""
import subprocess
from functools import lru_cache

OPCOES = [["-c:v", "h264_qsv", "-global_quality", "{q}", "-preset", "slow"],
          ["-c:v", "libx264", "-crf", "{q}"]]


@lru_cache(maxsize=None)
def _funciona(nome):
    # a lista de "-encoders" não prova que a placa existe: codifica alguns quadros de teste
    return subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "color=s=640x360:d=0.2", "-c:v", nome,
                           "-pix_fmt", "nv12", "-f", "null", "-"], capture_output=True).returncode == 0


def args(qualidade=20):
    for op in OPCOES:
        if op[1] == "libx264" or _funciona(op[1]):
            return [a.format(q=qualidade) for a in op]


if __name__ == "__main__":
    print(" ".join(args()))
