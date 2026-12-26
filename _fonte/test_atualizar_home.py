"""Regressão da chamada editorial da vitrine, sem rede."""
import unittest
from html.parser import HTMLParser
from atualizar_home import card, editorial_summary

class VitrineTest(unittest.TestCase):
    def test_resumo_nao_e_credito(self):
        self.assertEqual(editorial_summary("Imagem de catálogo © Fabricante", "Compare dois vernizes."),
                         "Compare dois vernizes.")
        self.assertEqual(editorial_summary("Créditos e origem da imagem", "Conheça os tipos de encaixe."),
                         "Conheça os tipos de encaixe.")
        self.assertLessEqual(len(editorial_summary("Aprenda " * 100)), 250)

    def test_cartao_separa_chamada_e_atribuicao(self):
        a = {"path": "artigo-exemplo.html", "image": "media/exemplo.webp",
             "alt": "Tampo de madeira", "width": 1200, "height": 800,
             "title": "Madeiras & encaixes", "section": "Madeiras",
             "summary": "Compare dureza e estabilidade.",
             "credit": 'Foto: <a href="https://example.org">Autor</a>'}
        s = card(a)
        self.assertIn('<p class="ini-card-resumo">Compare dureza e estabilidade.</p>', s)
        self.assertIn('Madeiras &amp; encaixes', s)
        self.assertIn('data-sf-home="card"', s)
        self.assertIn('</a><details class="ini-card-credit">', s)
        self.assertIn('aria-label="Créditos da imagem"', s)
        self.assertNotIn('Foto:', s.split('</a><details')[0])
        self.assertIn('Foto:', s.split('<details')[1])

if __name__ == "__main__":
    unittest.main()
