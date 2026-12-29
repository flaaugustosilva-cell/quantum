"""Rodada 004: cores, sugestões, pedidos repetidos e abertura da janela. Só dados fictícios."""
import ast
import unittest
from pathlib import Path

import aparencia
import botoes_janela as B
import janela
import main
import versao
from tests import test_t30_janela as t30
from tests import test_t30f2_aprovacao as f2
from tests.test_botoes_janela import NucleoEco, NucleoPortao

RAIZ = Path(__file__).resolve().parent.parent


def contraste(a, b):
    def luz(cor):
        canais = [int(cor[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, z = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in canais]
        return .2126 * r + .7152 * g + .0722 * z
    claro, escuro = sorted((luz(a), luz(b)), reverse=True)
    return (claro + .05) / (escuro + .05)


class TestCores(unittest.TestCase):
    def test_todo_texto_tem_contraste_de_leitura(self):
        pares = [("texto", "fundo"), ("texto", "sup"), ("texto", "sutil"), ("suave", "fundo"), ("suave", "sutil"),
                 ("tinta", "sup"), ("tinta", "sutil"), ("tinta", "fundo"), ("tinta", "linha"), ("sobre_cor", "cor"),
                 ("sobre_cor", "cor_viva"), ("ok", "fundo"), ("aviso", "fundo"), ("aviso", "sup"),
                 ("perigo", "fundo"), ("perigo", "sup"), ("perigo", "sutil"), ("apagado", "fundo")]
        for nome, cores in aparencia.PALETAS.items():
            for texto, fundo in pares:
                with self.subTest(tema=nome, texto=texto, fundo=fundo):
                    self.assertGreaterEqual(contraste(cores[texto], cores[fundo]), 4.5)

    def test_as_duas_paletas_tem_as_mesmas_cores(self):
        self.assertEqual(set(aparencia.PALETAS["claro"]), set(aparencia.PALETAS["escuro"]))

    def test_as_cores_sao_as_do_app(self):
        css = (RAIZ / "universidade" / "fonte" / "visual.css").read_text(encoding="utf-8")
        css = css.replace(":#fff;", ":#ffffff;")
        blocos = {"claro": css.split(":root {", 1)[1].split("}", 1)[0],
                  "escuro": css.split(":root.dark {", 1)[1].split("}", 1)[0]}
        nomes = {"fundo": "--q-fundo", "sutil": "--q-sutil", "texto": "--q-ink", "suave": "--q-suave",
                 "linha": "--q-linha", "sup": "--q-sup", "cor": "--q-cor", "tinta": "--q-tinta", "ok": "--q-ok"}
        for tema, bloco in blocos.items():
            for cor, variavel in nomes.items():
                self.assertIn(f"{variavel}:{aparencia.PALETAS[tema][cor]}", bloco)


class TestSugestoes(unittest.TestCase):
    def test_acha_pelo_que_se_fala_no_dia_a_dia(self):
        casos = {"som": "audio", "áudio": "audio", "pc lento": "sistema", "wiki": "wikipedia", "nota": "criar nota",
                 "antivirus": "seguranca", "artig": "artigos", "link susp": "checar link", "versao": "versao",
                 "baixado": "conferir arquivo", "desfaz": "desfazer", "golpe": "checar link"}
        for escrito, comando in casos.items():
            with self.subTest(escrito=escrito):
                achados = B.sugerir(escrito)
                self.assertTrue(achados)
                self.assertEqual(achados[0].comando, comando)

    def test_conversa_comum_nao_ganha_sugestao(self):
        for frase in ("", "   ", "a", "o que", "explique a fotossíntese para uma turma do sexto ano",
                      "quem descobriu o elétron", "xyzzy", "?!", "pesquisar buracos negros"):
            with self.subTest(frase=frase):
                self.assertEqual(B.sugerir(frase), ())

    def test_so_devolve_itens_do_menu_e_respeita_o_limite(self):
        do_menu = {id(item) for _, itens in B.MENU for item in itens}
        for escrito in ("ia", "internet", "procurar", "ver", "ligar", "teia", "pesquisas"):
            achados = B.sugerir(escrito)
            self.assertLessEqual(len(achados), B.MAX_SUGESTOES)
            self.assertTrue({id(i) for i in achados} <= do_menu)

    def test_campo_vazio_mostra_atalhos_ou_o_passo_seguinte(self):
        self.assertEqual([i.nome for i in B.proximos()], list(B.ATALHOS))
        self.assertEqual(B.proximos("pesquisar buracos negros")[0].comando, "analisar")
        self.assertEqual(B.proximos("Wikipédia")[0].comando, "analisar")
        self.assertEqual([i.nome for i in B.proximos("sistemas solares")], list(B.ATALHOS))
        for nomes in B.PROXIMOS.values():
            self.assertLessEqual(len(nomes), B.MAX_SUGESTOES)


class TestAbertura(unittest.TestCase):
    def test_a_janela_nao_carrega_o_nucleo_ao_ser_importada(self):
        """Volta a ficar lento quem puser `import main` no topo: a janela só apareceria depois dele."""
        for arquivo in ("janela.py", "aparencia.py", "botoes_janela.py", "sempre_disponivel.py", "versao.py"):
            arvore = ast.parse((RAIZ / arquivo).read_text(encoding="utf-8-sig"))
            topo = set()
            for no in arvore.body:
                if isinstance(no, ast.Import):
                    topo |= {a.name for a in no.names}
                elif isinstance(no, ast.ImportFrom):
                    topo.add(no.module)
            self.assertEqual(topo & {"main", "ai_engine", "ollama", "httpx", "tkinter"}, set(), arquivo)

    def test_nucleo_padrao_e_o_de_sempre(self):
        from unittest.mock import patch
        with patch.object(main, "Nucleo") as nucleo:
            controlador = janela.Controlador()
            self.assertIs(controlador._criar_nucleo(controlador.canal), nucleo.return_value)
        nucleo.assert_called_once_with(controlador.canal)

    def test_nucleo_e_terminal_falhando_ainda_libera_a_janela(self):
        def falhar(*_a):
            raise ImportError("ficticio")
        from unittest.mock import patch
        with patch.object(janela, "_canal_do_terminal", falhar):
            controlador = janela.Controlador(criar_nucleo=falhar)
            controlador._pendentes = 1
            controlador._trabalhar()
        self.assertTrue(controlador.falha_ao_iniciar)
        self.assertFalse(controlador.ocupado)

    def test_a_janela_esconde_o_aviso_repetido_do_guardiao_pelo_texto_certo(self):
        self.assertTrue(main.porta_guardiao.AVISO_SEM_GUARDIAO.startswith(janela._ABERTURA_ESCONDIDA[-1]))

    def test_aparencia_nao_decide_nao_grava_e_nao_usa_a_rede(self):
        arvore = ast.parse((RAIZ / "aparencia.py").read_text(encoding="utf-8"))
        usados = {a.name for no in ast.walk(arvore) if isinstance(no, ast.Import) for a in no.names}
        usados |= {no.module for no in ast.walk(arvore) if isinstance(no, ast.ImportFrom)}
        self.assertEqual(usados, {"winreg", "entrada_tela", "tkinter"})
        do_mouse = {no.attr for no in ast.walk(arvore) if isinstance(no, ast.Attribute)
                    and isinstance(no.value, ast.Name) and no.value.id == "entrada_tela"}
        self.assertEqual(do_mouse, {"usar_pixels_reais"})  # aquele módulo também clica e digita: aqui, só a nitidez

    def test_uma_versao_so(self):
        self.assertEqual(main.VERSAO, versao.VERSAO)


@unittest.skipUnless(t30.tela_disponivel(), "sem tela ou sem Tk utilizável")
class TestNaJanela(unittest.TestCase):
    ARMAR_MS = f2.TestJanelaTkDeVerdade.ARMAR_MS
    rodar = f2.TestJanelaTkDeVerdade.rodar
    botao_livre = f2.TestJanelaTkDeVerdade.botao_livre

    @staticmethod
    def nomes(w):
        return [i.nome for i in w.estado["sugeridos"]]

    def test_escrever_so_sugere_e_o_clique_e_igual_ao_menu(self):
        def roteiro(w, ate, registro):
            def iniciar():
                registro["vazio"] = self.nomes(w)
                w.campo.insert(0, "som")
                registro["som"] = self.nomes(w)
                registro["sem_clique"] = list(registro["caixa"].get("pedidos", []))
                w.sugestoes[0].invoke()
                registro["campo"] = w.campo.get()
                ate(lambda: registro["caixa"].get("pedidos") and self.botao_livre(w), perigoso)

            def perigoso():
                w.campo.insert(0, "ollama")
                registro["ollama"] = self.nomes(w)[0]
                w.sugestoes[0].invoke()  # pede o segundo clique, como no menu
                registro["avisou"] = w.estado["montando"].confirmar
                registro["escondeu"] = self.nomes(w)
                registro["pedidos"] = list(registro["caixa"]["pedidos"])
                w.raiz.destroy()

            ate(lambda: self.botao_livre(w) and self.nomes(w), iniciar)

        r = self.rodar(roteiro, NucleoEco)
        self.assertEqual(r["vazio"], list(B.ATALHOS))
        self.assertEqual((r["som"][0], r["sem_clique"], r["campo"]), ("Conferir o som", [], ""))
        self.assertEqual(r["ollama"], "Usar a IA da internet (Ollama)")
        self.assertTrue(r["avisou"])
        self.assertEqual((r["escondeu"], r["pedidos"]), ([], ["audio"]))

    def test_seta_repete_o_pedido_sem_enviar_e_a_tela_limpa_esquece(self):
        def roteiro(w, ate, registro):
            def pedir(texto, n, depois):
                w.campo.insert(0, texto)
                w.enviar.invoke()
                ate(lambda: len(registro["caixa"].get("pedidos", [])) == n and self.botao_livre(w), depois)

            def fim():
                visto = []
                for passo in (1, 1, 1, -1, -1):
                    w.andar_nos_pedidos(passo)
                    visto.append(w.campo.get())
                registro["visto"], registro["pedidos"] = visto, list(registro["caixa"]["pedidos"])
                w.limpar_tela("Conversa anterior escondida")
                w.andar_nos_pedidos(1)
                registro["depois_de_limpar"] = w.campo.get()
                w.raiz.destroy()

            ate(lambda: self.botao_livre(w), lambda: pedir("um", 1, lambda: pedir("dois", 2, fim)))

        r = self.rodar(roteiro, NucleoEco)
        self.assertEqual(r["visto"], ["dois", "um", "um", "dois", ""])
        self.assertEqual(r["pedidos"], ["um", "dois"])
        self.assertEqual(r["depois_de_limpar"], "")

    def test_com_autorizacao_aberta_nao_ha_sugestao_e_a_resposta_nao_entra_na_lista(self):
        def roteiro(w, ate, registro):
            def iniciar():
                w.campo.insert(0, "x")
                w.enviar.invoke()
                ate(lambda: w.aprovacao() is not None, aberta)

            def aberta():
                w.campo.insert(0, "som")
                registro["sugestoes"] = self.nomes(w)
                w.sugestoes[0].invoke()  # nada acontece
                w.recusar_aprovacao()
                ate(lambda: "resposta" in registro["caixa"], fim)

            def fim():
                registro["lista"] = list(w.estado["pedidos"])
                w.raiz.destroy()

            ate(lambda: self.botao_livre(w), iniciar)

        r = self.rodar(roteiro, NucleoPortao)
        self.assertEqual(r["sugestoes"], [])
        self.assertEqual(r["caixa"], {"resposta": ""})
        self.assertEqual(r["lista"], ["x"])

    def test_tema_e_tamanho_da_letra_mudam_na_hora(self):
        def roteiro(w, ate, registro):
            def iniciar():
                antes, nome = str(w.tela["background"]), w.tema.nome
                w.botao_tema.invoke()
                registro["cores"] = (antes, str(w.tela["background"]))
                registro["tema"] = (nome, w.tema.nome)
                for _ in range(40):
                    w.tema.mudar_letra(1)
                registro["maior"] = w.tema.letra
                for _ in range(40):
                    w.tema.mudar_letra(-1)
                registro["menor"] = w.tema.letra
                w.raiz.destroy()

            ate(lambda: self.botao_livre(w), iniciar)

        r = self.rodar(roteiro, NucleoEco)
        self.assertNotEqual(*r["cores"])
        self.assertNotEqual(*r["tema"])
        self.assertEqual((r["menor"], r["maior"]), (aparencia.LETRA_MIN, aparencia.LETRA_MAX))


if __name__ == "__main__":
    unittest.main()
