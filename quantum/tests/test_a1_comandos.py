import unittest
from unittest.mock import Mock, patch

import comandos
import main


class MemoriaEspia:
    def __init__(self):
        self.registros = []

    def carregar(self):
        return self.registros

    def adicionar(self, *args, **kwargs):
        self.registros.append((args, kwargs))

    def __len__(self):
        return len(self.registros)


class TestSugestaoComando(unittest.TestCase):
    def test_sugere_comandos_proximos(self):
        casos = {
            "wikipedea": "wikipedia",
            "wikipedea relatividade": "wikipedia",
            "artigo": "artigos",
            "statu": "status",
            "provedor": "provedores",
        }
        for entrada, esperado in casos.items():
            with self.subTest(entrada=entrada):
                self.assertEqual(comandos.sugerir_comando(entrada), esperado)

    def test_nao_sugere_frases_normais(self):
        for entrada in (
            "oi",
            "bom dia",
            "qual a capital do Brasil?",
            "o que é um fato",
            "Corrigiu tudo.",
            "corrigi isso",
        ):
            with self.subTest(entrada=entrada):
                self.assertIsNone(comandos.sugerir_comando(entrada))

    def test_nao_sugere_primeira_palavra_de_comando_exato(self):
        for entrada in (
            "wikipedia relatividade",
            "wikipédia relatividade",
            "status",
            "ajuda",
            "versao",
            "usar groq",
        ):
            with self.subTest(entrada=entrada):
                self.assertIsNone(comandos.sugerir_comando(entrada))

    def test_nao_sugere_entrada_com_mais_de_duas_palavras(self):
        self.assertIsNone(
            comandos.sugerir_comando("wikipedea relatividade agora")
        )

    def test_lista_da_ajuda_contem_descricoes_de_todos_os_comandos(self):
        texto = comandos.texto_ajuda()
        for comando, descricao in comandos.COMANDOS:
            with self.subTest(comando=comando):
                self.assertIn(f"{comando}: {descricao}", texto)
        self.assertIn("ajuda", {comando for comando, _ in comandos.COMANDOS})
        self.assertIn("versao", {comando for comando, _ in comandos.COMANDOS})


class TestIntegracaoComandosA1(unittest.TestCase):
    def executar_main(self, entradas, pedido_de_pesquisa_web=False):
        memoria = MemoriaEspia()
        engine = Mock()
        engine.provedor_atual = "local"
        engine.status.return_value = {
            "provedor": "Ollama",
            "modelo": "qwen3:0.6b",
            "ativo": True,
            "motivo": "Ok",
        }
        orquestrador = Mock()
        orquestrador.is_web_search_request.return_value = pedido_de_pesquisa_web
        # A extração é a real; a v1.20.1 mostra a consulta e pede s/n antes de enviar.
        from orchestrator import Orchestrator as OrquestradorReal
        orquestrador.extrair_consulta_pesquisa.side_effect = (
            OrquestradorReal.extrair_consulta_pesquisa
        )
        orquestrador.executar.return_value = {
            "success": False,
            "error": "Pesquisa simulada.",
        }

        with (
            patch.object(main, "Memory", return_value=memoria),
            patch.object(main, "AIEngine", return_value=engine),
            patch.object(
                main,
                "carregar_fatos",
                return_value={"usuario": {}, "quantum": {"nome": "QUANTUM"}},
            ),
            patch.object(main, "Orchestrator", return_value=orquestrador),
            patch.object(main, "servico_pesquisa_web", return_value="tavily") as servico,
            patch.object(main, "pesquisar_web") as pesquisar_web,
            patch.object(main, "consultar_fonte_cientifica") as fonte_cientifica,
            patch.object(main, "consultar_pagina") as ler_pagina,
            patch("builtins.input", side_effect=entradas),
            patch("builtins.print") as imprimir,
        ):
            main.main()

        saida = "\n".join(
            " ".join(str(arg) for arg in chamada.args)
            for chamada in imprimir.call_args_list
        )
        return (
            memoria, engine, orquestrador, saida, imprimir,
            servico, pesquisar_web, fonte_cientifica, ler_pagina,
        )

    def test_ajuda_e_versao_nao_chamam_modelo_nem_gravam_memoria(self):
        (
            memoria, engine, orquestrador, _, imprimir, _, _, _, _
        ) = self.executar_main(
            [
                "versao", "versão", "ajuda", "ajuda.", "Ajuda!",
                "versao!", "Versão.", "versao ", "sair",
            ]
        )

        versao = f"QUANTUM v{main.VERSAO}"
        chamadas_versao = [
            chamada for chamada in imprimir.call_args_list
            if chamada.args == (versao,)
        ]
        self.assertEqual(len(chamadas_versao), 5)
        self.assertIn(
            comandos.texto_ajuda(),
            "\n".join(" ".join(map(str, chamada.args)) for chamada in imprimir.call_args_list),
        )
        self.assertEqual(memoria.registros, [])
        engine.gerar_resposta.assert_not_called()
        engine.verificar_com_outra_nuvem.assert_not_called()
        orquestrador.executar.assert_not_called()

    def test_versao_aceita_maiusculas_e_ponto_final(self):
        _, _, orquestrador, saida, _, _, _, _, _ = self.executar_main(
            ["VERSÃO.", "sair"]
        )

        self.assertIn(f"QUANTUM v{main.VERSAO}", saida)
        orquestrador.executar.assert_not_called()

    def test_palpite_nao_executa_modelo_orquestrador_rede_ou_memoria(self):
        (
            memoria, engine, orquestrador, saida, _, servico,
            pesquisar_web, fonte_cientifica, ler_pagina,
        ) = self.executar_main(["wikipedea", "sair"])

        self.assertIn('Você quis dizer "wikipedia"?', saida)
        self.assertEqual(memoria.registros, [])
        engine.gerar_resposta.assert_not_called()
        engine.verificar_com_outra_nuvem.assert_not_called()
        orquestrador.executar.assert_not_called()
        orquestrador.is_web_search_request.assert_called_once_with("wikipedea")
        servico.assert_not_called()
        pesquisar_web.assert_not_called()
        fonte_cientifica.assert_not_called()
        ler_pagina.assert_not_called()

    def test_pesquise_relatividade_preserva_caminho_de_pesquisa_web(self):
        (
            _, _, orquestrador, saida, _, _, _, _, _
        ) = self.executar_main(
            ["Pesquise relatividade", "s", "sair"],
            pedido_de_pesquisa_web=True,
        )
        self.assertIn("→ Proposta: pesquisar relatividade", saida)

        self.assertNotIn("Você quis dizer", saida)
        # Depois do "s", o envio usa a consulta já mostrada na tela.
        orquestrador.executar.assert_called_once_with(
            "pesquisar relatividade",
            servico_pesquisa="tavily",
        )

    def test_wikipedia_com_termo_preserva_comando_cientifico(self):
        (
            _, _, orquestrador, saida, _, _, _, fonte_cientifica, _
        ) = self.executar_main(["wikipédia relatividade", "s", "sair"])

        self.assertNotIn("Você quis dizer", saida)
        # v1.20.2: pede s/n e mostra o termo exato; o comando chega normalizado.
        self.assertIn("→ Proposta: wikipedia relatividade", saida)
        fonte_cientifica.assert_called_once_with("wikipedia", "relatividade")
        orquestrador.is_web_search_request.assert_not_called()
        orquestrador.executar.assert_not_called()

    def test_linha_de_abertura_e_gerada_com_todos_os_comandos(self):
        _, _, _, _, imprimir, _, _, _, _ = self.executar_main(["sair"])
        linha_abertura = next(
            " ".join(str(arg) for arg in chamada.args)
            for chamada in imprimir.call_args_list
            if chamada.args and str(chamada.args[0]).startswith("Comandos: ")
        )

        for comando, _ in comandos.COMANDOS:
            with self.subTest(comando=comando):
                self.assertIn(comando, linha_abertura)


if __name__ == "__main__":
    unittest.main()
