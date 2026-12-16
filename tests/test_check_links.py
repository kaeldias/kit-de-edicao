"""Testes do verificador de links. / Tests for the link checker."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECKER = Path(__file__).resolve().parents[1] / "tools" / "check_links.py"


def run_checker(files):
    with tempfile.TemporaryDirectory() as folder:
        for name, text in files.items():
            Path(folder, name).write_text(text, encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(CHECKER), folder],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )


class VerificadorDeLinks(unittest.TestCase):
    def test_espaco_codificado_no_nome_do_arquivo(self):
        result = run_checker({
            "Perfil de Sael.md": "# Perfil\n",
            "indice.md": "[perfil](Perfil%20de%20Sael.md)\n",
        })
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_ancora_com_acento_codificado(self):
        result = run_checker({
            "guia.md": "# Instalação\n\n[ir](#instala%C3%A7%C3%A3o)\n",
        })
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_arquivo_ausente_e_apontado(self):
        result = run_checker({"indice.md": "[falta](nao%20existe.md)\n"})
        self.assertEqual(result.returncode, 1)
        self.assertIn("nao%20existe.md", result.stdout)

    def test_ancora_ausente_e_apontada(self):
        result = run_checker({"guia.md": "# Uso\n\n[ir](#instalacao)\n"})
        self.assertEqual(result.returncode, 1)
        self.assertIn("#instalacao", result.stdout)


if __name__ == "__main__":
    unittest.main()
