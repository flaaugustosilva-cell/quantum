"""Frases do Flavio guardadas para o treino da TEIA: só ligado por ele, só no PC, sem dado pessoal."""

import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import main
import registro_erros_teia
import registro_pedidos as rp
from tests import abrir_nucleo

FATOS = {"usuario": {"nome": "Zenóbio Quimera"}, "quantum": {"nome": "QUANTUM"}}


class Base(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(pasta.name)
        self.arquivo = os.path.join("dados", "quantum_casos_pedidos.jsonl")


class TestRegistro(Base):
    def test_nasce_desligado_e_sem_arquivo(self):
        self.assertFalse(rp.esta_ligado())
        self.assertEqual(rp.pedidos(), [])
        self.assertFalse(os.path.exists(self.arquivo))

    def test_liga_guarda_desliga_e_lembra(self):
        rp.ligar(True)
        self.assertTrue(rp.esta_ligado())
        self.assertEqual(rp.guardar("abre o mapa pra mim", "", FATOS), rp.GRAVADO)
        self.assertEqual(rp.guardar("busca artigos de ondas", "artigos", FATOS), rp.GRAVADO)
        self.assertTrue(rp.esta_ligado())
        rp.ligar(False)
        self.assertFalse(rp.esta_ligado())
        self.assertEqual(rp.pedidos(), ["abre o mapa pra mim", "busca artigos de ondas"])
        with open(self.arquivo, encoding="utf-8") as arquivo:
            primeiro, segundo = [r for r in map(json.loads, arquivo) if "texto" in r]
        self.assertEqual(set(primeiro), {"v", "quando", "origem", "texto"})
        self.assertEqual(segundo["entendido"], "artigos")
        self.assertRegex(primeiro["quando"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d[+-]\d\d:\d\d$")

    def test_frase_com_dado_pessoal_ou_segredo_fica_de_fora(self):
        rp.ligar(True)
        for frase in (
            "o Zenóbio pediu isso", "meu nome é Ana", "liga para 11 98765-4321",
            "meu cpf é 123.456.789-00", "a senha é abacaxi", "escreve para ana@exemplo.com",
            "usa gsk_abcdefgh123", "token: abc", "abre https://exemplo.com/a",
            "guarda isto a1b2c3d4e5f6g7h8i9", "faz um pix de vinte reais",
            "linha um\nlinha dois",
            "secret abc123def456", "Abacaxi2024", "abre a pasta \\\\servidor\\pasta",
            "criar nota lista do mercado: arroz e feijão para sábado",
            "chave de acesso: tucano", "chave do wifi: nuvem", "código de uso único 1234", "Código do banco 9911",
            "código por SMS 482913", "884213 é o código", "o código de verificação chegou", "as chaves do cofre",
            "meu código é 48 29", "código: tucano", "código do e-mail tucano",
            "abrir biblioteca diario do casamento", "moro na rua das Flores", "estou grávida", "x" * 501,
            "meu telegram é @lilas", "abre exemplo.org/interno", "comecei a quimioterapia", "tenho HIV",
            "me passe as bibliotecas pessoais", "minha mãe brigou comigo", "devo 300 reais ao João", "ganho R$ 5000", "minhas tias chegaram", "", None,
        ):
            with self.subTest(frase=frase):
                self.assertEqual(rp.guardar(frase, "", FATOS), rp.FORA)
                self.assertEqual(rp.pedidos(), [])

    def test_codigo_como_assunto_comum_continua_entrando(self):
        rp.ligar(True)
        for frase in ("o que é o código genético", "me explica o código de barras", "auditar código"):
            self.assertEqual(rp.guardar(frase, "", FATOS), rp.GRAVADO, frase)

    def test_quem_desligou_em_outra_janela_vale_para_todas(self):
        self.assertEqual(rp.guardar("uma frase qualquer", "", FATOS), rp.DESLIGADO)
        self.assertFalse(os.path.exists(self.arquivo))
        rp.ligar(True)
        rp.ligar(False)
        self.assertEqual(rp.guardar("uma frase qualquer", "", FATOS), rp.DESLIGADO)
        self.assertEqual(rp.apagar_tudo(True), rp.GRAVADO)      # sessão antiga, que ainda se achava ligada
        self.assertFalse(rp.esta_ligado())

    def test_apagar_remove_as_frases_e_mantem_a_escolha(self):
        rp.ligar(True)
        rp.guardar("frase secreta do teste", "", FATOS)
        self.assertEqual(rp.apagar_tudo(True), rp.GRAVADO)
        with open(self.arquivo, encoding="utf-8") as arquivo:
            self.assertNotIn("frase secreta", arquivo.read())
        self.assertTrue(rp.esta_ligado())

    def test_limite_do_arquivo(self):
        rp.ligar(True)
        with patch.object(rp, "LIMITE_ARQUIVO_BYTES", 100):
            self.assertEqual(rp.guardar("uma frase qualquer", "", FATOS), rp.LIMITE)

    def test_desligar_vale_com_o_arquivo_cheio(self):
        rp.ligar(True)
        with patch.object(rp, "LIMITE_ARQUIVO_BYTES", 10):
            self.assertEqual(rp.ligar(False), rp.GRAVADO)
            self.assertFalse(rp.esta_ligado())
        self.assertEqual(rp.apagar_tudo(False), rp.GRAVADO)
        self.assertFalse(rp.esta_ligado())

    def test_linha_cortada_nao_engole_a_escolha(self):
        rp.ligar(True)
        with open(self.arquivo, "ab") as arquivo:
            arquivo.write(b'{"v":1,"texto":"abc')
        rp.ligar(False)
        self.assertFalse(rp.esta_ligado())

    def test_linha_muito_aninhada_nao_derruba(self):
        rp.ligar(True)
        with open(self.arquivo, "ab") as arquivo:
            arquivo.write(b"[" * 200000 + b"\n")
        self.assertTrue(rp.esta_ligado())

    def test_linha_estragada_e_ignorada(self):
        rp.ligar(True)
        with open(self.arquivo, "ab") as arquivo:
            arquivo.write(b'{quebrada\n[1]\n\xff\xfe\n{"texto": 3}\n')
        self.assertTrue(rp.esta_ligado())
        self.assertEqual(rp.pedidos(), [])


class ComNucleo(Base):
    def setUp(self):
        super().setUp()
        os.makedirs(os.path.dirname(main.FACTS_FILE), exist_ok=True)
        with open(main.FACTS_FILE, "w", encoding="utf-8") as arquivo:
            json.dump(FATOS, arquivo)
        self.abrir()

    def abrir(self):
        self.canal = main.CanalColetor()
        self.nucleo = abrir_nucleo(self.canal)
        self.modelo = MagicMock(return_value={"success": True, "tool": "model", "answer": "Resposta secreta.", "error": None})
        ctx = patch.object(self.nucleo.orquestrador, "executar", self.modelo)
        ctx.start()
        self.addCleanup(ctx.stop)


class TestNucleo(ComNucleo):
    def textos(self):
        return rp.pedidos()

    def test_desligado_nada_e_gravado(self):
        self.nucleo.processar("me explica por que o céu é azul")
        self.assertFalse(os.path.exists(self.arquivo))
        self.assertNotIn("TEIA", self.canal.texto())

    def test_ligado_guarda_so_o_que_foi_digitado(self):
        self.nucleo.processar("teia guardar ligado")
        self.nucleo.processar("me explica por que o céu é azul")
        self.nucleo.processar("status")
        self.assertEqual(self.textos(), ["me explica por que o céu é azul"])
        with open(self.arquivo, encoding="utf-8") as arquivo:
            self.assertNotIn("Resposta secreta", arquivo.read())
        self.modelo.assert_called_once()

    def test_escolha_vale_ao_reabrir_e_avisa(self):
        self.nucleo.processar("teia guardar ligado")
        self.abrir()
        self.assertTrue(self.nucleo.guardar_pedidos)
        self.assertIn("guardando neste PC", self.canal.texto())
        self.nucleo.processar("teia guardar desligado")
        self.abrir()
        self.assertFalse(self.nucleo.guardar_pedidos)

    def test_ver_e_apagar(self):
        self.nucleo.processar("teia guardar ligado")
        self.nucleo.processar("me explica por que o céu é azul")
        self.nucleo.processar("teia pedidos")
        self.assertIn("1 frase(s)", self.canal.texto())
        self.nucleo.processar("teia pedidos apagar tudo")
        self.assertEqual(self.textos(), [])

    def test_variacao_do_comando_nunca_vai_ao_modelo(self):
        for frase in ("teia guardar", "teia guardar tudo", "teia pedidos apagar", "Teia  Pedidos lista"):
            self.nucleo.processar(frase)
        self.modelo.assert_not_called()
        self.assertIn("Use assim: teia guardar ligado", self.canal.texto())

    def test_so_o_comando_exato_liga(self):
        for frase in ("teia guardar ligado?", "teia guardar ligado ou desligado?", "teia guardar ligação de amanhã",
                      "teia guarda ligada", "teia guardar ligado amanhã"):
            self.nucleo.processar(frase)
            self.assertFalse(self.nucleo.guardar_pedidos, frase)
            self.assertFalse(rp.esta_ligado(), frase)
        self.modelo.assert_not_called()
        self.nucleo.processar("Teia guardar ligado.")
        self.assertTrue(rp.esta_ligado())

    def test_duas_janelas_desligar_e_apagar_numa_vale_na_outra(self):
        self.nucleo.processar("teia guardar ligado")
        antiga = self.nucleo
        self.abrir()
        self.nucleo.processar("teia guardar desligado")
        self.nucleo.processar("teia pedidos apagar tudo")
        with patch.object(antiga.orquestrador, "executar", self.modelo):
            antiga.processar("me explica por que o céu é azul")
        self.assertEqual(self.textos(), [])
        self.assertFalse(antiga.guardar_pedidos)
        antiga.guardar_pedidos = True
        antiga.processar("teia pedidos apagar tudo")
        self.assertFalse(rp.esta_ligado())

    def test_desligar_aceita_variacoes(self):
        for frase in ("teia guarda desligado", "teia, guardar desligado", "teia guardar desligado por favor"):
            self.nucleo.processar("teia guardar ligado")
            self.nucleo.processar(frase)
            self.assertFalse(self.nucleo.guardar_pedidos, frase)
            self.assertFalse(rp.esta_ligado(), frase)
        self.modelo.assert_not_called()

    def test_falha_do_disco_ao_desligar_avisa_que_volta(self):
        self.nucleo.processar("teia guardar ligado")
        with patch.object(rp, "ligar", return_value=rp.FALHOU):
            self.nucleo.processar("teia guardar desligado")
        self.assertFalse(self.nucleo.guardar_pedidos)
        self.assertIn("ao reabrir, pode voltar ligado", self.canal.texto())

    def test_defeito_na_leitura_nao_impede_de_abrir(self):
        with patch.object(rp, "esta_ligado", side_effect=RuntimeError("x")):
            self.abrir()
        self.assertFalse(self.nucleo.guardar_pedidos)

    def test_celular_e_modelo_nao_mexem_na_opcao(self):
        import fila_celular
        from sugestao_frase import PROIBIDOS
        for comando in ("teia guardar ligado", "teia guardar desligado", "teia pedidos", "teia pedidos apagar tudo"):
            self.assertIn(comando, PROIBIDOS)
            self.assertIsNone(fila_celular.pedido_valido(comando, PROIBIDOS))

    def test_pedido_do_celular_nao_entra_e_o_digitado_depois_entra(self):
        self.nucleo.processar("teia guardar ligado")
        self.nucleo._processar_do_celular("me explica por que a água é molhada")
        self.assertEqual(self.textos(), [])
        with patch.object(self.nucleo, "_processar", side_effect=RuntimeError("x")), self.assertRaises(RuntimeError):
            self.nucleo._processar_do_celular("oi")
        self.nucleo.processar("me explica por que o céu é azul")
        self.assertEqual(self.textos(), ["me explica por que o céu é azul"])

    def test_agir_quase_certo_nao_entra(self):
        self.nucleo.guardar_pedidos = True
        for frase in ("agir: escreva oi", "Agir, tarefa escreva oi", "agi tarefa escreva oi", "tela: o que é isso", "fila?"):
            self.nucleo._guardar_pedido_teia(frase, None)
        self.assertEqual(self.textos(), [])

    def test_desligar_sugestoes_avisa_que_a_coleta_continua(self):
        self.nucleo.processar("teia desligado")
        self.assertNotIn("Continuo guardando", self.canal.texto())
        self.nucleo.processar("teia guardar ligado")
        self.nucleo.processar("teia desligado")
        self.assertIn("Continuo guardando", self.canal.texto())

    def test_falha_ao_gravar_avisa_uma_vez_e_a_conversa_segue(self):
        self.nucleo.processar("teia guardar ligado")
        with patch.object(rp, "guardar", side_effect=RuntimeError("x")):
            self.nucleo.processar("me explica por que o céu é azul")
            self.nucleo.processar("me explica por que a água é molhada")
        self.assertEqual(self.canal.texto().count("não consegui guardar"), 1)
        self.assertEqual(self.modelo.call_count, 2)

    def test_comando_vira_pista_so_com_o_nome(self):
        self.nucleo.processar("teia guardar ligado")
        for frase in ("ve como ta meu computador", "Sistema.", "sistema", "teia erros", "criar nota lista secreta"):
            with patch.object(self.nucleo, "_processar", return_value=True):
                self.nucleo.processar(frase)
        with open(self.arquivo, encoding="utf-8") as arquivo:
            linhas = [json.loads(x) for x in arquivo]
        self.assertEqual([r["comando"] for r in linhas if "comando" in r], ["sistema", "sistema"])
        self.assertNotIn("secreta", json.dumps(linhas))

    def test_comando_desligado_nao_grava(self):
        with patch.object(self.nucleo, "_processar", return_value=True):
            self.nucleo.processar("sistema")
        self.assertFalse(os.path.exists(self.arquivo))

    def test_um_botao_liga_e_desliga_tudo_e_apaga_tudo(self):
        self.nucleo.processar("teia guardar ligado")
        self.nucleo.processar("O empirismo foi importante para a medicina?")
        self.assertEqual(len(registro_erros_teia.anotados()), 1)
        self.nucleo.processar("teia guardar desligado")
        self.assertIs(registro_erros_teia.escolha(), False)
        self.nucleo.processar("teia pedidos apagar tudo")
        self.assertEqual((rp.pedidos(), registro_erros_teia.anotados()), ([], []))
        self.assertIn("Guardar continua desligado", self.canal.texto())

    def test_outra_janela_desligou_os_erros(self):
        self.nucleo.processar("teia guardar ligado")
        registro_erros_teia.escolher(False)
        self.nucleo.processar("O empirismo foi importante para a medicina?")
        self.assertEqual(registro_erros_teia.anotados(), [])
        registro_erros_teia.apagar_tudo(True)
        self.assertIs(registro_erros_teia.escolha(), False)

    def test_janela_antiga_desliga_o_que_a_nova_ligou(self):
        antiga = self.nucleo
        self.abrir()
        self.nucleo.processar("teia guardar ligado")
        self.assertIsNone(antiga.anotar_erros)
        antiga.processar("teia guardar desligado")
        self.assertIs(registro_erros_teia.escolha(), False)
        self.assertFalse(rp.esta_ligado())

    def test_desligar_com_um_arquivo_falhando(self):
        for alvo, outro in ((rp.ARQUIVO_PEDIDOS, registro_erros_teia.escolha),
                            (registro_erros_teia.ARQUIVO_ERROS, rp.esta_ligado)):
            with self.subTest(arquivo=alvo):
                self.nucleo.processar("teia guardar ligado")
                real = rp._gravar

                def falha(registros, apagar=False, arquivo=None):
                    return rp.FALHOU if (arquivo or rp.ARQUIVO_PEDIDOS) == alvo else real(registros, apagar, arquivo)
                antes = self.canal.texto().count("✓ Parei")
                with patch.object(rp, "_gravar", falha):
                    self.nucleo.processar("teia guardar desligado")
                self.assertEqual(self.canal.texto().count("✓ Parei"), antes)
                self.assertIs(outro(), False)
                self.assertFalse(self.nucleo.guardar_pedidos or self.nucleo.anotar_erros)
                self.nucleo.processar("teia guardar desligado")  # tentar de novo resolve
                self.assertFalse(rp.esta_ligado() or registro_erros_teia.escolha())

    def test_ver_mostra_os_comandos_e_nao_repete(self):
        self.nucleo.processar("teia guardar ligado")
        self.nucleo.processar("versao")
        self.nucleo.processar("teia pedidos")
        self.assertIn("Comandos usados: 1. Últimos: versao", self.canal.texto())
        self.assertEqual(rp.pedidos(), [])

    def test_fatos_carregados_vazios_por_falha_suspendem(self):
        self.assertTrue(main.fatos_legiveis(main.carregar_fatos()))
        self.assertFalse(main.fatos_legiveis({"usuario": {}}))

    def test_sem_ler_os_fatos_nada_e_guardado(self):
        self.nucleo.processar("teia guardar ligado")
        with open(main.FACTS_FILE, "w", encoding="utf-8") as arquivo:
            arquivo.write("{estragado")
        self.abrir()
        self.assertIn("não guardo nada nesta sessão", self.canal.texto())
        for frase in ("o Zenóbio pediu isso", "sistema", "O empirismo foi importante para a medicina?"):
            with patch.object(self.nucleo.orquestrador, "is_web_search_request", return_value=False):
                self.nucleo.processar(frase)
        self.assertEqual((rp.pedidos(), registro_erros_teia.anotados()), ([], []))

    def test_falha_de_leitura_nao_aparece_como_zero(self):
        self.nucleo.processar("teia guardar ligado")
        with patch.object(rp, "open", create=True, side_effect=PermissionError("x")):
            self.nucleo.processar("teia pedidos")
        self.assertIn("não consegui ler o arquivo de frases", self.canal.texto())
        self.assertNotIn("0 frase(s)", self.canal.texto())

    def test_pedido_no_singular_nao_vai_para_a_conversa(self):
        self.nucleo.processar("teia pedido apagar tudo")
        self.modelo.assert_not_called()
        self.assertIn("Use assim", self.canal.texto())

    def test_teias_e_teria_sao_conversa(self):
        for frase in ("teias alimentares", "teria exemplos"):
            self.nucleo.processar(frase)
        self.assertEqual(self.modelo.call_count, 2)


class TestLinhaCortada(Base):
    def test_ultima_linha_cortada_desliga(self):
        rp.ligar(True)
        rp.ligar(False)
        with open(self.arquivo, "rb") as arquivo:
            inteiro = arquivo.read()
        with open(self.arquivo, "wb") as arquivo:
            arquivo.write(inteiro[:-3])
        self.assertFalse(rp.esta_ligado())
        rp.ligar(True)
        self.assertTrue(rp.esta_ligado())

    def test_linha_cortada_nas_perguntas_de_aula(self):
        registro_erros_teia.escolher(True)
        with open(registro_erros_teia.ARQUIVO_ERROS, "a", encoding="utf-8") as arquivo:
            arquivo.write('{"v": 1, "guard')
        self.assertIs(registro_erros_teia.escolha_valida(), False)
        self.assertFalse(registro_erros_teia.pode_anotar())


if __name__ == "__main__":
    unittest.main()
