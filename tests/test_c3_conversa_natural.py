"""C3 Leva 1: textos do grupo A em tom de conversa.

Guarda (1) o que NÃO pode mudar (grupo C do desenho: portão, frase de confirmação,
prompt `Você:`), (2) os marcadores permitidos (D4), (3) que os dados continuam na tela
e (4) que a ajuda segue com todos os comandos. Desenho: docs/c3_conversa_natural.md.
"""
import re
import unittest
from unittest.mock import Mock

import autorizacao
import comandos
import main
import janela

# D4: os únicos marcadores no começo de uma mensagem do QUANTUM.
MARCADORES_PERMITIDOS = ("⚠️", "ℹ️", "✓", "🛑", "↪", "⏱")


def capturar(funcao, *args, **kwargs):
    canal = main.CanalColetor()
    with main.usar_canal(canal):
        resultado = funcao(*args, **kwargs)
    return resultado, canal.texto()


def engine_falso(selecionar=True, ativo=True):
    engine = Mock()
    engine.selecionar_provedor.return_value = selecionar
    engine.selecionar_modelo_local.return_value = selecionar
    engine.status.return_value = {
        "ativo": ativo,
        "provedor": "Ollama Cloud",
        "modelo": "modelo-de-teste",
        "motivo": "Motivo de teste",
    }
    return engine


class GrupoCNaoMudou(unittest.TestCase):
    def test_portao_e_confirmacoes_iguais(self):
        self.assertEqual(autorizacao.FRASE_CONFIRMACAO, "CONFIRMO A ACAO IRREVERSIVEL")
        self.assertEqual(
            janela._CABECALHOS_DO_PORTAO,
            ("🔐 Pedido de autorização", "🌐 Leitura externa →", "↩️ Pedido para desfazer"),
        )
        with open("autorizacao.py", encoding="utf-8") as arquivo:
            self.assertIn('"Executar? (s/n): "', arquivo.read())

    def test_prompt_voce_continua(self):
        with open("main.py", encoding="utf-8") as arquivo:
            self.assertIn('canal.perguntar("Você: ")', arquivo.read())

    def test_nomes_dos_comandos_continuam(self):
        nomes = {comando for comando, _ in comandos.COMANDOS}
        for esperado in ("status", "provedores", "fatos", "usar local", "usar nuvem",
                         "usar groq", "usar modelo <nome>", "pensar ligado", "parar",
                         "sistema", "ajuda", "sair", "versao"):
            self.assertIn(esperado, nomes)


class TextosDoGrupoA(unittest.TestCase):
    def test_trocar_provedor_mostra_provedor_e_modelo(self):
        _, saida = capturar(main.trocar_provedor, engine_falso(), "nuvem")
        self.assertIn("agora estou usando o Ollama Cloud, com o modelo modelo-de-teste.", saida)
        self.assertIn("✓", saida)

    def test_trocar_provedor_inativo_mostra_o_motivo(self):
        _, saida = capturar(main.trocar_provedor, engine_falso(ativo=False), "nuvem")
        self.assertIn("⚠️ Motivo de teste", saida)

    def test_provedor_desconhecido_cita_o_nome_digitado_e_as_opcoes(self):
        _, saida = capturar(main.trocar_provedor, engine_falso(selecionar=False), "xyz")
        self.assertIn("'xyz'", saida)
        for comando in ("'usar local'", "'usar nuvem'", "'usar groq'"):
            self.assertIn(comando, saida)

    def test_modelo_sem_nome_mostra_exemplo(self):
        resultado, saida = capturar(main.trocar_modelo_local, engine_falso(), "")
        self.assertFalse(resultado)
        self.assertIn("'usar modelo qwen3:4b'", saida)

    def test_modelo_invalido_cita_o_nome_e_nao_muda_nada(self):
        resultado, saida = capturar(main.trocar_modelo_local, engine_falso(selecionar=False), "Nome Ruim")
        self.assertFalse(resultado)
        self.assertIn("'Nome Ruim'", saida)
        self.assertIn("Não mudei nada", saida)

    def test_modelo_valido_mostra_provedor_e_modelo(self):
        resultado, saida = capturar(main.trocar_modelo_local, engine_falso(), "qwen3:4b")
        self.assertTrue(resultado)
        self.assertIn("com o modelo modelo-de-teste", saida)

    def test_status_diz_sim_e_nao(self):
        _, saida = capturar(main.mostrar_status, engine_falso(ativo=True))
        self.assertIn("Ativo: sim", saida)
        self.assertIn("Motivo: Motivo de teste", saida)
        self.assertIn("Modelo: modelo-de-teste", saida)
        _, saida = capturar(main.mostrar_status, engine_falso(ativo=False))
        self.assertIn("Ativo: não", saida)

    def test_pensamento_so_local_mantem_o_aviso_do_modo(self):
        engine = engine_falso()
        engine.provedor_atual_eh_local.return_value = False
        _, saida = capturar(main.mudar_pensamento_local, engine, True)
        self.assertIn("ligado", saida)
        self.assertIn("'usar local'", saida)
        self.assertIn("ℹ️", saida)

    def test_mensagem_de_provedor_desconhecido_cita_as_tres_opcoes(self):
        for comando in ("'usar local'", "'usar nuvem'", "'usar groq'"):
            self.assertIn(comando, main.MSG_PROVEDOR_DESCONHECIDO)


class MarcadoresEAjuda(unittest.TestCase):
    def test_mensagens_novas_so_usam_marcadores_permitidos(self):
        saidas = []
        saidas.append(capturar(main.trocar_provedor, engine_falso(selecionar=False), "x")[1])
        saidas.append(capturar(main.trocar_modelo_local, engine_falso(), "")[1])
        saidas.append(capturar(main.trocar_modelo_local, engine_falso(selecionar=False), "Ruim X")[1])
        emoji = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
        for saida in saidas:
            for linha in saida.splitlines():
                linha = linha.strip()
                if not linha or not emoji.match(linha[0]):
                    continue
                self.assertTrue(
                    linha.startswith(MARCADORES_PERMITIDOS), f"marcador fora da lista D4: {linha!r}"
                )

    def test_ajuda_lista_todos_os_comandos_com_descricao(self):
        texto = comandos.texto_ajuda()
        for comando, descricao in comandos.COMANDOS:
            self.assertTrue(descricao.strip())
            self.assertIn(f"  {comando}: {descricao}", texto)

    def test_ajuda_sem_jargao_nos_comandos_reescritos(self):
        descricoes = dict(comandos.COMANDOS)
        for comando in ("status", "provedores", "usar local", "usar nuvem", "usar groq"):
            self.assertNotIn("provedor atual", descricoes[comando])

    def test_voce_quis_dizer_continua_com_o_comando_sugerido(self):
        self.assertEqual(comandos.sugerir_comando("wikipedai"), "wikipedia")


if __name__ == "__main__":
    unittest.main()
