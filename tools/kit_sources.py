"""Consultas públicas avulsas dos kits. Somente biblioteca padrão."""

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import time
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

ROTAS = dict(
    livro=["openlibrary", "crossref"],
    artigo=["crossref", "openalex"],
    doi=["crossref", "doi.org"],
    lugar=["geonames", "wikipedia"],
    audio=["openverse", "commons"],
    imagem=["openverse", "commons"],
    video=["commons", "pexels", "pixabay"],
)
PASTA = (
    Path(os.getenv("LOCALAPPDATA") or Path.home() / ".cache")
    / "creative-kits"
    / "apis-v1"
)
AVISO = {
    "lugar": "Coordenadas atuais. Confira o local histórico em um atlas histórico.",
    "livro": "Confira edição e página na obra.",
    "artigo": "Confira o texto integral e a página.",
    "doi": "Confirme o conteúdo na publicação.",
}


def ler(url, headers=None):
    req = Request(
        url,
        headers={
            "User-Agent": "CreativeKits/1.0 (public metadata lookup)",
            **(headers or {}),
        },
    )
    with urlopen(req, timeout=9) as r:
        return json.loads(r.read(3000000))


def nomes(lista):
    return ", ".join(
        " ".join(filter(None, [a.get("given"), a.get("family")])) or a.get("name", "")
        for a in lista
    )


def buscar(f, t, q, get):
    if t in ("audio", "imagem", "video"):
        from kit_media import consultar

        return [
            x
            for x in consultar(f, t, q, get)
            if (x.get("url") or "").startswith("https://")
        ]
    if f == "openlibrary":
        d = get(
            "https://openlibrary.org/search.json?"
            + urlencode(
                dict(q=q, limit=5, fields="key,title,author_name,first_publish_year")
            )
        )
        return [
            dict(
                titulo=x["title"],
                autor=", ".join(x.get("author_name", [])),
                ano_inicial=x.get("first_publish_year"),
                url="https://openlibrary.org" + x["key"],
            )
            for x in d["docs"]
        ]
    if f == "openalex":
        d = get(
            "https://api.openalex.org/works?"
            + urlencode({"search": q, "per_page": 5, "filter": "type:article"})
        )
        return [
            dict(
                titulo=x["title"],
                autor=", ".join(a["author"]["display_name"] for a in x["authorships"]),
                ano=x.get("publication_year"),
                url=x.get("doi") or x["id"],
            )
            for x in d["results"]
        ]
    if f in ("crossref", "doi.org"):
        if f == "doi.org":
            itens = [
                get(
                    "https://doi.org/" + quote(q),
                    {"Accept": "application/vnd.citationstyles.csl+json"},
                )
            ]
        elif t == "doi":
            itens = [get("https://api.crossref.org/works/" + quote(q))["message"]]
        else:
            filtro = "type:book" if t == "livro" else "type:journal-article"
            itens = get(
                "https://api.crossref.org/works?"
                + urlencode({"query.bibliographic": q, "filter": filtro, "rows": 5})
            )["message"]["items"]
        saida = []
        for x in itens:
            titulo = x.get("title")
            if (
                not titulo
                or not x.get("DOI")
                or (t == "doi" and x["DOI"].lower() != q.lower())
            ):
                continue
            saida.append(
                dict(
                    titulo=titulo[0] if isinstance(titulo, list) else titulo,
                    autor=nomes(x.get("author", [])),
                    ano=x.get("issued", {}).get("date-parts", [[None]])[0][0],
                    url="https://doi.org/" + quote(x["DOI"]),
                )
            )
        return saida
    if f == "geonames":
        d = get(
            "https://geocoding-api.open-meteo.com/v1/search?"
            + urlencode(dict(name=q, language="pt", count=5))
        )
        return [
            dict(
                titulo=x["name"],
                pais=x.get("country"),
                regiao=x.get("admin1"),
                lat=x["latitude"],
                lon=x["longitude"],
                url=f"https://www.geonames.org/{x['id']}/",
                credito="GeoNames via Open-Meteo",
            )
            for x in d.get("results", [])
        ]
    d = get(
        "https://pt.wikipedia.org/w/api.php?"
        + urlencode(
            dict(
                action="query",
                generator="search",
                gsrsearch=q,
                gsrlimit=8,
                prop="coordinates",
                format="json",
                formatversion=2,
            )
        )
    )
    return [
        dict(
            titulo=x["title"],
            lat=c["lat"],
            lon=c["lon"],
            url=f"https://pt.wikipedia.org/?curid={x['pageid']}",
            credito="Wikipédia em português",
        )
        for x in d.get("query", {}).get("pages", [])
        for c in x.get("coordinates", [])[:1]
    ]


def consulta(db, t, q, offline=False, get=ler):
    db.execute(
        "CREATE TABLE IF NOT EXISTS cache (id TEXT PRIMARY KEY, hora REAL, dados TEXT)"
    )
    db.execute(
        "CREATE TABLE IF NOT EXISTS uso (fonte TEXT PRIMARY KEY, dia TEXT, n INTEGER, proxima REAL)"
    )
    r = dict(
        tipo=t,
        tentativas=[],
        resultados=[],
        aviso=AVISO.get(
            t, "Verifique a licença e os créditos na página original antes da edição."
        ),
    )
    for f in ROTAS[t]:
        k = hashlib.sha256(json.dumps([f, t, q]).encode()).hexdigest()
        agora = time.time()
        linha = db.execute("SELECT hora,dados FROM cache WHERE id=?", (k,)).fetchone()
        if linha and agora - linha[0] < 86400:
            r.update(fonte=f, cache=True, resultados=json.loads(linha[1]))
            break
        if offline:
            r["tentativas"].append([f, "sem cache válido"])
            continue

        def limitado(url, headers=None):
            dia = time.strftime("%Y-%m-%d")
            with db:
                db.execute("BEGIN IMMEDIATE")
                anterior, n, proxima = db.execute(
                    "SELECT dia,n,proxima FROM uso WHERE fonte=?", (f,)
                ).fetchone() or ("", 0, 0)
                if anterior != dia:
                    n = 0
                if n >= 20:
                    raise ValueError("limite diário local")
                if proxima > time.time():
                    raise ValueError("intervalo de espera")
                db.execute(
                    "REPLACE INTO uso VALUES(?,?,?,?)", (f, dia, n + 1, time.time() + 2)
                )
            return get(url, headers)

        try:
            itens = buscar(f, t, q, limitado)[:5]
            if not itens:
                raise ValueError("sem resultados elegíveis")
        except HTTPError as exc:
            status = "HTTP " + str(exc.code)
            if exc.code in (429, 503):
                a = exc.headers.get("Retry-After", "") if exc.headers else ""
                try:
                    fim = (
                        time.time() + int(a)
                        if a.isdigit()
                        else parsedate_to_datetime(a).timestamp()
                    )
                except (ValueError, TypeError, OverflowError):
                    fim = time.time() + 3600
                with db:
                    db.execute(
                        "UPDATE uso SET proxima=max(proxima,?) WHERE fonte=?", (fim, f)
                    )
        except (
            OSError,
            ValueError,
            KeyError,
            IndexError,
            TypeError,
            AttributeError,
        ) as exc:
            status = (
                str(exc)
                if str(exc)
                in (
                    "sem resultados elegíveis",
                    "limite diário local",
                    "intervalo de espera",
                    "sem chave local",
                )
                else type(exc).__name__
            )
        else:
            with db:
                db.execute(
                    "REPLACE INTO cache VALUES(?,?,?)", (k, agora, json.dumps(itens))
                )
            r.update(fonte=f, cache=False, resultados=itens)
            break
        r["tentativas"].append([f, status])
    return r


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("tipo", choices=ROTAS)
    p.add_argument("termo", help="Somente termos públicos, sem dados pessoais")
    p.add_argument("--offline", action="store_true")
    a = p.parse_args()
    q = a.termo.strip()
    if not q or len(q) > 180 or any(c in q for c in "\r\n@"):
        p.error("Use uma consulta pública curta.")
    if a.tipo == "doi":
        q = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", q, flags=re.I)
        if not re.fullmatch(r"10\.\d{4,9}/[a-zA-Z0-9._;()/:+-]+", q):
            p.error("DOI inválido")
    PASTA.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(PASTA / "consultas.db")
    resultado = consulta(db, a.tipo, q, a.offline)
    db.close()
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    sys.exit(0 if resultado["resultados"] else 2)
