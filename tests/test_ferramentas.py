"""Testes rápidos das funções que não dependem de FFmpeg.

Rode a partir da pasta do kit: python -m unittest discover -s tests -v
"""
import importlib.util
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def carregar(nome):
    caminho = RAIZ / "ferramentas" / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(nome, caminho)
    modulo = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(caminho.parent))
    try:
        spec.loader.exec_module(modulo)
    finally:
        sys.path.pop(0)
    return modulo


validar_srt = carregar("validar_srt")
gerar_srt = carregar("gerar_srt")
cortar_silencios = carregar("cortar_silencios")

SRT_OK = """1
00:00:00,000 --> 00:00:01,500
Primeira legenda

2
00:00:01,500 --> 00:00:03,000
Segunda legenda
"""


class ValidarSrt(unittest.TestCase):
    def test_arquivo_correto_nao_tem_erros(self):
        self.assertEqual(validar_srt.validar(SRT_OK), [])

    def test_quebras_de_linha_do_windows(self):
        self.assertEqual(validar_srt.validar(SRT_OK.replace("\n", "\r\n")), [])

    def test_arquivo_vazio(self):
        self.assertEqual(validar_srt.validar("   \n"), ["Arquivo vazio"])

    def test_indice_fora_de_ordem(self):
        erros = validar_srt.validar(SRT_OK.replace("2\n00:00:01", "3\n00:00:01"))
        self.assertIn("Bloco 2: índice sequencial ou texto ausente", erros)

    def test_termino_antes_do_inicio(self):
        texto = "1\n00:00:02,000 --> 00:00:01,000\nTexto\n"
        self.assertIn("Bloco 1: término deve ser posterior ao início", validar_srt.validar(texto))

    def test_sobreposicao(self):
        texto = SRT_OK.replace("00:00:01,500 --> 00:00:03,000", "00:00:01,000 --> 00:00:03,000")
        self.assertIn("Bloco 2: sobreposição ou ordem incorreta", validar_srt.validar(texto))

    def test_segundos_fora_do_intervalo(self):
        texto = "1\n00:00:61,000 --> 00:01:02,000\nTexto\n"
        self.assertEqual(len(validar_srt.validar(texto)), 1)


class GerarSrt(unittest.TestCase):
    def test_formato_do_tempo(self):
        self.assertEqual(gerar_srt.tempo(0), "00:00:00,000")
        self.assertEqual(gerar_srt.tempo(3661.5), "01:01:01,500")

    def test_trecho_curto_fica_inteiro(self):
        self.assertEqual(gerar_srt.dividir(0, 2, "uma frase curta", 5), [(0, 2, "uma frase curta")])

    def test_divide_sem_perder_palavras_nem_tempo(self):
        texto = "um dois três quatro cinco seis sete"
        partes = gerar_srt.dividir(10, 17, texto, 3)
        self.assertEqual(len(partes), 3)
        self.assertEqual(" ".join(p[2] for p in partes), texto)
        self.assertEqual(partes[0][0], 10)
        self.assertEqual(partes[-1][1], 17)
        for anterior, seguinte in zip(partes, partes[1:]):
            self.assertAlmostEqual(anterior[1], seguinte[0])


class CortarSilencios(unittest.TestCase):
    def test_sem_silencio_mantem_tudo(self):
        self.assertEqual(cortar_silencios.intervalos_manter([], 10, 0.1), [(0.0, 10)])

    def test_remove_o_miolo_do_silencio_com_margem(self):
        manter = cortar_silencios.intervalos_manter([(2, 5)], 10, 0.5)
        self.assertEqual(manter, [(0.0, 2.5), (4.5, 10)])

    def test_silencio_menor_que_as_margens_fica(self):
        self.assertEqual(cortar_silencios.intervalos_manter([(2, 2.6)], 10, 0.5), [(0.0, 10)])

    def test_expressao_do_ffmpeg(self):
        self.assertEqual(cortar_silencios.expressao([(0, 1.5), (3, 4)]),
                         "between(t,0.000,1.500)+between(t,3.000,4.000)")


if __name__ == "__main__":
    unittest.main()
