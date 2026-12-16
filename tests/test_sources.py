"""Testes locais. Nenhuma chamada de rede."""

import sqlite3
import sys
import time
import unittest
from pathlib import Path
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from kit_sources import consulta


class Testes(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)

    def test_limite_remoto(self):
        def rede(url, headers):
            if "openlibrary" in url:
                raise HTTPError(url, 429, "limite", {"Retry-After": "90"}, None)
            return {
                "message": {"items": [{"title": ["Um livro"], "DOI": "10.1234/teste"}]}
            }

        r = consulta(self.db, "livro", "livro", get=rede)
        self.assertEqual(r["fonte"], "crossref")
        self.assertEqual(r["tentativas"][0][1], "HTTP 429")
        self.assertGreater(
            self.db.execute(
                "select proxima from uso where fonte='openlibrary'"
            ).fetchone()[0],
            time.time() + 85,
        )

    def test_cache(self):
        def rede(url, headers):
            return {"results": [dict(name="Belém", latitude=1, longitude=2, id=3)]}

        consulta(self.db, "lugar", "Belém", get=rede)
        self.assertTrue(consulta(self.db, "lugar", "Belém", True)["cache"])
        self.db.execute("update cache set hora=0")
        self.assertFalse(consulta(self.db, "lugar", "Belém", True)["resultados"])

    def test_cota(self):
        consulta(self.db, "livro", "teste", get=lambda *_: {"docs": []})
        self.db.execute("update uso set n=20,proxima=0")
        self.db.commit()
        r = consulta(self.db, "livro", "outro", get=lambda *_: self.fail())
        self.assertEqual(
            r["tentativas"],
            [[x, "limite diário local"] for x in ["openlibrary", "crossref"]],
        )

    def test_licencas(self):
        r = consulta(
            self.db,
            "audio",
            "chuva",
            get=lambda *_: {
                "results": [
                    dict(license=l, foreign_landing_url="https://example.org")
                    for l in ["by-nc", "by-nd", "by", "incerta"]
                ]
            },
        )
        self.assertEqual([x["licenca"] for x in r["resultados"]], ["by"])

    def test_falha(self):
        def falha(*args):
            raise TimeoutError("segredo")

        r = consulta(self.db, "imagem", "teste", get=falha)
        self.assertEqual(len(r["tentativas"]), 2)
        self.assertNotIn("segredo", str(r))
        self.assertFalse(r["resultados"])

    def test_doi_incorreto(self):
        r = consulta(
            self.db,
            "doi",
            "10.1234/a",
            get=lambda *_: {"message": {"DOI": "10.1234/b", "title": ["Outro"]}},
        )
        self.assertFalse(r["resultados"])

    def test_video_commons(self):
        def resposta(url, headers):
            info = dict(
                descriptionurl="https://example.org/file",
                extmetadata={
                    "LicenseShortName": {"value": "CC BY-SA 4.0"},
                    "Artist": {"value": "<b>Alex</b>"},
                },
            )
            return {"query": {"pages": {"1": {"title": "Rain", "imageinfo": [info]}}}}

        r = consulta(self.db, "video", "chuva", get=resposta)
        self.assertEqual(r["resultados"][0]["autor"], "Alex")
        self.assertEqual(r["fonte"], "commons")


if __name__ == "__main__":
    unittest.main()
