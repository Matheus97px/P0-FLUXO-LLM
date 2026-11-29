import os
import unittest
from unittest.mock import patch
from main import (
    carregar_configuracao,
    capturar_entrada,
    preparar_solicitacao,
    tratar_resposta,
)


class TestFluxoOrganizador(unittest.TestCase):
    def test_preparar_solicitacao_contem_texto(self):
        prompt = preparar_solicitacao("Entregar atividade sexta-feira")
        self.assertIn("Entregar atividade sexta-feira", prompt)
        self.assertIn("Prioridade", prompt)

    def test_tratar_resposta_valida(self):
        resultado = tratar_resposta("  - Tarefa: Estudar Python  \n")
        self.assertEqual(resultado, "- Tarefa: Estudar Python")

    def test_tratar_resposta_vazia_lanca_erro(self):
        with self.assertRaises(RuntimeError):
            tratar_resposta("   ")

    @patch("builtins.input", return_value="   ")
    def test_capturar_entrada_vazia_lanca_erro(self, _mock_input):
        with self.assertRaises(ValueError):
            capturar_entrada()

    @patch("main.load_dotenv")
    @patch.dict(os.environ, {"GEMINI_API_KEY": ""}, clear=True)
    def test_carregar_configuracao_sem_chave_lanca_erro(self, _mock_dotenv):
        with self.assertRaises(ValueError):
            carregar_configuracao()


if __name__ == "__main__":
    unittest.main()