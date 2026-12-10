"""Inventaria a mídia em uma pasta usando FFprobe, sem modificar os originais."""
import argparse
import json
from pathlib import Path
import subprocess

EXTENSOES = {".mp4", ".mov", ".mkv", ".jpg", ".jpeg", ".png", ".m4a", ".mp3", ".wav", ".opus", ".ogg"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta", type=Path)
    args = parser.parse_args()
    if not args.pasta.is_dir():
        parser.error("A pasta informada não existe.")
    resultados = []
    for arquivo in sorted(args.pasta.iterdir()):
        if not arquivo.is_file() or arquivo.suffix.lower() not in EXTENSOES:
            continue
        processo = subprocess.run(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(arquivo)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        if processo.returncode:
            resultados.append({"arquivo": arquivo.name, "erro": processo.stderr.strip()})
            continue
        try:
            dados = json.loads(processo.stdout)
        except json.JSONDecodeError:
            resultados.append({"arquivo": arquivo.name, "erro": "ffprobe devolveu JSON inválido"})
            continue
        video = next((s for s in dados.get("streams", []) if s["codec_type"] == "video"), {})
        audio = next((s for s in dados.get("streams", []) if s["codec_type"] == "audio"), None)
        resultados.append({
            "arquivo": arquivo.name, "duracao": dados.get("format", {}).get("duration"),
            "largura": video.get("width"), "altura": video.get("height"),
            "rotacao": next((s["rotation"] for s in (video.get("side_data_list") or []) if "rotation" in s),
                            (video.get("tags") or {}).get("rotate", 0)),
            "fps": video.get("avg_frame_rate"), "audio": bool(audio),
            "codec_video": video.get("codec_name"), "transferencia": video.get("color_transfer"),
        })
    print(json.dumps(resultados, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
