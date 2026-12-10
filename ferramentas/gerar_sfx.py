"""Gera um pacote de efeitos sonoros sintetizados (sem direitos autorais de terceiros).
Uso: python gerar_sfx.py [pasta_saida]
"""
import argparse
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(7)
out = None





def t(d):
    return np.linspace(0, d, int(SR * d), endpoint=False)


def env(n, a=0.01, r=0.2, shape=2.0):
    x = np.ones(n)
    na, nr = int(SR * a), int(SR * r)
    if na:
        x[:na] = np.linspace(0, 1, na)
    if nr:
        x[-nr:] *= np.linspace(1, 0, nr) ** shape
    return x


def bp_sweep(noise, f0, f1, q=2.0, steps=60):
    """Filtro passa-banda varrendo de f0 a f1 (efeito 'whoosh')."""
    n = len(noise)
    y = np.zeros(n)
    seg = n // steps
    for i in range(steps):
        f = f0 * (f1 / f0) ** (i / (steps - 1))
        lo, hi = max(20, f / (1 + 1 / q)), min(SR / 2 - 100, f * (1 + 1 / q))
        sos = butter(2, [lo, hi], btype="band", fs=SR, output="sos")
        a, b = i * seg, n if i == steps - 1 else (i + 1) * seg
        pad = min(a, 2000)
        y[a:b] = sosfilt(sos, noise[a - pad:b])[pad:]
    return y


def save(name, x, stereo_pan=None):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    if stereo_pan is not None:
        l = x * np.clip(1 - stereo_pan, 0, 1)
        r = x * np.clip(1 + stereo_pan, 0, 1)
        x = np.stack([l, r], axis=1)
    wavfile.write(out / f"{name}.wav", SR, (x * 32767).astype(np.int16))
    print("ok", name)


def main():
    global out
    parser = argparse.ArgumentParser(description="Gera um pacote de efeitos sonoros sintetizados.")
    parser.add_argument("pasta_saida", nargs="?", type=Path,
                        default=Path(__file__).resolve().parent.parent / "sfx",
                        help="pasta nova para os arquivos WAV (padrão: sfx na raiz do kit)")
    out = parser.parse_args().pasta_saida
    if out.exists():
        raise SystemExit(f"Escolha uma pasta de saída que ainda não exista: {out}")
    out.mkdir(parents=True)

    # Whooshes / transicoes
    for name, d, f0, f1 in [("whoosh_rapido", 0.45, 300, 4000), ("whoosh_medio", 0.8, 200, 3000),
                            ("whoosh_longo", 1.4, 150, 2500), ("swoosh_descendo", 0.7, 4000, 300)]:
        n = rng.standard_normal(int(SR * d))
        y = bp_sweep(n, f0, f1) * np.sin(np.pi * np.linspace(0, 1, len(n))) ** 1.5
        pan = np.linspace(-0.8, 0.8, len(y))
        save(name, y, stereo_pan=pan)

    # Pop / bolha (legendas, aparecimento de texto)
    for name, f0, f1, d in [("pop", 900, 250, 0.09), ("pop_agudo", 1600, 500, 0.07), ("bolha", 300, 1200, 0.12)]:
        tt = t(d)
        f = f0 * (f1 / f0) ** (tt / d)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(tt), 0.002, d * 0.9, 3)
        save(name, y)

    # Click / tick (UI, contagem)
    tt = t(0.03)
    save("click", rng.standard_normal(len(tt)) * np.exp(-tt * 300) + np.sin(2 * np.pi * 3000 * tt) * np.exp(-tt * 200))

    # Impacto / boom grave
    tt = t(1.2)
    f = 120 * (35 / 120) ** (tt / 1.2)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 3.5)
    thump = sosfilt(butter(4, 300, fs=SR, output="sos"), rng.standard_normal(len(tt))) * np.exp(-tt * 25)
    save("impacto", boom + 0.6 * thump)

    # Riser (tensao antes de revelacao)
    d = 2.5
    tt = t(d)
    f = 200 * (2000 / 200) ** (tt / d)
    tone = sum(np.sin(2 * np.pi * np.cumsum(f * k) / SR) / k for k in (1, 2, 3))
    noise = bp_sweep(rng.standard_normal(len(tt)), 400, 8000, steps=40)
    save("riser", (0.6 * tone + 0.4 * noise / np.max(np.abs(noise))) * (tt / d) ** 2 * env(len(tt), 0, 0.03))

    # Ding / sino (acerto, destaque)
    tt = t(1.5)
    ding = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * dcy) for f, a, dcy in
               [(1318.5, 1, 3), (2637, 0.5, 5), (3955, 0.25, 8), (1975.5, 0.3, 4)])
    save("ding", ding * env(len(tt), 0.002, 0.05))

    # Glitch digital
    tt = t(0.35)
    sq = np.sign(np.sin(2 * np.pi * rng.choice([80, 160, 440, 880], len(tt) // 800 + 1).repeat(800)[:len(tt)] * tt))
    save("glitch", (sq * 0.5 + rng.standard_normal(len(tt)) * 0.5) * (rng.random(len(tt) // 1200 + 1).repeat(1200)[:len(tt)] > 0.35))

    # Typing (texto digitando)
    d = 1.5
    y = np.zeros(int(SR * d))
    for p in np.cumsum(rng.uniform(0.06, 0.14, 20)):
        i = int(p * SR)
        if i + 600 < len(y):
            y[i:i + 600] += rng.standard_normal(600) * np.exp(-np.arange(600) / 60)
    save("digitando", sosfilt(butter(2, [800, 6000], btype="band", fs=SR, output="sos"), y))

    # Camera / shutter (fotos)
    tt = t(0.25)
    n = rng.standard_normal(len(tt))
    sh = n * (np.exp(-tt * 60) + 0.7 * np.exp(-np.maximum(tt - 0.09, 0) * 70) * (tt > 0.09))
    save("camera_foto", sosfilt(butter(2, 1500, btype="high", fs=SR, output="sos"), sh))

    # Cash / moeda
    tt = t(0.6)
    save("moeda", sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 9) for f in (2093, 2637, 3136)) * env(len(tt), 0.001, 0.05)
         + np.concatenate([np.zeros(int(SR * 0.08)), sum(np.sin(2 * np.pi * f * tt[:-int(SR * 0.08)]) * np.exp(-tt[:-int(SR * 0.08)] * 9) for f in (2637, 3136, 4186))]))

    # Bass drop / sub
    tt = t(1.0)
    f = 80 * (30 / 80) ** (tt / 1.0)
    save("bass_drop", np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-tt * 2.5) * env(len(tt), 0.005, 0.1))

    print("\nPacote salvo em", out)


if __name__ == "__main__":
    main()
