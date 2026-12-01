"""Provas em PDF (Fase 5.3, ADR 0030): extrator, revisão e importação. Só roda com requirements-dev.txt instalado."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
try:
    from PIL import Image, ImageDraw

    from conferir_revisao import diferencas, gravar, inteira, palavras, perdas, sinais
    from importar_prova_pdf import aparar_bordas, sem_faixa_clara, texto_plano
    from importar_prova_revisada import preparar
    from revisao_prova import decisao_valida, gravar_decisao
except ImportError:  # pypdfium2 e Pillow não estão no instalador nem na CI
    texto_plano = None

QUESTAO = {
    "numero": 6, "idioma": "", "contexto": "Texto.\n\n![Tabela](/imagens/006-1.png)", "introducao": "A autora",
    "alternativas": [{"letra": x, "texto": f"opção {x}"} for x in "ABCDE"], "prints": ["006-print-1.png"],
    "prefixo": "![De próprio punho](/imagens/006co-print-1.png)", "prefixo_figuras": ["006co-print-1.png"],
    "avisos": [],
}


@unittest.skipUnless(texto_plano, "precisa de requirements-dev.txt")
class Extrator(unittest.TestCase):
    def test_descricao_do_print_nao_fecha_a_imagem(self):
        md = "Veja **a tabela**.\n\n![Ano · Total (mil)](/imagens/x.png)\n\nAlternativa A: [2]"
        self.assertEqual(texto_plano(md), "Veja a tabela. Figura: Ano · Total mil. Alternativa A: 2")

    def test_fio_na_borda_sai_do_print(self):
        tinta = Image.new("L", (200, 100), 0)
        d = ImageDraw.Draw(tinta)
        d.rectangle((10, 10, 150, 90), fill=255)  # o conteúdo
        d.line((190, 0, 190, 99), fill=255, width=2)  # o separador das colunas, depois de um vão
        self.assertEqual(aparar_bordas(tinta), (10, 10, 151, 91))

    def test_conteudo_na_borda_fica(self):
        tinta = Image.new("L", (200, 100), 0)
        ImageDraw.Draw(tinta).rectangle((10, 10, 199, 90), fill=255)
        self.assertEqual(aparar_bordas(tinta), (10, 10, 200, 91))


    def test_faixa_clara_da_margem_sai_e_conteudo_fica(self):
        img = Image.new("RGB", (300, 100), "white")
        d = ImageDraw.Draw(img)
        d.rectangle((0, 0, 29, 99), fill=(190, 230, 250))  # o enfeite claro encostado na borda
        d.rectangle((60, 20, 200, 30), fill=(30, 30, 30))  # o texto, depois de um vão
        limpa = sem_faixa_clara(img.copy())
        self.assertEqual(limpa.getpixel((10, 50)), (255, 255, 255))
        self.assertEqual(limpa.getpixel((100, 25)), (30, 30, 30))
        escuro = Image.new("RGB", (300, 100), "white")
        ImageDraw.Draw(escuro).rectangle((0, 0, 29, 99), fill=(30, 30, 30))  # algo escuro na borda não é enfeite
        self.assertEqual(sem_faixa_clara(escuro.copy()).getpixel((10, 50)), (30, 30, 30))


QUESTAO_CONF = {"prefixo": "", "contexto": "A árvore das folhas verdes cresce perto do rio.", "introducao": "Ela é",
                "alternativas": [{"letra": x, "texto": t} for x, t in zip("ABCDE", ["alta.", "baixa.", "larga.",
                                                                                   "fina.", "velha."])]}
@unittest.skipUnless(texto_plano, "precisa de requirements-dev.txt")
class Conferencia(unittest.TestCase):
    """A segunda opinião sobre a revisão (conferir_revisao.py): o texto aprovado contra outra leitura do caderno."""

    def achados(self, **mudanca):
        caderno = "".join(palavras("QUESTÃO 12 " + inteira(QUESTAO_CONF) + " QUESTÃO 13 Outra questão"))
        q = {**QUESTAO_CONF, **mudanca}
        trechos = [q["contexto"], q["introducao"]] + [a["texto"] for a in q["alternativas"]]
        return diferencas(trechos, caderno) + perdas(inteira(q), caderno)

    def test_texto_fiel_passa(self):
        self.assertEqual(self.achados(), [])

    def test_erros_de_extracao_sao_pegos(self):
        self.assertTrue(self.achados(contexto="A árvore da folhas verdes cresce perto do rio."))  # letra perdida
        self.assertTrue(self.achados(contexto="A árvore das verdes folhas cresce perto do rio."))  # ordem trocada
        self.assertTrue(self.achados(contexto="A árvore das folhas verdes perto do rio."))  # palavra perdida
        alts = [dict(a) for a in QUESTAO_CONF["alternativas"]]
        alts[4]["texto"] = "velh."  # no fim da questão
        self.assertTrue(self.achados(alternativas=alts))

    def test_sinais_sem_alarme_falso(self):
        q = {**QUESTAO_CONF, "contexto": "A escala é 1 : 200."}
        q["alternativas"] = [{"letra": x, "texto": t} for x, t in zip("ABCDE", ["f < g", "f > g", "f = g", "g", "f"])]
        self.assertEqual(sinais(q), [])
        q["alternativas"] = [{"letra": x, "texto": "d Q d R"} for x in "ABCDE"]
        self.assertTrue(sinais(q))

    def test_contestacao_guarda_desde_e_respeita_dispensa(self):
        with tempfile.TemporaryDirectory() as d:
            pasta = Path(d)
            primeira = gravar(pasta, {"6": ["falta “x”"], "7": ["alarme falso"]})["itens"]
            self.assertEqual(gravar(pasta, {"6": ["falta “x”"], "7": ["alarme falso"]})["itens"]["6"]["desde"],
                             primeira["6"]["desde"])  # rodar de novo não reabre
            c = json.loads((pasta / "contestacao.json").read_text(encoding="utf-8"))
            c["dispensadas"] = {"7": {"motivos": ["alarme falso"], "por que": "conferido"}}
            c["manuais"] = {"8": ["Conferência visual: figura cortada"]}
            (pasta / "contestacao.json").write_text(json.dumps(c), encoding="utf-8")
            self.assertEqual(sorted(gravar(pasta, {"6": ["falta “x”"], "7": ["alarme falso"]})["itens"]), ["6", "8"])
            # Motivo que some (a questão virou print) não reabre; motivo novo reabre
            self.assertEqual(gravar(pasta, {})["itens"]["8"]["desde"], gravar(pasta, {})["itens"]["8"]["desde"])
            c = json.loads((pasta / "contestacao.json").read_text(encoding="utf-8"))
            c["itens"]["8"]["desde"] = "2000-01-01T00:00:00"
            (pasta / "contestacao.json").write_text(json.dumps(c), encoding="utf-8")
            self.assertEqual(gravar(pasta, {})["itens"]["8"]["desde"], "2000-01-01T00:00:00")
            self.assertNotEqual(gravar(pasta, {"8": ["novo"]})["itens"]["8"]["desde"], "2000-01-01T00:00:00")

    def test_contestada_volta_a_ser_pendente_ate_nova_decisao(self):
        contestacao = {"itens": {"6": {"motivos": ["m"], "desde": "2026-11-30T10:00:00"}}}
        self.assertIsNone(decisao_valida({"6": {"decisao": "texto", "em": "2026-11-29T10:00:00"}}, contestacao, "6"))
        self.assertEqual(decisao_valida({"6": {"decisao": "print", "em": "2026-11-30T11:00:00"}}, contestacao, "6"),
                         "print")
        self.assertEqual(decisao_valida({"7": {"decisao": "texto", "em": "x"}}, contestacao, "7"), "texto")


@unittest.skipUnless(texto_plano, "precisa de requirements-dev.txt")
class RevisaoEImportacao(unittest.TestCase):
    def test_decisao_gravada_e_validada(self):
        with tempfile.TemporaryDirectory() as d:
            gravar_decisao(Path(d), {"chave": "6", "decisao": "print"})
            gravar_decisao(Path(d), {"chave": "1-ingles", "decisao": "texto"})
            revisao = json.loads((Path(d) / "revisao.json").read_text(encoding="utf-8"))
            self.assertEqual({k: v["decisao"] for k, v in revisao.items()}, {"6": "print", "1-ingles": "texto"})
            with self.assertRaises(ValueError):
                gravar_decisao(Path(d), {"chave": "6", "decisao": "apagar tudo"})

    def test_texto_leva_prefixo_e_troca_o_caminho_das_imagens(self):
        q, usadas = preparar(dict(QUESTAO), "texto", 2025)
        self.assertEqual(usadas, ["006co-print-1.png", "006-1.png"])
        self.assertIn("](/imagens/inep2025-006co-print-1.png)", q["contexto"])
        self.assertIn("](/imagens/inep2025-006-1.png)", q["contexto"])
        self.assertEqual(q["alternativas"][0]["texto"], "opção A")

    def test_texto_sem_as_cinco_alternativas_e_recusado(self):
        q = {**QUESTAO, "alternativas": QUESTAO["alternativas"][:2]}
        with self.assertRaises(ValueError):
            preparar(q, "texto", 2024)
        self.assertEqual(len(preparar(q, "print", 2024)[0]["alternativas"]), 5)
        fracao = {**QUESTAO, "avisos": ["fração, raiz ou traço desenhado no meio do texto: conferir com o original"]}
        self.assertEqual(preparar(fracao, "texto", 2024)[0]["alternativas"][0]["texto"], "opção A")  # quem decide é o revisor

    def test_print_usa_a_imagem_do_caderno_e_so_as_letras(self):
        q, usadas = preparar(dict(QUESTAO), "print", 2025)
        self.assertEqual(usadas, ["006co-print-1.png", "006-print-1.png"])  # a figura do texto não vai junto
        self.assertTrue(q["contexto"].startswith("![De próprio punho](/imagens/inep2025-006co-print-1.png)"))
        self.assertIn("Texto. Figura: Tabela. A autora Alternativa A: opção A", q["contexto"])  # descrição
        self.assertEqual(q["introducao"], "")
        self.assertEqual([a["texto"] for a in q["alternativas"]], [""] * 5)


if __name__ == "__main__":
    unittest.main()
