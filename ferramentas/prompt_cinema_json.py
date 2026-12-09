"""Gerador de prompts estruturados (JSON + texto) segundo o Guia dos 7 Vídeos de Claymation/Stop-Motion.

Gera:
- Ficha de 3 vistas do personagem (`ficha_personagem_3vistas`)
- Ficha de escala objeto-na-mao (`ficha_escala_objeto`)
- Ficha comparativa de alturas (`ficha_alturas`)
- Bloco de imagem-ancora (`bloco_ancora`)
- Prompt estruturado de video em JSON com as 3 travas obrigatorias (`prompt_video_json`)
"""
from __future__ import annotations

import argparse
import json

TRAVAS_OBRIGATORIAS = (
    "Keep character facial consistency, no character redesign, no facial feature changes. "
    "Ensure handmade tactile miniature stop-motion clay and fabric texture throughout, "
    "subtle matte surface imperfections, natural micro-lighting, non-plastic CGI. "
    "No music, no background soundtrack, no gibberish speech."
)


def ficha_personagem_3vistas(nome: str, descricao: str, estilo_base: str = "tactile stop-motion miniature clay and wool felt") -> dict:
    prompt = (
        f"Clean 3-view character turnaround sheet of {nome}: front view, 3/4 view, and back view "
        f"side by side on neutral studio gray backdrop. {descricao}. "
        f"Style: {estilo_base}, matte hand-crafted surfaces, soft even studio key light, no text labels."
    )
    return {"tipo": "character_sheet_3views", "personagem": nome, "prompt": prompt}


def ficha_escala_objeto(personagem: str, objeto: str, proporcao: str) -> dict:
    prompt = (
        f"Full scale reference shot of {personagem} holding {objeto} in hand ({proporcao}). "
        f"Match exact character sheet design and natural human-to-prop scale ratio, neutral studio lighting, "
        f"so future video shots preserve realistic prop size without oversized distortion."
    )
    return {"tipo": "prop_scale_sheet", "personagem": personagem, "objeto": objeto, "prompt": prompt}


def ficha_alturas(lista_personagens: list[str]) -> dict:
    nomes = ", ".join(lista_personagens)
    prompt = (
        f"Full-body side-by-side height lineup chart showing: {nomes}, standing barefoot/in boots on a flat level line. "
        f"Consistent tactile miniature style, clear head-to-toe height differences, neutral backdrop."
    )
    return {"tipo": "height_lineup", "personagens": lista_personagens, "prompt": prompt}


def bloco_ancora(cena: str, personagens: list[str], ambiente: str, enquadramento: str, luz: str) -> dict:
    prompt = (
        f"Anchor still keyframe for {cena}. Subjects: {', '.join(personagens)}. "
        f"Setting: {ambiente}. Framing: {enquadramento}. Lighting: {luz}. "
        f"Storytelling composition before animation, shallow miniature depth of field, matte tactile materials."
    )
    return {"tipo": "anchor_blocking", "cena": cena, "prompt": prompt}


def prompt_video_json(
    cena_id: str,
    acao: str,
    camera: str,
    duracao_s: int = 4,
    personagens: list[str] | None = None,
    trava_estilo: bool = True,
    fps_tactil: str = "natural weighted motion, 12fps subtle stop-motion cadence",
) -> dict:
    dados = {
        "scene_id": cena_id,
        "duration_seconds": duracao_s,
        "characters": personagens or [],
        "camera_direction": camera,
        "action": acao,
        "cadence": fps_tactil,
        "audio_note": "No music, no random voice; crisp subtle physical foley only.",
    }
    if trava_estilo:
        dados["locks"] = TRAVAS_OBRIGATORIAS
    texto = (
        f"[{cena_id} | {duracao_s}s] Camera: {camera}. Action: {acao}. "
        f"Motion: {fps_tactil}."
        + (f" {TRAVAS_OBRIGATORIAS}" if trava_estilo else "")
    )
    return {"json": dados, "prompt_texto": texto}


def main() -> None:
    p = argparse.ArgumentParser(description="Gerador JSON/Texto para Claymation & Stop-Motion")
    p.add_argument("--teste", action="store_true", help="Roda exemplo de verificacao e imprime JSON")
    args = p.parse_args()
    if args.teste:
        exemplo = {
            "ficha": ficha_personagem_3vistas("Lina", "A fictional young gardener wearing a green apron"),
            "escala": ficha_escala_objeto("Lina", "a small watering can", "fits comfortably in one hand"),
            "video": prompt_video_json("garden_scene", "A gardener carefully waters a plant", "A slow camera move follows the watering can", 4, ["Lina"]),
        }
        print(json.dumps(exemplo, ensure_ascii=False, indent=2))
    else:
        p.print_help()


if __name__ == "__main__":
    main()
