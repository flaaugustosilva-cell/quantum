"""Testes da tarefa A2 — frase normal vira proposta de comando.

Escada por risco (observação -> proposta -> execução autorizada):
- Nível 1: Leitura local, sem rede e sem custo ('sistema', 'status', 'provedores',
  'fatos', 'buscar experiencia'). Roda automaticamente após registrar a proposta.
- Nível 2: Sai da máquina ('wikipedia', 'artigos', 'ler', 'pesquisar'). Propõe o
  comando pronto, diz para onde a consulta vai e pede confirmação (s/n).
  'ler' continua passando pelo portão de autorização.
- Trava de segurança: só o que o usuário digita vira proposta; textos externos ou
  do modelo nunca disparam comandos; frases ambíguas não viram proposta.
"""

import contextlib
import io
import json
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import main
from tests import abrir_nucleo
from tests.sentinela_ambiente import com_chave
import experiencias
from ai_engine import AIEngine
from autorizacao import FRASE_CONFIRMACAO
from proposta_comando import PropostaComando, identificar_proposta


class _RespostaJinaFalsa:
    def __init__(self, conteudo, status=200):
        self.status_code = status
        self._corpo = json.dumps({"data": {"content": conteudo}}).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def iter_bytes(self, chunk_size=None):
        yield self._corpo


class TestIdentificarPropostaUnitario(unittest.TestCase):
    """Testes unitários das regras determinísticas de identificar_proposta."""

    def test_proposta_sistema_nivel_1(self):
        casos = [
            "como está o PC?",
            "como está o computador?",
            "como está a máquina?",
            "como está o sistema?",
            "como tá o pc?",
            "como tá o computador?",
            "como está a RAM?",
            "como está a CPU?",
            "como está o uso de memória?",
            "como está a memória do PC?",
            "estado do PC",
            "estado do computador",
            "estado do sistema",
            "ver o sistema",
            "mostrar o sistema",
            "ver estado do sistema",
            "status do pc",
            "informações do sistema",
            "uso de CPU",
            "uso de memória",
        ]
        for frase in casos:
            with self.subTest(frase=frase):
                p = identificar_proposta(frase)
                self.assertIsNotNone(p, f"Esperava proposta para: {frase}")
                self.assertEqual(p.comando, "sistema")
                self.assertEqual(p.nivel, 1)
                self.assertEqual(p.comando_completo, "sistema")
                self.assertEqual(p.argumento, "")

    def test_proposta_status_nivel_1(self):
        casos = [
            "qual o status?",
            "como está o status?",
            "qual o status atual?",
            "qual é o status?",
            "ver status",
            "mostrar status",
            "qual provedor está ativo?",
            "qual o provedor atual?",
            "qual provedor estamos usando?",
            "provedor ativo",
            "qual modelo está ativo?",
            "qual o modelo atual?",
            "qual modelo você está usando?",
            "modelo ativo",
        ]
        for frase in casos:
            with self.subTest(frase=frase):
                p = identificar_proposta(frase)
                self.assertIsNotNone(p, f"Esperava proposta para: {frase}")
                self.assertEqual(p.comando, "status")
                self.assertEqual(p.nivel, 1)
                self.assertEqual(p.comando_completo, "status")

    def test_proposta_provedores_nivel_1(self):
        casos = [
            "quais provedores?",
            "quais os provedores?",
            "quais são os provedores?",
            "quais provedores disponíveis?",
            "quais provedores estão disponíveis?",
            "listar provedores",
            "mostrar provedores",
            "ver provedores",
            "lista de provedores",
            "quais modelos de nuvem posso usar?",
        ]
        for frase in casos:
            with self.subTest(frase=frase):
                p = identificar_proposta(frase)
                self.assertIsNotNone(p, f"Esperava proposta para: {frase}")
                self.assertEqual(p.comando, "provedores")
                self.assertEqual(p.nivel, 1)
                self.assertEqual(p.comando_completo, "provedores")

    def test_proposta_fatos_nivel_1(self):
        casos = [
            "quais fatos?",
            "quais fatos você salvou?",
            "quais são os fatos salvos?",
            "quais fatos estão salvos?",
            "o que está salvo nos fatos?",
            "o que você tem salvo nos fatos?",
            "ver fatos",
            "mostrar fatos",
            "listar fatos",
            "fatos salvos",
        ]
        for frase in casos:
            with self.subTest(frase=frase):
                p = identificar_proposta(frase)
                self.assertIsNotNone(p, f"Esperava proposta para: {frase}")
                self.assertEqual(p.comando, "fatos")
                self.assertEqual(p.nivel, 1)
                self.assertEqual(p.comando_completo, "fatos")

    def test_proposta_buscar_experiencia_nivel_1(self):
        casos = [
            ("buscar experiências sobre gravidade", "gravidade"),
            ("procurar nas experiências sobre física", "física"),
            ("pesquisar experiência óptica", "óptica"),
            ("buscar experiência sobre mecânica quântica", "mecânica quântica"),
            ("procurar experiências com relatividade", "relatividade"),
            ("pesquise nas experiências sobre bateria", "bateria"),
        ]
        for frase, termo_esperado in casos:
            with self.subTest(frase=frase):
                p = identificar_proposta(frase)
                self.assertIsNotNone(p, f"Esperava proposta para: {frase}")
                self.assertEqual(p.comando, "buscar experiencia")
                self.assertEqual(p.nivel, 1)
                self.assertEqual(p.argumento, termo_esperado)
                self.assertEqual(
                    p.comando_completo, f"buscar experiencia {termo_esperado}"
                )

    def test_proposta_wikipedia_nivel_2(self):
        casos = [
            ("o que a wikipédia diz sobre buracos negros?", "buracos negros"),
            ("o que diz a wikipedia sobre Albert Einstein?", "Albert Einstein"),
            ("o que a wikipedia fala sobre fotossíntese?", "fotossíntese"),
            ("pesquise na wikipédia sobre relatividade", "relatividade"),
            ("procure na wikipedia sobre mecânica quântica", "mecânica quântica"),
            ("consulte a wikipédia sobre Marte", "Marte"),
            ("veja na wikipédia sobre gravidade", "gravidade"),
            ("artigo da wikipédia sobre quarks", "quarks"),
            ("  ...o que a wikipédia diz sobre Zé", "Zé"),
        ]
        for frase, termo_esperado in casos:
            with self.subTest(frase=frase):
                p = identificar_proposta(frase)
                self.assertIsNotNone(p, f"Esperava proposta para: {frase}")
                self.assertEqual(p.comando, "wikipedia")
                self.assertEqual(p.nivel, 2)
                self.assertEqual(p.destino, "Wikipédia")
                self.assertEqual(p.argumento, termo_esperado)
                self.assertEqual(p.comando_completo, f"wikipedia {termo_esperado}")

    def test_proposta_artigos_nivel_2(self):
        casos = [
            ("procure artigos sobre fusão nuclear", "fusão nuclear"),
            ("pesquise artigos científicos sobre RNA", "RNA"),
            ("buscar artigos sobre gravitação", "gravitação"),
            ("encontre artigos sobre supercondutores", "supercondutores"),
            ("artigos científicos sobre grafeno", "grafeno"),
            ("artigos sobre buracos negros", "buracos negros"),
        ]
        for frase, termo_esperado in casos:
            with self.subTest(frase=frase):
                p = identificar_proposta(frase)
                self.assertIsNotNone(p, f"Esperava proposta para: {frase}")
                self.assertEqual(p.comando, "artigos")
                self.assertEqual(p.nivel, 2)
                self.assertEqual(p.destino, "OpenAlex")
                self.assertEqual(p.argumento, termo_esperado)
                self.assertEqual(p.comando_completo, f"artigos {termo_esperado}")

    def test_proposta_ler_nivel_2(self):
        casos = [
            ("leia a página https://exemplo.org/doc", "https://exemplo.org/doc"),
            ("leia o link https://exemplo.org/artigo", "https://exemplo.org/artigo"),
            ("acesse o link https://exemplo.org/texto", "https://exemplo.org/texto"),
            ("ler a página https://exemplo.org/pagina", "https://exemplo.org/pagina"),
        ]
        for frase, link_esperado in casos:
            with self.subTest(frase=frase):
                p = identificar_proposta(frase)
                self.assertIsNotNone(p, f"Esperava proposta para: {frase}")
                self.assertEqual(p.comando, "ler")
                self.assertEqual(p.nivel, 2)
                self.assertEqual(p.destino, "Jina Reader")
                self.assertEqual(p.argumento, link_esperado)
                self.assertEqual(p.comando_completo, f"ler {link_esperado}")

    def test_proposta_pesquisar_nivel_2(self):
        casos = [
            ("procure na internet sobre computação quântica", "computação quântica"),
            ("pesquise na web sobre ondas gravitacionais", "ondas gravitacionais"),
            ("buscar na internet sobre buracos de minhoca", "buracos de minhoca"),
        ]
        for frase, consulta_esperada in casos:
            with self.subTest(frase=frase):
                p = identificar_proposta(frase, servico_pesquisa="Tavily")
                self.assertIsNotNone(p, f"Esperava proposta para: {frase}")
                self.assertEqual(p.comando, "pesquisar")
                self.assertEqual(p.nivel, 2)
                self.assertEqual(p.destino, "Tavily")
                self.assertEqual(p.argumento, consulta_esperada)
                self.assertEqual(
                    p.comando_completo, f"pesquisar {consulta_esperada}"
                )

    def test_frases_que_nao_devem_virar_proposta_retornam_none(self):
        casos_negativos = [
            "o que é um sistema termodinâmico?",
            "como funciona a CPU?",
            "como funciona o sistema respiratório?",
            "como está o sistema solar?",
            "o que é a memória RAM?",
            "fato ou boato: a Terra é redonda?",
            "o que significa status quo?",
            "qual o status do paciente?",
            "qual a diferença entre artigo e tese?",
            "o que são artigos científicos?",
            "a Wikipédia é confiável?",
            "como ler artigos científicos?",
            "como está?",
            "quais?",
            "ver",
            "status",
            "sistema",
            "fatos",
            "qual provedor de internet é o mais rápido?",
            "meu nome é Ana",
            "qual é meu nome?",
            "o que você sabe sobre mim?",
            "",
            "   ",
        ]
        for frase in casos_negativos:
            with self.subTest(frase=frase):
                self.assertIsNone(
                    identificar_proposta(frase),
                    f"Frase não deveria virar proposta: {frase}",
                )

    def test_entradas_invalidas_retornam_none(self):
        for invalido in (None, 123, [], {}, True):
            with self.subTest(invalido=invalido):
                self.assertIsNone(identificar_proposta(invalido))


class BaseIntegracaoA2(unittest.TestCase):
    """Configuração para testar a integração do laço do chat com propostas."""

    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        antes = os.getcwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(self.pasta.name)

        # Cria fatos básicos
        os.makedirs(os.path.dirname(main.FACTS_FILE), exist_ok=True)
        with open(main.FACTS_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "usuario": {"nome": "Flavio"},
                "quantum": {"nome": "QUANTUM"},
            }, f, ensure_ascii=False)

    def abrir_nucleo(self, respostas=()):
        canal = main.CanalColetor(respostas)
        nucleo = abrir_nucleo(canal)
        return nucleo, canal


class TestIntegracaoPropostaNivel1(BaseIntegracaoA2):
    """Nível 1: Leitura local executa automaticamente após registrar a proposta."""

    def test_como_esta_o_pc_executa_sistema_direto(self):
        nucleo, canal = self.abrir_nucleo()
        with (
            patch.object(main, "mostrar_estado_sistema") as mock_sistema,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("como está o PC?")
            self.assertTrue(resultado)
            mock_sistema.assert_called_once_with(nucleo.portao)
            mock_modelo.assert_not_called()

        texto = canal.texto()
        self.assertIn("→ Proposta: sistema", texto)
        self.assertEqual(canal.perguntas, [])

    def test_qual_o_status_executa_status_direto(self):
        nucleo, canal = self.abrir_nucleo()
        with (
            patch.object(main, "mostrar_status") as mock_status,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("qual o status atual?")
            self.assertTrue(resultado)
            mock_status.assert_called_once_with(nucleo.engine, ultimo_percurso=None)
            mock_modelo.assert_not_called()

        texto = canal.texto()
        self.assertIn("→ Proposta: status", texto)
        self.assertEqual(canal.perguntas, [])

    def test_quais_provedores_executa_provedores_direto(self):
        nucleo, canal = self.abrir_nucleo()
        with (
            patch.object(main, "mostrar_provedores") as mock_prov,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("quais são os provedores disponíveis?")
            self.assertTrue(resultado)
            mock_prov.assert_called_once_with(nucleo.engine)
            mock_modelo.assert_not_called()

        texto = canal.texto()
        self.assertIn("→ Proposta: provedores", texto)
        self.assertEqual(canal.perguntas, [])

    def test_quais_fatos_executa_fatos_direto(self):
        nucleo, canal = self.abrir_nucleo()
        with (
            patch.object(main, "mostrar_fatos") as mock_fatos,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("quais fatos você salvou?")
            self.assertTrue(resultado)
            mock_fatos.assert_called_once()
            mock_modelo.assert_not_called()

        texto = canal.texto()
        self.assertIn("→ Proposta: fatos", texto)
        self.assertEqual(canal.perguntas, [])

    def test_buscar_experiencia_executa_busca_direta(self):
        nucleo, canal = self.abrir_nucleo()
        with (
            patch("experiencias.buscar_experiencias", return_value=[]) as mock_busca,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("buscar experiências sobre óptica")
            self.assertTrue(resultado)
            mock_busca.assert_called_once_with("óptica")
            mock_modelo.assert_not_called()

        texto = canal.texto()
        self.assertIn("→ Proposta: buscar experiencia óptica", texto)
        self.assertIn("Nenhuma experiência encontrada.", texto)
        self.assertEqual(canal.perguntas, [])

    def test_pesquise_experiencias_nao_chama_web_searcher(self):
        nucleo, canal = self.abrir_nucleo()
        with (
            patch.object(nucleo, "_executar_pesquisa_web") as mock_pesq,
            patch("experiencias.buscar_experiencias", return_value=[]) as mock_busca,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("pesquise nas experiências sobre bateria")
            self.assertTrue(resultado)
            mock_pesq.assert_not_called()
            mock_busca.assert_called_once_with("bateria")
            mock_modelo.assert_not_called()

        texto = canal.texto()
        self.assertIn("→ Proposta: buscar experiencia bateria", texto)
        self.assertIn("Nenhuma experiência encontrada.", texto)
        self.assertEqual(canal.perguntas, [])



class TestIntegracaoPropostaNivel2(BaseIntegracaoA2):
    """Nível 2: Sai da máquina -> propõe comando, destino e pede confirmação s/n."""

    def test_wikipedia_aprovada_executa_consulta(self):
        nucleo, canal = self.abrir_nucleo(respostas=["s"])
        with (
            patch.object(nucleo, "_executar_fonte_cientifica") as mock_fonte,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("o que a wikipédia diz sobre buracos negros?")
            self.assertTrue(resultado)
            mock_fonte.assert_called_once_with("wikipedia", "buracos negros")
            mock_modelo.assert_not_called()

        texto = canal.texto()
        self.assertIn("→ Proposta: wikipedia buracos negros", texto)
        self.assertIn("A consulta será enviada à Wikipédia.", texto)
        self.assertEqual(canal.perguntas, ["Executar? (s/n): "])

    def test_wikipedia_recusada_nao_executa_nada(self):
        nucleo, canal = self.abrir_nucleo(respostas=["n"])
        with (
            patch.object(nucleo, "_executar_fonte_cientifica") as mock_fonte,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("o que a wikipédia diz sobre buracos negros?")
            self.assertTrue(resultado)
            mock_fonte.assert_not_called()
            mock_modelo.assert_not_called()

        texto = canal.texto()
        self.assertIn("→ Proposta: wikipedia buracos negros", texto)
        self.assertIn("Operação cancelada.", texto)
        self.assertEqual(canal.perguntas, ["Executar? (s/n): "])

    def test_artigos_aprovado_com_sim_executa_consulta(self):
        nucleo, canal = self.abrir_nucleo(respostas=["sim"])
        with (
            patch.object(nucleo, "_executar_fonte_cientifica") as mock_fonte,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("procure artigos sobre fusão nuclear")
            self.assertTrue(resultado)
            mock_fonte.assert_called_once_with("artigos", "fusão nuclear")
            mock_modelo.assert_not_called()

        texto = canal.texto()
        self.assertIn("→ Proposta: artigos fusão nuclear", texto)
        self.assertIn("A consulta será enviada ao OpenAlex.", texto)
        self.assertEqual(canal.perguntas, ["Executar? (s/n): "])

    def test_artigos_recusado_cancela_sem_enviar_rede(self):
        nucleo, canal = self.abrir_nucleo(respostas=["não"])
        with (
            patch.object(nucleo, "_executar_fonte_cientifica") as mock_fonte,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("procure artigos sobre fusão nuclear")
            self.assertTrue(resultado)
            mock_fonte.assert_not_called()
            mock_modelo.assert_not_called()

        texto = canal.texto()
        self.assertIn("→ Proposta: artigos fusão nuclear", texto)
        self.assertIn("Operação cancelada.", texto)

    def test_ler_recusado_nao_aciona_nem_o_portao(self):
        nucleo, canal = self.abrir_nucleo(respostas=["n"])
        with (
            patch.object(nucleo, "_executar_leitura_pagina") as mock_ler,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("leia a página https://exemplo.org/texto")
            self.assertTrue(resultado)
            mock_ler.assert_not_called()
            mock_modelo.assert_not_called()

        texto = canal.texto()
        self.assertIn("→ Proposta: ler https://exemplo.org/texto", texto)
        self.assertIn("A consulta será enviada à Jina Reader.", texto)
        self.assertIn("Operação cancelada.", texto)

    def test_ler_aprovado_chama_leitura_que_segue_ao_portao(self):
        nucleo, canal = self.abrir_nucleo(respostas=["s"])
        with (
            patch.object(nucleo, "_executar_leitura_pagina") as mock_ler,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("leia a página https://exemplo.org/texto")
            self.assertTrue(resultado)
            mock_ler.assert_called_once_with("https://exemplo.org/texto")
            mock_modelo.assert_not_called()

    # 02.0: o teste simula a chave da Tavily (sem ela nada sairia e não há s/n).
    @com_chave("TAVILY_API_KEY")
    def test_pesquisar_na_internet_aprovado_executa_pesquisa(self):
        nucleo, canal = self.abrir_nucleo(respostas=["s"])
        with (
            patch.object(nucleo, "_executar_pesquisa_web") as mock_pesq,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("buscar na internet sobre relatividade")
            self.assertTrue(resultado)
            # v1.20.1: o envio usa o serviço já anunciado no s/n (None = sem chave no teste).
            mock_pesq.assert_called_once()
            self.assertEqual(mock_pesq.call_args.args[0], "pesquisar relatividade")
            mock_modelo.assert_not_called()

        texto = canal.texto()
        self.assertIn("→ Proposta: pesquisar relatividade", texto)
        self.assertEqual(canal.perguntas, ["Executar? (s/n): "])

    @com_chave("TAVILY_API_KEY")
    def test_pesquisar_na_internet_recusado_cancela(self):
        nucleo, canal = self.abrir_nucleo(respostas=["n"])
        with (
            patch.object(nucleo, "_executar_pesquisa_web") as mock_pesq,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("buscar na internet sobre relatividade")
            self.assertTrue(resultado)
            mock_pesq.assert_not_called()
            mock_modelo.assert_not_called()

        texto = canal.texto()
        self.assertIn("Operação cancelada.", texto)

    def test_eof_durante_confirmacao_cancela_com_seguranca(self):
        # Sem resposta combinada no coletor -> levanta EOFError
        nucleo, canal = self.abrir_nucleo(respostas=[])
        with patch.object(nucleo, "_executar_fonte_cientifica") as mock_fonte:
            resultado = nucleo.processar("o que a wikipédia diz sobre buracos negros?")
            self.assertTrue(resultado)
            mock_fonte.assert_not_called()

        texto = canal.texto()
        self.assertIn("Operação cancelada.", texto)

    def test_ctrl_c_durante_confirmacao_cancela_com_seguranca(self):
        canal = main.CanalColetor()
        canal.perguntar = Mock(side_effect=KeyboardInterrupt)
        nucleo = abrir_nucleo(canal)
        with patch.object(nucleo, "_executar_fonte_cientifica") as mock_fonte:
            resultado = nucleo.processar("o que a wikipédia diz sobre buracos negros?")
            self.assertTrue(resultado)
            mock_fonte.assert_not_called()

        texto = canal.texto()
        self.assertIn("Operação cancelada.", texto)

    def test_wikipedia_com_pesquise_pede_confirmacao_e_nao_chama_web_searcher(self):
        nucleo, canal = self.abrir_nucleo(respostas=["s"])
        with (
            patch.object(nucleo, "_executar_fonte_cientifica") as mock_fonte,
            patch.object(nucleo, "_executar_pesquisa_web") as mock_pesq,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("pesquise na wikipédia sobre supercondutores")
            self.assertTrue(resultado)
            mock_pesq.assert_not_called()
            mock_fonte.assert_called_once_with("wikipedia", "supercondutores")
            mock_modelo.assert_not_called()

        self.assertIn("Executar? (s/n): ", canal.perguntas)
        self.assertIn("→ Proposta: wikipedia supercondutores", canal.texto())

    def test_artigos_com_pesquise_pede_confirmacao_e_nao_chama_web_searcher(self):
        nucleo, canal = self.abrir_nucleo(respostas=["s"])
        with (
            patch.object(nucleo, "_executar_fonte_cientifica") as mock_fonte,
            patch.object(nucleo, "_executar_pesquisa_web") as mock_pesq,
            patch.object(nucleo.engine, "gerar_resposta") as mock_modelo,
        ):
            resultado = nucleo.processar("pesquise artigos sobre grafeno")
            self.assertTrue(resultado)
            mock_pesq.assert_not_called()
            mock_fonte.assert_called_once_with("artigos", "grafeno")
            mock_modelo.assert_not_called()

        self.assertIn("Executar? (s/n): ", canal.perguntas)
        self.assertIn("→ Proposta: artigos grafeno", canal.texto())

    def test_argumento_com_pontuacao_no_comeco_processa_corretamente(self):
        nucleo, canal = self.abrir_nucleo(respostas=["s"])
        with patch.object(nucleo, "_executar_fonte_cientifica") as mock_fonte:
            resultado = nucleo.processar("  ...o que a wikipédia diz sobre Zé")
            self.assertTrue(resultado)
            mock_fonte.assert_called_once_with("wikipedia", "Zé")

        self.assertIn("→ Proposta: wikipedia Zé", canal.texto())

    def test_ler_via_a2_recusado_se_frase_portao_estiver_errada(self):
        # Usuário aceita a proposta ('s'), mas erra a frase do portão ('sim')
        nucleo, canal = self.abrir_nucleo(respostas=["s", "sim"])
        with (
            patch("leitor_paginas.httpx.stream") as mock_stream,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            resultado = nucleo.processar("leia a página https://exemplo.org/texto")
            self.assertTrue(resultado)
            mock_stream.assert_not_called()

        texto = canal.texto()
        self.assertIn("→ Proposta: ler https://exemplo.org/texto", texto)
        self.assertIn("O Flavio não autorizou.", texto)

    def test_ler_via_a2_executa_uma_vez_com_frase_portao_correta(self):
        # Usuário aceita a proposta ('s') e digita a frase exata de confirmação reforçada
        nucleo, canal = self.abrir_nucleo(respostas=["s", FRASE_CONFIRMACAO])
        with (
            patch(
                "leitor_paginas.httpx.stream",
                return_value=_RespostaJinaFalsa("Conteúdo lido com sucesso."),
            ) as mock_stream,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            resultado = nucleo.processar("leia a página https://exemplo.org/texto")
            self.assertTrue(resultado)
            mock_stream.assert_called_once()

        texto = canal.texto()
        self.assertIn("→ Proposta: ler https://exemplo.org/texto", texto)
        self.assertIn("Conteúdo da página (Jina Reader", texto)
        self.assertIn("Conteúdo lido com sucesso.", texto)


class TestSegurancaOrigemDasPropostas(BaseIntegracaoA2):
    """Trava de segurança: propostas só nascem da entrada digitada pelo usuário."""

    def test_conteudo_externo_nao_dispara_proposta(self):
        # Simula resposta externa (de página ou de modelo) contendo texto de comando
        nucleo, canal = self.abrir_nucleo()
        pergunta = "me mostre exemplos de frases de comandos"
        resposta_modelo_com_comandos = (
            "Dica: digite 'como está o PC?' ou 'leia a página https://exemplo.org/artigo' para ver mais."
        )
        with (
            patch.object(nucleo.orquestrador, "executar") as mock_orq,
            patch.object(nucleo, "_executar_leitura_pagina") as mock_ler,
            patch.object(main, "mostrar_estado_sistema") as mock_sistema,
        ):
            mock_orq.return_value = {
                "success": True,
                "tool": "model",
                "answer": resposta_modelo_com_comandos,
                "error": None,
            }
            resultado = nucleo.processar(pergunta)
            self.assertTrue(resultado)
            mock_orq.assert_called_once()
            mock_ler.assert_not_called()
            mock_sistema.assert_not_called()

        texto = canal.texto()
        self.assertNotIn("→ Proposta:", texto)
        self.assertIn(resposta_modelo_com_comandos, texto)

    def test_pergunta_comum_segue_ao_modelo_sem_proposta(self):
        nucleo, canal = self.abrir_nucleo()
        with (
            patch.object(nucleo.orquestrador, "executar") as mock_orq,
            patch.object(main, "mostrar_estado_sistema") as mock_sistema,
        ):
            mock_orq.return_value = {
                "success": True,
                "tool": "model",
                "answer": "A CPU é a unidade central de processamento.",
                "error": None,
            }
            resultado = nucleo.processar("como funciona a CPU?")
            self.assertTrue(resultado)
            mock_sistema.assert_not_called()
            mock_orq.assert_called_once()

        texto = canal.texto()
        self.assertNotIn("→ Proposta:", texto)
        self.assertIn("QUANTUM: A CPU é a unidade central de processamento.", texto)


if __name__ == "__main__":
    unittest.main()
