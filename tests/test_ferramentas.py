"""Testes rápidos das funções que não dependem de FFmpeg.

Rode a partir da pasta do kit: python -m unittest discover -s tests -v
"""
import importlib.util
import shutil
import subprocess
import sys
import tempfile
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
verificar_entrega = carregar("verificar_entrega")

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


def medidas(**mudancas):
    """Medidas de um vídeo pronto para Reels; cada teste muda o que precisa."""
    info = {"largura": 1080, "altura": 1920, "rotacao": 0, "duracao": 30.0, "pix_fmt": "yuv420p",
            "codec_video": "h264", "tem_audio": True, "codec_audio": "aac", "lufs": -14.3, "pico": -1.6}
    info.update(mudancas)
    return info


class VerificarEntrega(unittest.TestCase):
    def estados(self, info, plataforma="reels", **opcoes):
        return {i["item"]: i["estado"] for i in verificar_entrega.conferir(info, plataforma, **opcoes)}

    def test_video_pronto_nao_tem_avisos(self):
        self.assertEqual(set(self.estados(medidas()).values()), {"ok"})

    def test_rotacao_do_celular_troca_largura_e_altura(self):
        estados = self.estados(medidas(largura=1920, altura=1080, rotacao=90))
        self.assertEqual(estados["rotação"], "aviso")
        self.assertEqual(estados["tamanho"], "ok")

    def test_rotacao_lida_do_side_data_e_das_tags(self):
        self.assertEqual(verificar_entrega.rotacao_de({"side_data_list": [{"rotation": -90}]}), 270)
        self.assertEqual(verificar_entrega.rotacao_de({"tags": {"rotate": "90"}}), 90)
        self.assertEqual(verificar_entrega.rotacao_de({}), 0)

    def test_proporcao_errada_e_erro(self):
        self.assertEqual(self.estados(medidas(largura=1920, altura=1080))["proporção"], "erro")
        self.assertEqual(self.estados(medidas(largura=1920, altura=1080), "youtube")["tamanho"], "ok")

    def test_tamanho_menor_na_mesma_proporcao_e_aviso(self):
        self.assertEqual(self.estados(medidas(largura=720, altura=1280))["tamanho"], "aviso")

    def test_limite_de_duracao_por_plataforma(self):
        self.assertEqual(self.estados(medidas(duracao=200.0))["duração"], "erro")
        self.assertEqual(self.estados(medidas(duracao=200.0), "tiktok")["duração"], "ok")
        self.assertEqual(self.estados(medidas(duracao=200.0), duracao_max=300)["duração"], "ok")
        self.assertEqual(self.estados(medidas(duracao=9000.0), "youtube")["duração"], "ok")

    def test_formato_de_cor(self):
        self.assertEqual(self.estados(medidas(pix_fmt="yuv422p10le"))["formato de cor"], "aviso")

    def test_volume_e_pico(self):
        self.assertEqual(self.estados(medidas(lufs=-20.0))["volume"], "aviso")
        self.assertEqual(self.estados(medidas(lufs=-12.5))["volume"], "ok")
        self.assertEqual(self.estados(medidas(pico=-0.2))["pico"], "aviso")

    def test_sem_volume_nao_confere_volume(self):
        estados = self.estados(medidas(lufs=None, pico=None))
        self.assertNotIn("volume", estados)
        self.assertNotIn("pico", estados)

    def test_sem_audio_e_aviso(self):
        self.assertEqual(self.estados(medidas(tem_audio=False))["áudio"], "aviso")

    def test_sem_video_e_erro(self):
        self.assertEqual(self.estados(medidas(largura=None, altura=None)), {"vídeo": "erro"})

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "precisa de FFmpeg")
    def test_mede_video_sintetico(self):
        with tempfile.TemporaryDirectory() as pasta:
            video = Path(pasta, "teste.mp4")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=size=1080x1920:rate=30:duration=1",
                            "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=1",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(video)], check=True)
            info = verificar_entrega.medir(video)
            self.assertEqual((info["largura"], info["altura"], info["pix_fmt"]), (1080, 1920, "yuv420p"))
            self.assertTrue(info["tem_audio"])
            self.assertLess(info["lufs"], 0)


if __name__ == "__main__":
    unittest.main()
