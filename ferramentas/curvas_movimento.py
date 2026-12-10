"""Motor de Curvas de Movimento (Speed Graph & Value Graph — Cubic-Bezier).

Inclui curvas Bézier para câmera, zoom e transições:
  - pico          : (0.85, 0.00, 0.15, 1.00) -> aceleração/frenagem agudas (~600%/s no pico)
  - pico_suave    : (0.65, 0.00, 0.35, 1.00) -> curva em sino suave para planos contínuos
  - arranque_tardio: (0.80, 0.00, 1.00, 1.00) -> antecipação lenta + arrancada explosiva
  - freio_longo   : (0.16, 1.00, 0.30, 1.00) -> lançamento rápido + frenagem sedosa longa
  - geo_all_day   : (0.83, 0.00, 0.17, 1.00) -> curva viral padrão After Effects (impacto + assento)
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

PRESETS: dict[str, tuple[float, float, float, float]] = {
    "pico": (0.85, 0.00, 0.15, 1.00),
    "pico_suave": (0.65, 0.00, 0.35, 1.00),
    "arranque_tardio": (0.80, 0.00, 1.00, 1.00),
    "freio_longo": (0.16, 1.00, 0.30, 1.00),
    "geo_all_day": (0.83, 0.00, 0.17, 1.00),
    "linear": (0.00, 0.00, 1.00, 1.00),
}


def _bezier_1d(u: float, p1: float, p2: float) -> float:
    inv = 1.0 - u
    return 3.0 * inv * inv * u * p1 + 3.0 * inv * u * u * p2 + u * u * u


def _bezier_1d_deriv(u: float, p1: float, p2: float) -> float:
    inv = 1.0 - u
    return 3.0 * inv * inv * p1 + 6.0 * inv * u * (p2 - p1) + 3.0 * u * u * (1.0 - p2)


def resolver_curva(curva: str | tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    if isinstance(curva, str):
        if curva not in PRESETS:
            raise ValueError(f"Curva desconhecida: {curva}. Opções: {list(PRESETS)}")
        return PRESETS[curva]
    if len(curva) != 4:
        raise ValueError("Curva deve ter 4 floats (x1, y1, x2, y2)")
    return tuple(float(v) for v in curva)  # type: ignore[return-value]


def avaliar(curva: str | tuple[float, float, float, float], t: float) -> float:
    """Avalia o valor normalizado [0..1] para tempo t in [0..1] via Newton-Raphson + bisseção."""
    t = max(0.0, min(1.0, float(t)))
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    x1, y1, x2, y2 = resolver_curva(curva)
    if (x1, y1, x2, y2) == (0.0, 0.0, 1.0, 1.0):
        return t

    lo, hi, u = 0.0, 1.0, t
    for _ in range(8):
        x = _bezier_1d(u, x1, x2) - t
        if abs(x) < 1e-6:
            return _bezier_1d(u, y1, y2)
        dx = _bezier_1d_deriv(u, x1, x2)
        if abs(dx) < 1e-6:
            break
        u_next = u - x / dx
        if lo < u_next < hi:
            u = u_next
        else:
            break
    for _ in range(18):
        x = _bezier_1d(u, x1, x2)
        if abs(x - t) < 1e-6:
            break
        if x < t:
            lo = u
        else:
            hi = u
        u = 0.5 * (lo + hi)
    return _bezier_1d(u, y1, y2)


def velocidade(curva: str | tuple[float, float, float, float], t: float, dt: float = 1e-3) -> float:
    """Derivada aproximada dy/dt (%/s relativo, 1.0 = velocidade linear média)."""
    t0 = max(0.0, t - dt)
    t1 = min(1.0, t + dt)
    if t1 <= t0:
        return 0.0
    return (avaliar(curva, t1) - avaliar(curva, t0)) / (t1 - t0)


def aplicar_zoom_pan_curva(
    frame_rgb: np.ndarray,
    progress: float,
    z0: float = 1.0,
    z1: float = 1.05,
    dx0: float = 0.0,
    dy0: float = 0.0,
    dx1: float = 0.0,
    dy1: float = 0.0,
    curva: str | tuple[float, float, float, float] = "freio_longo",
) -> np.ndarray:
    """Aplica zoom e pan subpixel suaves guiados pela curva Bézier sem aspecto linear ('duro').

    `dx` e `dy` são deslocamentos normalizados na largura/altura (-0.1..0.1).
    """
    e = avaliar(curva, progress)
    z = max(1.0, z0 + (z1 - z0) * e)
    dx = dx0 + (dx1 - dx0) * e
    dy = dy0 + (dy1 - dy0) * e
    if abs(z - 1.0) < 1e-4 and abs(dx) < 1e-4 and abs(dy) < 1e-4:
        return frame_rgb

    h, w = frame_rgb.shape[:2]
    crop_w = w / z
    crop_h = h / z
    cx = w * 0.5 + dx * w
    cy = h * 0.5 + dy * h
    x0 = max(0.0, min(w - crop_w, cx - crop_w * 0.5))
    y0 = max(0.0, min(h - crop_h, cy - crop_h * 0.5))
    img = Image.fromarray(frame_rgb)
    cropped = img.transform((w, h), Image.Transform.EXTENT, (x0, y0, x0 + crop_w, y0 + crop_h), Image.Resampling.BICUBIC)
    return np.asarray(cropped)


def exportar_remotion_ts() -> str:
    """Retorna helper TypeScript compatível com Remotion contendo todos os presets."""
    linhas = [
        "import {Easing} from 'remotion';",
        "",
        "export const CURVAS = {",
    ]
    for nome, (x1, y1, x2, y2) in PRESETS.items():
        linhas.append(f"  {nome}: Easing.bezier({x1}, {y1}, {x2}, {y2}),")
    linhas.append("} as const;")
    return "\n".join(linhas) + "\n"


def aplicar_acabamento_filme(
    video_in: str | Path,
    video_out: str | Path,
    cadencia: int | None = None,
    grao: int = 4,
    executar: bool = True,
) -> list[str]:
    """Aplica grão fílmico sutil e cadência opcional (ex.: 12 fps stop-motion ou 24 fps cinema) via FFmpeg."""
    filtros = []
    if cadencia:
        filtros.append(f"fps={int(cadencia)}")
    if grao > 0:
        filtros.append(f"noise=alls={int(grao)}:allf=t+u")
    vf = ",".join(filtros) if filtros else "null"
    cmd = [
        "ffmpeg", "-n", "-v", "error", "-i", str(video_in),
        "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(video_out),
    ]
    if executar:
        subprocess.run(cmd, check=True)
    return cmd


def juntar_com_jl_cut(
    clipe_a: str | Path,
    clipe_b: str | Path,
    saida: str | Path,
    sobreposicao_audio_s: float = 0.30,
    flash_transicao: bool = True,
    executar: bool = True,
    duracao_a: float | None = None,
) -> list[str]:
    """Une dois clipes com J/L-cut (crossfade curto de áudio) e transição flash opcional no corte visual.

    A duração do primeiro clipe é lida com ffprobe, salvo quando duracao_a é informada;
    com executar=False e duracao_a informado, nenhum arquivo é lido.
    """
    dur_aud = max(0.05, float(sobreposicao_audio_s))
    if duracao_a is None:
        if not Path(clipe_a).is_file():
            raise FileNotFoundError(f"Clipe não encontrado: {clipe_a}")
        r_a = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(clipe_a)],
            capture_output=True, text=True, check=True,
        )
        dur_a = float(r_a.stdout.strip())
    else:
        dur_a = float(duracao_a)
    t_corte = max(0.1, dur_a - (0.14 if flash_transicao else 0.0))
    if flash_transicao:
        vf_expr = (
            f"[0:v]setpts=PTS-STARTPTS[v0];[1:v]setpts=PTS-STARTPTS[v1];"
            f"[v0][v1]xfade=transition=fadewhite:duration=0.14:offset={t_corte:.3f}[v];"
            f"[0:a][1:a]acrossfade=d={dur_aud:.3f}:c1=tri:c2=tri[a]"
        )
    else:
        vf_expr = (
            f"[0:v]setpts=PTS-STARTPTS[v0];[1:v]setpts=PTS-STARTPTS[v1];"
            f"[v0][v1]concat=n=2:v=1:a=0[v];"
            f"[0:a][1:a]acrossfade=d={dur_aud:.3f}:c1=tri:c2=tri[a]"
        )
    cmd = [
        "ffmpeg", "-n", "-v", "error", "-i", str(clipe_a), "-i", str(clipe_b),
        "-filter_complex", vf_expr, "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(saida),
    ]
    if executar:
        subprocess.run(cmd, check=True)
    return cmd


if __name__ == "__main__":
    for nome in PRESETS:
        amostras = [round(avaliar(nome, x / 4.0), 3) for x in range(5)]
        pico = round(max(velocidade(nome, i / 100.0) for i in range(101)), 2)
        print(f"{nome:16s} -> valores={amostras} | pico_vel={pico}x")
