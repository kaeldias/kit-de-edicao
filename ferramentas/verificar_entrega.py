"""Confere se um vídeo exportado está pronto para a plataforma de destino.

Mede tamanho, proporção, duração, rotação, formato de cor, codificação e volume
(LUFS integrado e pico real) e diz o que ajustar. Não altera o arquivo.
Os limites de cada plataforma mudam com o tempo: confira a página da plataforma
e use --duracao-max quando o limite for outro.
"""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess
import sys

# Limites conferidos em dezembro de 2026 nas páginas de ajuda das plataformas.
PLATAFORMAS = {
    "reels": {"nome": "Instagram Reels", "largura": 1080, "altura": 1920, "duracao_max": 180},
    "tiktok": {"nome": "TikTok", "largura": 1080, "altura": 1920, "duracao_max": 600},
    "shorts": {"nome": "YouTube Shorts", "largura": 1080, "altura": 1920, "duracao_max": 180},
    "youtube": {"nome": "YouTube", "largura": 1920, "altura": 1080, "duracao_max": None},
}

NORMALIZAR = "python ferramentas/normalizar_audio_2passos.py {arquivo} {novo}"


def rotacao_de(stream):
    """Lê a rotação gravada pelo celular, em graus (0, 90, 180 ou 270)."""
    for dado in stream.get("side_data_list") or []:
        if "rotation" in dado:
            return int(float(dado["rotation"])) % 360
    return int(float((stream.get("tags") or {}).get("rotate", 0))) % 360


def dimensoes_exibidas(largura, altura, rotacao):
    """Tamanho com que o vídeo aparece na tela, depois da rotação."""
    return (altura, largura) if rotacao % 180 == 90 else (largura, altura)


def proporcao(largura, altura):
    divisor = math.gcd(largura, altura) or 1
    return f"{largura // divisor}:{altura // divisor}"


def conferir(info, plataforma, *, lufs_alvo=-14.0, tolerancia=2.0, pico_max=-1.0, duracao_max=None,
             arquivo="video.mp4"):
    """Compara as medidas do vídeo com a plataforma e devolve a lista de itens conferidos.

    Cada item tem item, estado (ok, aviso ou erro), detalhe e, quando há o que fazer, resolver.
    """
    alvo = PLATAFORMAS[plataforma]
    limite = duracao_max if duracao_max is not None else alvo["duracao_max"]
    itens = []
    origem = Path(arquivo)
    normalizar = NORMALIZAR.format(arquivo=origem.as_posix(),
                                   novo=origem.with_name(origem.stem + "-normalizado.mp4").as_posix())

    def anotar(item, estado, detalhe, resolver=""):
        itens.append({"item": item, "estado": estado, "detalhe": detalhe, "resolver": resolver})

    if not info.get("largura") or not info.get("altura"):
        anotar("vídeo", "erro", "o arquivo não tem imagem de vídeo", "exporte de novo com a faixa de vídeo")
        return itens

    rotacao = info.get("rotacao", 0)
    largura, altura = dimensoes_exibidas(info["largura"], info["altura"], rotacao)
    if rotacao % 180 == 90:
        anotar("rotação", "aviso",
               f"o vídeo está gravado deitado ({info['largura']}x{info['altura']}) com marca de {rotacao}°",
               "exporte de novo pelo editor ou recodifique com FFmpeg, que aplica a rotação na imagem")
    elif rotacao:
        anotar("rotação", "aviso", f"marca de rotação de {rotacao}°", "confira se a imagem aparece de pé")
    else:
        anotar("rotação", "ok", "sem marca de rotação")

    esperado = (alvo["largura"], alvo["altura"])
    if abs(largura / altura - esperado[0] / esperado[1]) > 0.01:
        anotar("proporção", "erro",
               f"{largura}x{altura} ({proporcao(largura, altura)}), esperado {proporcao(*esperado)}",
               f"exporte em {esperado[0]}x{esperado[1]}")
    elif (largura, altura) == esperado:
        anotar("tamanho", "ok", f"{largura}x{altura}")
    elif largura < esperado[0]:
        anotar("tamanho", "aviso", f"{largura}x{altura}, menor que {esperado[0]}x{esperado[1]}",
               f"a plataforma aceita, mas a imagem perde nitidez; exporte em {esperado[0]}x{esperado[1]}")
    else:
        anotar("tamanho", "aviso", f"{largura}x{altura}, maior que {esperado[0]}x{esperado[1]}",
               f"a plataforma reduz o vídeo; exportar em {esperado[0]}x{esperado[1]} deixa o arquivo menor")

    duracao = info.get("duracao")
    if duracao is None:
        anotar("duração", "aviso", "não foi possível ler a duração", "abra o arquivo em um player e confira")
    elif limite is not None and duracao > limite:
        anotar("duração", "erro", f"{duracao:.1f} s, acima do limite de {limite:g} s",
               f"corte para até {limite:g} s ou use --duracao-max se o limite da sua conta for outro")
    else:
        texto = f"{duracao:.1f} s" + (f" (limite {limite:g} s)" if limite is not None else "")
        anotar("duração", "ok", texto)

    formato = info.get("pix_fmt") or "desconhecido"
    if formato in {"yuv420p", "yuvj420p"}:
        anotar("formato de cor", "ok", formato)
    else:
        anotar("formato de cor", "aviso", f"{formato}; celulares e plataformas esperam yuv420p",
               "exporte com yuv420p (no FFmpeg: -pix_fmt yuv420p)")

    codec = info.get("codec_video") or "desconhecido"
    if codec == "h264":
        anotar("codificação do vídeo", "ok", "H.264")
    elif codec == "hevc":
        anotar("codificação do vídeo", "aviso", "H.265 (HEVC); nem todo app de envio aceita",
               "se o envio falhar, exporte em H.264")
    else:
        anotar("codificação do vídeo", "erro", f"{codec}; as plataformas pedem H.264 ou H.265",
               "exporte em H.264 (MP4)")

    if not info.get("tem_audio"):
        anotar("áudio", "aviso", "o vídeo não tem faixa de áudio", "confira se o silêncio é intencional")
        return itens
    if info.get("codec_audio") == "aac":
        anotar("áudio", "ok", "AAC")
    else:
        anotar("áudio", "aviso", f"{info.get('codec_audio')}; o mais aceito é AAC",
               "exporte o áudio em AAC")

    lufs, pico = info.get("lufs"), info.get("pico")
    if lufs is None and pico is None:
        return itens  # volume não medido (--sem-volume)
    if lufs is None or not math.isfinite(lufs):
        anotar("volume", "aviso", "não foi possível medir; o áudio pode estar em silêncio", "escute o vídeo")
    elif abs(lufs - lufs_alvo) <= tolerancia:
        anotar("volume", "ok", f"{lufs:.1f} LUFS (alvo {lufs_alvo:g} ±{tolerancia:g})")
    else:
        sentido = "baixo" if lufs < lufs_alvo else "alto"
        anotar("volume", "aviso", f"{lufs:.1f} LUFS, {sentido} para o alvo {lufs_alvo:g} ±{tolerancia:g}",
               normalizar)
    if pico is not None and math.isfinite(pico):
        if pico <= pico_max:
            anotar("pico", "ok", f"{pico:.1f} dBTP (máximo {pico_max:g})")
        else:
            anotar("pico", "aviso", f"{pico:.1f} dBTP, acima de {pico_max:g}; pode distorcer depois da compressão",
                   normalizar)
    return itens


def rodar(comando):
    try:
        return subprocess.run(comando, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        raise RuntimeError(f"{comando[0]} não encontrado. Rode python tools/diagnostico.py para ver como instalar.")


def medir(caminho, volume=True):
    """Lê as medidas do arquivo com FFprobe e, se pedido, o volume com FFmpeg."""
    sonda = rodar(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(caminho)])
    if sonda.returncode:
        raise RuntimeError(f"FFprobe não conseguiu ler o arquivo: {sonda.stderr.strip()[-300:]}")
    dados = json.loads(sonda.stdout or "{}")
    streams = dados.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"
                  and not (s.get("disposition") or {}).get("attached_pic")), {})
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duracao = dados.get("format", {}).get("duration") or video.get("duration")
    info = {
        "largura": video.get("width"), "altura": video.get("height"),
        "rotacao": rotacao_de(video) if video else 0,
        "duracao": float(duracao) if duracao not in (None, "N/A") else None,
        "pix_fmt": video.get("pix_fmt"), "codec_video": video.get("codec_name"),
        "tem_audio": audio is not None, "codec_audio": (audio or {}).get("codec_name"),
        "lufs": None, "pico": None,
    }
    if volume and audio is not None:
        log = rodar(["ffmpeg", "-hide_banner", "-nostats", "-i", str(caminho), "-map", "0:a:0", "-vn",
                     "-af", "loudnorm=print_format=json", "-f", "null", "-"]).stderr
        blocos = re.findall(r'\{\s*"input_i".*?\}', log, re.S)
        if blocos:
            medida = json.loads(blocos[-1])
            info["lufs"], info["pico"] = float(medida["input_i"]), float(medida["input_tp"])
        else:
            info["lufs"] = float("nan")
    return info


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("video", type=Path, help="vídeo exportado (por exemplo, MP4)")
    parser.add_argument("--plataforma", choices=sorted(PLATAFORMAS), default="reels",
                        help="destino: reels, tiktok e shorts esperam 1080x1920; youtube, 1920x1080 (padrão: reels)")
    parser.add_argument("--duracao-max", type=float, help="limite de duração em segundos, no lugar do da plataforma")
    parser.add_argument("--lufs", type=float, default=-14.0, help="volume alvo em LUFS (padrão: -14)")
    parser.add_argument("--tolerancia", type=float, default=2.0, help="margem aceita em LU (padrão: 2)")
    parser.add_argument("--pico", type=float, default=-1.0, help="pico real máximo em dBTP (padrão: -1)")
    parser.add_argument("--sem-volume", action="store_true", help="pula a medição de volume, que lê o áudio inteiro")
    parser.add_argument("--json", action="store_true", help="imprime o resultado em JSON")
    parser.add_argument("--estrito", action="store_true", help="também sai com erro quando há avisos")
    args = parser.parse_args(argv)
    if not args.video.is_file():
        parser.error(f"Arquivo de vídeo não encontrado: {args.video}")
    if args.duracao_max is not None and args.duracao_max <= 0:
        parser.error("--duracao-max deve ser positivo")

    try:
        info = medir(args.video, volume=not args.sem_volume)
    except RuntimeError as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 2
    itens = conferir(info, args.plataforma, lufs_alvo=args.lufs, tolerancia=args.tolerancia,
                     pico_max=args.pico, duracao_max=args.duracao_max, arquivo=str(args.video))
    erros = sum(i["estado"] == "erro" for i in itens)
    avisos = sum(i["estado"] == "aviso" for i in itens)

    if args.json:
        medidas = {k: (None if isinstance(v, float) and not math.isfinite(v) else v) for k, v in info.items()}
        print(json.dumps({"plataforma": args.plataforma, "medidas": medidas, "itens": itens,
                          "erros": erros, "avisos": avisos}, ensure_ascii=False, indent=2, default=str))
    else:
        alvo = PLATAFORMAS[args.plataforma]
        limite = args.duracao_max if args.duracao_max is not None else alvo["duracao_max"]
        print(f"Plataforma: {alvo['nome']} ({alvo['largura']}x{alvo['altura']}"
              + (f", até {limite:g} s)" if limite else ")"))
        for i in itens:
            linha = f"[{i['estado']}] {i['item']}: {i['detalhe']}"
            print(linha + (f". Resolva: {i['resolver']}" if i["resolver"] else ""))
        if args.sem_volume:
            print("Volume não medido (--sem-volume).")
        print(f"Resultado: {erros} erro(s), {avisos} aviso(s). Assista ao vídeo inteiro antes de publicar.")
    return 1 if erros or (args.estrito and avisos) else 0


if __name__ == "__main__":
    sys.exit(main())
