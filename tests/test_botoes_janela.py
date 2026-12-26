"""Menu e respostas por botão da janela (26/12/2026): mesmo comando, nenhum poder novo."""

import ast
import re
import time
import unittest
from unittest.mock import patch

import autorizacao
import botoes_janela as B
import comandos
import experiencias
import fila_celular
import janela
import main
from tests import test_t30_janela as t30
from tests import test_t30a_nucleo as t30a
from tests import test_t30f2_aprovacao as f2

ITENS = [item for _titulo, itens in B.MENU for item in itens]


def fonte(modulo):
    with open(modulo.__file__, encoding="utf-8") as arquivo:
        return arquivo.read()


class TestLista(unittest.TestCase):
    def test_todo_comando_da_ajuda_esta_no_menu_ou_na_lista_de_fora(self):
        def base(comando):
            return re.split(r"\s*[<\[]", comando)[0]
        no_menu = {item.comando for item in ITENS}
        for comando, _ in comandos.COMANDOS:
            if comando in B.FORA_DO_MENU or comando.startswith("corrigir rota"):
                continue
            with self.subTest(comando=comando):
                self.assertIn(base(comando), no_menu)
        for comando in B.FORA_DO_MENU:
            self.assertIn(comando, dict(comandos.COMANDOS))

    def test_todo_item_vira_um_comando_da_lista(self):
        primeiras = {comando.split()[0] for comando, _ in comandos.COMANDOS}
        for item in ITENS:
            with self.subTest(item=item.nome):
                self.assertIn(item.comando.split()[0], primeiras)
                self.assertFalse(item.pergunta and item.confirmar)
                self.assertEqual(bool(item.botao), bool(item.pergunta or item.confirmar))

    def test_nome_do_item_nao_se_repete(self):
        nomes = [item.nome for item in ITENS]
        self.assertEqual(len(nomes), len(set(nomes)))

    def test_nuvem_apagar_guardar_e_fechar_pedem_segundo_clique(self):
        pedem = {item.comando for item in ITENS if item.confirmar}
        self.assertEqual(pedem, {
            "usar nuvem", "usar groq", "teia pedidos apagar tudo", "teia guardar ligado", "teia voltar",
            "limpar fontes", "agir liberar", "sair",
        })

    def test_montar_e_as_palavras_que_valem_sempre(self):
        pesquisar = next(item for item in ITENS if item.comando == "pesquisar")
        self.assertEqual(B.montar(pesquisar, " luz "), ("pesquisar luz", None))
        for texto, vale in (("parar", "parar"), (" Parar. ", "parar"), ("sair", "sair"), ("SAIR!", "sair")):
            self.assertEqual(B.palavra_que_vale_sempre(texto), vale)
        self.assertIsNone(B.palavra_que_vale_sempre("parar de fumar"))

    def test_resposta_fora_do_formato_e_ajeitada_ou_devolvida(self):
        certos = (
            ("wikipedia", "o que é luz?", "wikipedia o que é luz"),
            ("criar nota", "Ideias para o fim de semana.md", "criar nota Ideias-para-o-fim-de-semana"),
            ("criar nota", "Física/quântica", "criar nota Fisica-quantica"),
            ("sintetizar nuvem", "1 e 2", "sintetizar nuvem 1 2"),
            ("cve", "CVE 2021 44228", "cve CVE-2021-44228"),
            ("cve", "2021-44228", "cve CVE-2021-44228"),
        )
        for comando, texto, linha in certos:
            self.assertEqual(B.montar(item_de(comando), texto), (linha, None))
        for comando, texto in (("wikipedia", "??"), ("criar nota", "???"), ("sintetizar nuvem", "as duas"),
                               ("sintetizar nuvem", "1 e a última"), ("cve", "log4j"),
                               ("ler", "https://a.com veja"), ("checar link", "a b"), ("usar modelo", "a b")):
            linha, corrigir = B.montar(item_de(comando), texto)
            self.assertIsNone(linha)
            self.assertTrue(corrigir)

    def test_o_modulo_e_puro(self):
        importa = {no.names[0].name if isinstance(no, ast.Import) else no.module
                   for no in ast.walk(ast.parse(fonte(B))) if isinstance(no, (ast.Import, ast.ImportFrom))}
        self.assertEqual(importa, {"re", "dataclasses", "unicodedata"})


class TestRespostas(unittest.TestCase):
    def test_as_perguntas_conhecidas_existem_no_codigo(self):
        # Se alguém mudar o texto da pergunta, o botão sumiria calado: este teste avisa.
        codigo = fonte(main) + fonte(experiencias)
        for exato, _, _ in B._RESPOSTAS:
            self.assertIn(f'"{exato}"', codigo)
        for comeco, _, _ in B._COMECOS:
            self.assertIn(f'f"{comeco}', codigo)

    def test_opcoes_sao_as_que_o_codigo_aceita(self):
        por_texto = {texto: {r for _, r in botoes} for _, texto, botoes in B._RESPOSTAS}
        self.assertEqual(por_texto["De onde veio?"], set(experiencias.ORIGENS))
        self.assertEqual(por_texto["Resolveu o problema?"], set(experiencias.EFICACIAS))

    def test_pergunta_do_portao_ou_desconhecida_nao_ganha_botao(self):
        for prompt in ("Digite sim para autorizar (qualquer outra coisa recusa): ",
                       "Digite sim para desfazer (qualquer outra coisa recusa): ",
                       f"Para executar, digite exatamente: {autorizacao.FRASE_CONFIRMACAO}\n> ", "Nome? "):
            self.assertEqual(B.respostas(prompt), (None, ()))
        for _, _, botoes in B._RESPOSTAS:
            self.assertNotIn(autorizacao.FRASE_CONFIRMACAO, [r for _, r in botoes])

    def test_a_fila_continua_so_no_terminal(self):
        self.assertIn("fila", B.FORA_DO_MENU)
        self.assertTrue(callable(fila_celular.tratar))


class _VirouConversa(BaseException):
    """O texto passou por todos os comandos sem ser reconhecido."""


class TestNoNucleo(t30a.BaseT30a):
    EXEMPLO = {
        "pesquisar": "o que é luz?", "wikipedia": "o que é luz?", "artigos": "buracos negros?",
        "ler": "https://example.com/a", "sintetizar nuvem": "1 e 2", "criar nota": "Ideias para o fim de semana",
        "cve": "cve 2021 44228", "checar link": "https://example.com/a", "usar modelo": "gemma4:e2b",
    }

    def test_todo_item_do_menu_e_reconhecido_e_nunca_vira_conversa(self):
        def conversa(*_a, **_k):
            raise _VirouConversa
        for item in ITENS:
            linha, corrigir = B.montar(item, self.EXEMPLO.get(item.comando, "luz e sombra"))
            with self.subTest(linha=linha), patch.object(main, "sugerir_comando", conversa):
                self.assertIsNone(corrigir)
                nucleo = main.Nucleo(main.CanalColetor())
                try:
                    continua = nucleo.processar(linha)
                except _VirouConversa:
                    self.fail("não foi reconhecido como comando")
                self.assertEqual(continua, item.comando != "sair")

    def test_o_teste_de_cima_pega_uma_frase_comum(self):
        with patch.object(main, "sugerir_comando", side_effect=_VirouConversa):
            with self.assertRaises(_VirouConversa):
                main.Nucleo(main.CanalColetor()).processar("sintetizar nuvem as duas")


class NucleoNota:
    caixa = {}

    def __init__(self, canal):
        self.canal = canal

    def processar(self, texto):
        self.caixa.setdefault("pedidos", []).append(texto)
        linhas = []
        try:
            while len(linhas) < 10:
                linhas.append(self.canal.perguntar("> "))
                if linhas[-1] == "fim":
                    break
        except EOFError:
            linhas.append("EOF")
        self.caixa["linhas"] = linhas
        self.canal.escrever("nota tratada")
        return True


class NucleoEco:
    caixa = {}

    def __init__(self, canal):
        self.canal = canal

    def processar(self, texto):
        self.caixa.setdefault("pedidos", []).append(texto)
        self.canal.escrever(f"eco: {texto}")
        return True


class NucleoDevagar(NucleoEco):
    """Demora um pouco: com o eco imediato, o pedido podia acabar antes de o teste olhar o menu."""

    def processar(self, texto):
        time.sleep(0.3)
        return super().processar(texto)


class NucleoFonte(NucleoEco):
    def processar(self, texto):
        self.caixa["resposta"] = self.canal.perguntar("Pergunta sobre a fonte (até 300 caracteres; Enter para resumo): ")
        return True


class NucleoPortao(NucleoEco):
    def processar(self, texto):
        try:
            self.caixa["resposta"] = self.canal.perguntar_aprovacao("Executar? (s/n): ")
        except EOFError:
            self.caixa["resposta"] = "EOF"
        return True


def item_de(comando):
    return next(item for item in ITENS if item.comando == comando)


def botoes(w):
    return {str(b["text"]): b for b in w.respostas.winfo_children()}


@unittest.skipUnless(t30.tela_disponivel(), "sem tela ou sem Tk utilizável")
class TestNaJanela(unittest.TestCase):
    ARMAR_MS = f2.TestJanelaTkDeVerdade.ARMAR_MS
    rodar = f2.TestJanelaTkDeVerdade.rodar
    botao_livre = f2.TestJanelaTkDeVerdade.botao_livre

    def ligado(self, w, nome):
        return nome in botoes(w) and str(botoes(w)[nome]["state"]) == "normal"

    def test_item_com_pergunta_junta_o_comando_e_o_texto(self):
        def roteiro(w, esperar_ate, registro):
            def iniciar():
                w.escolher_item(item_de("pesquisar"))
                registro["rotulo"], registro["botao"] = w.rotulo["text"], str(w.enviar["text"])
                registro["cancelar"] = list(botoes(w))
                w.raiz.update_idletasks()
                registro["cabe"] = [x.winfo_y() + x.master.winfo_y() + x.winfo_reqheight() <= w.raiz.winfo_height()
                                    and x.winfo_height() >= x.winfo_reqheight() for x in (w.campo, w.parar)]
                w.campo.insert(0, "buracos negros")
                w.enviar.invoke()
                esperar_ate(lambda: registro["caixa"].get("pedidos") and self.botao_livre(w), depois)

            def depois():
                registro["rotulo_final"], registro["botao_final"] = w.rotulo["text"], str(w.enviar["text"])
                registro["sobra"] = botoes(w)
                w.escolher_item(item_de("pesquisar"))
                w.campo.insert(0, "parar")  # o freio vale sempre
                w.enviar.invoke()
                esperar_ate(lambda: len(registro["caixa"]["pedidos"]) == 2, w.raiz.destroy)

            # No Windows, a janela só tem medidas depois de desenhada.
            esperar_ate(lambda: self.botao_livre(w) and w.parar.winfo_height() > 1, iniciar)

        registro = self.rodar(roteiro, NucleoEco)
        self.assertEqual(registro["caixa"]["pedidos"], ["pesquisar buracos negros", "parar"])
        self.assertEqual((registro["rotulo"], registro["botao"]), ("O que você quer pesquisar?", "Pesquisar"))
        self.assertEqual(registro["cancelar"], ["Cancelar"])
        self.assertEqual(registro["cabe"], [True, True])  # o Parar não pode sair da janela
        self.assertEqual((registro["rotulo_final"], registro["botao_final"], registro["sobra"]), ("", "Enviar", {}))

    def test_menu_de_verdade_roda_o_comando_e_desliga_enquanto_trabalha(self):
        def roteiro(w, esperar_ate, registro):
            def iniciar():
                registro["titulos"] = [str(m["text"]) for m in w.menus]
                meu_pc = w.menus[registro["titulos"].index("Meu PC")]
                meu_pc.nametowidget(meu_pc["menu"]).invoke(0)
                registro["durante"] = str(meu_pc["state"])
                esperar_ate(lambda: registro["caixa"].get("pedidos") and self.botao_livre(w), w.raiz.destroy)

            esperar_ate(lambda: self.botao_livre(w), iniciar)

        registro = self.rodar(roteiro, NucleoDevagar)
        self.assertEqual(registro["caixa"]["pedidos"], ["sistema"])
        self.assertEqual(registro["durante"], "disabled")
        self.assertEqual(registro["titulos"], [titulo for titulo, _ in B.MENU])

    def test_aviso_so_vale_com_o_segundo_clique_e_enter_nao_confirma(self):
        def roteiro(w, esperar_ate, registro):
            def iniciar():
                w.escolher_item(item_de("usar nuvem"))
                registro["cedo"] = str(botoes(w)["Usar a internet"]["state"])
                w.enviar.invoke()  # campo vazio: nada
                registro["nada"] = list(registro["caixa"].get("pedidos", []))
                w.campo.insert(0, "oi")
                w.enviar.invoke()  # vira conversa, e o aviso some
                esperar_ate(lambda: registro["caixa"].get("pedidos") and self.botao_livre(w), de_novo)

            def de_novo():
                registro["sumiu"] = botoes(w)
                w.escolher_item(item_de("usar nuvem"))
                botoes(w)["Cancelar"].config(state="normal")
                botoes(w)["Cancelar"].invoke()
                registro["cancelado"] = botoes(w)
                w.escolher_item(item_de("usar nuvem"))
                esperar_ate(lambda: self.ligado(w, "Usar a internet"), confirmar)

            def confirmar():
                botoes(w)["Usar a internet"].invoke()
                esperar_ate(lambda: len(registro["caixa"]["pedidos"]) == 2, w.raiz.destroy)

            esperar_ate(lambda: self.botao_livre(w), iniciar)

        registro = self.rodar(roteiro, NucleoEco)
        self.assertEqual(registro["cedo"], "disabled")
        self.assertEqual(registro["nada"], [])
        self.assertEqual((registro["sumiu"], registro["cancelado"]), ({}, {}))
        self.assertEqual(registro["caixa"]["pedidos"], ["oi", "usar nuvem"])

    def test_formato_errado_nao_envia_e_guarda_o_texto(self):
        def roteiro(w, esperar_ate, registro):
            def iniciar():
                w.escolher_item(item_de("cve"))
                w.campo.insert(0, "log4j")
                w.enviar.invoke()
                registro["rotulo"], registro["campo"] = w.rotulo["text"], w.campo.get()
                w.campo.delete(0, "end")
                w.campo.insert(0, "2021 44228")
                w.enviar.invoke()
                esperar_ate(lambda: registro["caixa"].get("pedidos"), w.raiz.destroy)

            esperar_ate(lambda: self.botao_livre(w), iniciar)

        registro = self.rodar(roteiro, NucleoEco)
        self.assertIn("CVE-2021-44228", registro["rotulo"])
        self.assertEqual(registro["campo"], "log4j")
        self.assertEqual(registro["caixa"]["pedidos"], ["cve CVE-2021-44228"])

    def test_so_resumir_nao_joga_fora_a_pergunta_escrita(self):
        def roteiro(w, esperar_ate, registro):
            def iniciar():
                w.campo.insert(0, "x")
                w.enviar.invoke()
                esperar_ate(lambda: self.ligado(w, "Só resumir"), clicar)

            def clicar():
                w.campo.insert(0, "quem escreveu?")
                w.raiz.after(self.ARMAR_MS, lambda: (
                    botoes(w)["Só resumir"].invoke(),
                    esperar_ate(lambda: "resposta" in registro["caixa"], w.raiz.destroy)))

            esperar_ate(lambda: self.botao_livre(w), iniciar)

        self.assertEqual(self.rodar(roteiro, NucleoFonte)["caixa"]["resposta"], "quem escreveu?")

    def nota(self, nome_do_botao, texto):
        def roteiro(w, esperar_ate, registro):
            def iniciar():
                w.campo.insert(0, "criar nota teste")
                w.enviar.invoke()
                esperar_ate(lambda: w.pergunta() is not None, chegou)

            def chegou():
                registro["cedo"] = str(botoes(w)[nome_do_botao]["state"])
                registro["rotulo"] = w.rotulo["text"]
                botoes(w)[nome_do_botao].invoke()  # desligado: não faz nada
                esperar_ate(lambda: self.ligado(w, nome_do_botao), clicar)

            def clicar():
                w.campo.insert(0, texto)
                botoes(w)[nome_do_botao].invoke()
                esperar_ate(lambda: "nota tratada" in w.tela.get("1.0", "end-1c"), fim)

            def fim():
                registro["sobra"] = botoes(w)
                w.raiz.destroy()

            esperar_ate(lambda: self.botao_livre(w), iniciar)

        registro = self.rodar(roteiro, NucleoNota)
        self.assertEqual(registro["cedo"], "disabled")
        self.assertIn("Salvar nota", registro["rotulo"])
        self.assertEqual(registro["sobra"], {})
        return registro["caixa"]["linhas"]

    def test_salvar_nota_leva_a_linha_que_estava_no_campo(self):
        self.assertEqual(self.nota("Salvar nota", "comprar pão"), ["comprar pão", "fim"])

    def test_salvar_nota_com_o_campo_vazio(self):
        self.assertEqual(self.nota("Salvar nota", ""), ["fim"])

    def test_desistir_da_nota_nao_salva(self):
        self.assertEqual(self.nota("Desistir da nota", "comprar pão"), ["EOF"])

    def test_pedido_do_portao_com_o_mesmo_texto_nao_ganha_botao(self):
        def roteiro(w, esperar_ate, registro):
            def iniciar():
                w.campo.insert(0, "x")
                w.enviar.invoke()
                esperar_ate(lambda: w.aprovacao() is not None, aberta)

            def aberta():
                registro["botoes"] = botoes(w)
                w.escolher_item(item_de("sistema"))  # menu ignorado
                w.recusar_aprovacao()
                esperar_ate(lambda: "resposta" in registro["caixa"], w.raiz.destroy)

            esperar_ate(lambda: self.botao_livre(w), iniciar)

        registro = self.rodar(roteiro, NucleoPortao)
        self.assertEqual(registro["botoes"], {})
        self.assertEqual(registro["caixa"], {"resposta": ""})


if __name__ == "__main__":
    unittest.main()
