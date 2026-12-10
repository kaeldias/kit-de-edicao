"""Escolhe um codificador H.264 disponível, com fallback para libx264."""
import subprocess
from functools import lru_cache

OPCOES = [["-c:v", "h264_qsv", "-global_quality", "{q}", "-preset", "slow"],
          ["-c:v", "h264_nvenc", "-cq", "{q}", "-b:v", "0"],
          ["-c:v", "h264_amf", "-rc", "cqp", "-qp_i", "{q}", "-qp_p", "{q}"],
          ["-c:v", "h264_videotoolbox", "-b:v", "8M"],
          ["-c:v", "libx264", "-crf", "{q}"]]


@lru_cache(maxsize=None)
def _funciona(nome):
    # a lista de "-encoders" não prova que a placa existe: codifica alguns quadros de teste
    try:
        return subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "color=s=640x360:d=0.2", "-c:v", nome,
                               "-pix_fmt", "nv12", "-f", "null", "-"], capture_output=True, timeout=20).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def args(qualidade=20):
    for op in OPCOES:
        if op[1] == "libx264" or _funciona(op[1]):
            return [a.format(q=qualidade) for a in op]


if __name__ == "__main__":
    print(" ".join(args()))
