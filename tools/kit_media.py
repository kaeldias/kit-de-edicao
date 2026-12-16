"""Consultas de mídia sem baixar arquivos; confira a licença na página original."""

import html
import os
import re
from urllib.parse import urlencode


def consultar(fonte, tipo, termo, get):
    if fonte == "openverse" and tipo in ("imagem", "audio"):
        categoria = "images" if tipo == "imagem" else "audio"
        args = urlencode(
            {
                "q": termo,
                "page_size": 10,
                "license": "cc0,pdm,by,by-sa",
                "mature": "false",
            }
        )
        dados = get(f"https://api.openverse.org/v1/{categoria}/?{args}")
        return [
            {
                "titulo": x.get("title"),
                "url": x.get("foreign_landing_url"),
                "autor": x.get("creator"),
                "licenca": x.get("license"),
                "licenca_url": x.get("license_url"),
            }
            for x in dados.get("results", [])
            if str(x.get("license", "")).lower() in ("cc0", "pdm", "by", "by-sa")
        ]
    if fonte == "commons" and tipo in ("imagem", "audio", "video"):
        ext = "bitmap" if tipo == "imagem" else tipo
        args = urlencode(
            {
                "action": "query",
                "format": "json",
                "generator": "search",
                "gsrsearch": f"{termo} filetype:{ext}",
                "gsrnamespace": 6,
                "gsrlimit": 10,
                "prop": "imageinfo",
                "iiprop": "url|extmetadata",
            }
        )
        dados = get("https://commons.wikimedia.org/w/api.php?" + args)
        saida = []
        for pagina in dados.get("query", {}).get("pages", {}).values():
            info = (pagina.get("imageinfo") or [{}])[0]
            meta = info.get("extmetadata", {})
            licenca = meta.get("LicenseShortName", {}).get("value", "")
            normal = licenca.lower().strip()
            if not re.fullmatch(
                r"(?:cc\s*(?:by(?:-sa)?|0)(?:\s*[0-9.]+)?|public domain|pdm)", normal
            ):
                continue
            autor = html.unescape(
                re.sub(r"<[^>]*>", "", meta.get("Artist", {}).get("value", ""))
            )
            saida.append(
                {
                    "titulo": pagina.get("title"),
                    "url": info.get("descriptionurl"),
                    "autor": autor,
                    "licenca": licenca,
                    "licenca_url": meta.get("LicenseUrl", {}).get("value"),
                }
            )
        return saida
    if fonte in ("pexels", "pixabay") and tipo == "video":
        nome = fonte.upper() + "_API_KEY"
        chave = os.environ.get(nome)
        if not chave:
            raise ValueError("sem chave local")
        if fonte == "pexels":
            dados = get(
                "https://api.pexels.com/videos/search?"
                + urlencode({"query": termo, "per_page": 10}),
                {"Authorization": chave},
            )
            return [
                {
                    "titulo": x.get("alt") or termo,
                    "url": x.get("url"),
                    "autor": x.get("user", {}).get("name"),
                    "licenca": "Pexels License",
                    "licenca_url": "https://www.pexels.com/license/",
                }
                for x in dados.get("videos", [])
            ]
        dados = get(
            "https://pixabay.com/api/videos/?"
            + urlencode({"key": chave, "q": termo, "per_page": 10})
        )
        return [
            {
                "titulo": x.get("tags"),
                "url": x.get("pageURL"),
                "autor": x.get("user"),
                "licenca": "Pixabay Content License",
                "licenca_url": "https://pixabay.com/service/license-summary/",
            }
            for x in dados.get("hits", [])
        ]
    raise ValueError("fonte ou tipo não suportado")
