import unittest

from desconto import valor_com_desconto, valor_do_carrinho


class DescontoTest(unittest.TestCase):
    def test_abaixo_do_minimo_paga_cheio(self):
        self.assertEqual(valor_com_desconto(499.99), 499.99,
                         "abaixo de R$ 500 não tem desconto")

    def test_acima_do_minimo_ganha_cinco_por_cento(self):
        self.assertEqual(valor_com_desconto(800), 760.0,
                         "a partir de R$ 500 o carrinho ganha 5%")

    def test_exatamente_no_minimo_ganha_o_desconto(self):
        self.assertEqual(valor_com_desconto(500), 475.0,
                         "o carrinho de exatamente R$ 500 já ganha 5% (a regra diz a partir de)")

    def test_um_centavo_acima_do_minimo_ganha_o_desconto(self):
        self.assertEqual(valor_com_desconto(500.01), 475.01,
                         "R$ 500,01 também ganha 5%")

    def test_carrinho_que_soma_exatamente_o_minimo_ganha_o_desconto(self):
        itens = [(32.05, 7), (275.65, 1)]  # 7 x R$ 32,05 + R$ 275,65 = R$ 500,00
        self.assertEqual(valor_do_carrinho(itens), 475.0,
                         "o carrinho que soma R$ 500,00 ganha 5%, mesmo com a soma em ponto flutuante")

    def test_carrinho_com_centavos_abaixo_do_minimo_paga_cheio(self):
        self.assertEqual(valor_do_carrinho([(249.80, 2)]), 499.6,
                         "R$ 499,60 não arredonda para R$ 500 e paga cheio")

    def test_carrinho_soma_preco_vezes_quantidade(self):
        self.assertEqual(valor_do_carrinho([(100, 2), (50, 1)]), 250,
                         "o total é a soma de preço vezes quantidade")


if __name__ == "__main__":
    unittest.main()
