"""Transcreve áudio localmente com faster-whisper e registra tempos de palavras."""
import argparse
import json
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("saida", type=Path)
    parser.add_argument("--idioma", default="pt")
    parser.add_argument("--modelo", default="small")
    args = parser.parse_args()
    if not args.entrada.is_file():
        parser.error("Arquivo de entrada não encontrado.")
    if args.saida.exists():
        parser.error("Escolha uma saída que ainda não exista.")
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        parser.exit(1, "Instale a opção de transcrição: python -m pip install faster-whisper\n")
    model = WhisperModel(args.modelo, device="cpu", compute_type="int8")
    segmentos, _ = model.transcribe(str(args.entrada), language=args.idioma, word_timestamps=True, vad_filter=True)
    resultado = []
    for segmento in segmentos:
        resultado.append({
            "start": round(segmento.start, 2), "end": round(segmento.end, 2),
            "text": segmento.text.strip(),
            "words": [{"w": palavra.word.strip(), "s": round(palavra.start, 2), "e": round(palavra.end, 2)}
                      for palavra in segmento.words or []],
        })
        print(f"[{segmento.start:.2f}-{segmento.end:.2f}] {segmento.text.strip()}")
    with args.saida.open("x", encoding="utf-8") as arquivo:
        json.dump(resultado, arquivo, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
