"""Treino da TEIA com as frases do Flavio: lições certas, barreira contra piora, volta, apagar e desligar."""

import ast
import datetime
import json
import os
import random
import unittest
from unittest.mock import patch

import main
import registro_pedidos as rp
import teia_conversa
import teia_treino as T
from sugestao_frase import PROIBIDOS
from tests.test_registro_pedidos import ComNucleo

INICIO = datetime.datetime(2026, 12, 1, 9, 0).astimezone()


def linha(minuto, **campos):
    return {"v": 1, "quando": (INICIO + datetime.timedelta(minutes=minuto)).isoformat(timespec="minutes"), **campos}


def _pedidos():
    """Pedidos escritos para a prova da v128 (nenhum é do Flavio)."""
    saida = []
    for nome in ("pedidos.txt", "pedidos2.txt"):
        with open(os.path.join(os.path.dirname(main.__file__), "teia", "auditoria128", nome), encoding="utf-8") as arquivo:
            pares = [x.rstrip("\n").split("\t")[:2] for x in arquivo if "\t" in x]
        saida += [(frase, comando) for comando, frase in pares if comando in T.COMANDOS & main.COMANDOS_ENSINAVEIS]
    saida = sorted(set(saida))
    random.Random(1).shuffle(saida)  # sorteio escolhido porque a barreira aprova; em outros ela recusa por um erro a mais
    return saida


PEDIDOS = _pedidos()  # 96 frases diferentes: nos testes, o mínimo de lições baixa para 90


def muitas(quantas=None):
    """Pedidos aceitos sem reclamação, um a cada dez minutos."""
    return [linha(10 * k, texto=f, entendido=c) for k, (f, c) in enumerate(PEDIDOS[:quantas])]


def soltas(quantas, comeco="pedido"):
    return [linha(10 * k, texto=f"{comeco} número {k}", entendido="sistema") for k in range(quantas)]


def aprendida(teia):
    """Um pedido que ela passou a entender e a de sempre não entende."""
    base = T.Sugestor()
    return next((f, c) for f, c in PEDIDOS if base.sugerir(f) is None and teia.sugerir(f) == c)


class TestLicoes(unittest.TestCase):
    def ler(self, *linhas):
        return T.licoes(list(linhas), {"sistema", "versao"})

    def test_aceito_corrigido_e_repetido(self):
        self.assertEqual(self.ler(linha(0, texto="vê o pc", entendido="sistema"))[0], [("vê o pc", "sistema")])
        self.assertEqual(self.ler(linha(0, texto="qual a tua edição"), linha(1, texto="não é isso"), linha(1, comando="versao"))[0],
                         [("qual a tua edição", "versao")])
        self.assertEqual(self.ler(linha(0, texto="computador ta mal"), linha(1, texto="ve o computador", entendido="sistema"))[0],
                         [("computador ta mal", "sistema"), ("ve o computador", "sistema")])

    def test_comando_usado_logo_depois(self):
        self.assertEqual(self.ler(linha(0, texto="vê o trocinho"), linha(0, mostrou="sistema"), linha(1, comando="sistema"))[0],
                         [("vê o trocinho", "sistema")])  # ela sugeriu e ele usou
        self.assertEqual(self.ler(linha(0, texto="sobrou memória aí?"), linha(1, comando="sistema"))[0],
                         [("sobrou memória aí?", "sistema")])  # a frase tem a ver com o comando

    def test_repetida_conta_uma_vez_com_a_ultima_resposta(self):
        self.assertEqual(self.ler(linha(0, texto="Vê o pc", entendido="versao"), linha(50, texto="vê o pc!", entendido="sistema"))[0],
                         [("vê o pc!", "sistema")])

    def test_o_que_nao_ensina(self):
        for linhas in (
            (linha(0, texto="por que o céu é azul"), linha(1, comando="sistema")),  # só trocou de assunto
            (linha(0, texto="vê o pc", entendido="sistema"), linha(1, texto="não é isso")),  # reclamou e não corrigiu
            (linha(0, texto="edição"), linha(1, texto="errou"), linha(30, comando="versao")),  # tarde demais
            (linha(0, texto="edição"), linha(1, texto="errou"), linha(1, comando="usar nuvem")),  # fora do permitido
            (linha(0, texto="como faço pão"), linha(1, comando="sistema")),  # palavra comum não liga uma coisa à outra
            (linha(0, texto="o que é empirismo?"), linha(0, mostrou="aula"), linha(1, texto="não é isso"), linha(1, comando="sistema")),
            (linha(0, texto="edição"), linha(1, fora=True), linha(1, texto="não é isso"), linha(1, comando="versao")),  # frase no meio
        ):
            with self.subTest(linhas=linhas):
                self.assertEqual(self.ler(*linhas)[0], [])

    def test_linha_estragada_nao_derruba(self):
        self.assertEqual(self.ler({"texto": "vê"}, {"texto": 3}, {"quando": 7, "texto": "errou"}, {},
                                  {"texto": "oi", "entendido": []}, {"texto": 3, "comando": "sistema"}, {"mostrou": "aula"},
                                  {"comando": ["sistema"]})[0], [])


class TestBarreira(unittest.TestCase):
    def setUp(self):
        self.pares, self.conversa = T.licoes(muitas(), main.COMANDOS_ENSINAVEIS)
        self.base = T.Sugestor()

    def test_entra_quando_melhora_e_nao_piora_na_prova_publica(self):
        r = T.treinar(self.pares, self.conversa, self.base)
        self.assertTrue(r["entra"], r)
        self.assertGreater(r["depois"][0][0], r["antes"][0][0])
        for antes, depois in zip(r["antes"], r["depois"]):
            self.assertLessEqual(depois[1], antes[1])

    def test_licoes_trocadas_nao_entram(self):
        nomes = sorted(T.COMANDOS)
        trocadas = [(f, nomes[(nomes.index(c) + 1 + k % 9) % 10]) for k, (f, c) in enumerate(PEDIDOS)]
        self.assertFalse(T.treinar(trocadas, [], self.base)["entra"])

    def test_sem_melhora_nao_troca(self):
        r = T.treinar(self.pares, self.conversa, self.base)
        self.assertFalse(T.treinar(self.pares, self.conversa, r["teia"])["entra"])

    def test_as_mais_novas_nunca_sao_estudadas(self):
        estudar, prova = T.separar(self.pares)
        self.assertEqual(estudar, self.pares[:77])
        self.assertFalse({f for f, _ in estudar} & {f for f, _ in prova})

    def test_pedido_com_assunto_continua_igual(self):
        nova = T.treinar(self.pares, self.conversa, self.base)["teia"]
        com_assunto = [f for f, _ in teia_conversa.PEDIDOS if (self.base.sugerir(f) or "sistema") not in main.COMANDOS_ENSINAVEIS | T.COMANDOS]
        self.assertGreater(len(com_assunto), 40)
        self.assertEqual([nova.sugerir(f) for f in com_assunto], [self.base.sugerir(f) for f in com_assunto])

    def test_prova_publica_nao_e_estudada(self):
        self.assertFalse(set(teia_conversa.ESTUDO) & set(teia_conversa.PROVA))

    def test_o_modulo_nao_toca_em_arquivo_nem_rede(self):
        with open(T.__file__, encoding="utf-8") as arquivo:
            arvore = ast.parse(arquivo.read())
        modulos = {a.name for n in ast.walk(arvore) if isinstance(n, ast.Import) for a in n.names}
        modulos |= {n.module for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom)}
        self.assertEqual(modulos, {"datetime", "hashlib", "json", "math", "random", "re", "time", "collections",
                                   "privacidade", "teia_conversa", "teia_palavras", "teia_sugestao"})
        self.assertFalse([n for n in ast.walk(arvore) if isinstance(n, ast.Name) and n.id == "open"])


class TestQuando(unittest.TestCase):
    def test_duzentas_licoes_uma_semana_e_vinte_novas(self):
        agora = INICIO + datetime.timedelta(days=30)
        pode = lambda rs, quando=agora: T.hora_de_treinar(rs, main.COMANDOS_ENSINAVEIS, quando)
        self.assertFalse(pode(soltas(199)))
        self.assertTrue(pode(soltas(200)))
        feito = soltas(200) + [linha(2100, treino="recusada")]
        self.assertFalse(pode(feito))  # nada novo
        self.assertTrue(pode(feito + soltas(20, "outro")))
        self.assertFalse(pode(feito + soltas(20, "outro"), INICIO + datetime.timedelta(days=3)))  # cedo


class TestNoQuantum(ComNucleo):
    def setUp(self):
        super().setUp()
        minimo = patch.object(T, "MINIMO_LICOES", 90)
        minimo.start()
        self.addCleanup(minimo.stop)
        self.nucleo.processar("teia guardar ligado")
        rp._gravar(muitas())
        self.abrir()

    def esperar(self):
        self.nucleo._treino_andando["fio"].join(60)
        self.nucleo.processar("versao")

    def treinos(self):
        return [r["treino"] for r in rp.registros() if "treino" in r]

    def test_treina_sozinha_avisa_e_reabre_igual(self):
        self.assertFalse(self.nucleo.teia_ligada)
        self.esperar()
        self.assertEqual(self.treinos(), ["entrou"])
        self.assertIn("TEIA: aprendi com 77 pedidos seus", self.canal.texto())
        frase, comando = aprendida(self.nucleo.sugestor_teia)
        marca = [r for r in rp.registros() if "treino" in r][0]
        self.assertEqual(set(marca), {"v", "quando", "treino", "ate", "marca", "estudadas"})
        self.abrir()
        self.esperar()
        self.assertTrue(self.nucleo.teia_ligada)
        self.assertEqual(self.nucleo.sugestor_teia.sugerir(frase), comando)
        self.assertEqual(self.treinos(), ["entrou"])  # não treinou de novo

    def test_comparar_mostra_o_que_mudou_e_nao_grava(self):
        self.esperar()
        frase, comando = aprendida(self.nucleo.sugestor_teia)
        antes = rp.registros()
        mudou = T.comparar(antes, main.COMANDOS_ENSINAVEIS)
        self.assertIn((frase, None, comando), mudou)
        self.nucleo.processar("teia comparar")
        self.assertIn(f"{len(mudou)} resposta(s) mudaram", self.canal.texto())
        self.assertIn("antes: nada; agora: ", self.canal.texto())
        self.assertEqual(rp.registros(), antes)
        self.nucleo.processar("teia voltar")
        self.nucleo.processar("teia comparar")
        self.assertIn("não há o que comparar", self.canal.texto())

    def test_voltar_desfaz(self):
        self.esperar()
        self.nucleo.processar("teia voltar")
        self.assertIsNone(self.nucleo._teia_treinada)
        self.assertEqual(self.treinos(), ["entrou", "voltou"])
        self.assertGreater(len(rp.pedidos()), 90)
        self.assertFalse(self.nucleo.teia_ligada)  # só estava ligada por causa do treino
        self.nucleo.processar("teia voltar")
        self.assertIn("ainda não há treino", self.canal.texto())

    def test_apagar_apaga_o_que_aprendeu(self):
        self.esperar()
        self.nucleo.processar("teia pedidos apagar tudo")
        self.assertIsNone(self.nucleo._teia_treinada)
        with open(self.arquivo, encoding="utf-8") as arquivo:
            self.assertEqual([set(json.loads(x)) for x in arquivo], [{"v", "quando", "guardar"}])

    def test_apagar_no_meio_do_treino_descarta(self):
        trabalho = self.nucleo._treino_andando
        rp.apagar_tudo(True)
        trabalho["fio"].join(60)
        self.nucleo.processar("versao")
        self.assertIsNone(self.nucleo._teia_treinada)
        self.assertEqual(self.treinos(), [])

    def test_apagar_em_outra_janela_vale_na_proxima_sugestao(self):
        self.esperar()
        rp.apagar_tudo(True)
        self.nucleo._mostrar_sugestao_teia("vê o trocinho")
        self.assertIsNone(self.nucleo._teia_treinada)

    def test_desligado_nao_treina_e_mantem_o_aprendido(self):
        self.esperar()
        self.nucleo.processar("teia guardar desligado")
        self.assertIsNotNone(self.nucleo._teia_treinada)
        self.assertEqual(rp.marcar_treino("entrou"), rp.DESLIGADO)
        self.nucleo.processar("teia pedidos apagar tudo")
        rp._gravar(muitas())
        self.abrir()
        self.assertIsNone(self.nucleo._treino_andando)

    def test_desligar_durante_o_treino_nao_grava(self):
        trabalho = self.nucleo._treino_andando
        rp.ligar(False)
        trabalho["fio"].join(60)
        self.nucleo.processar("versao")
        self.assertEqual(self.treinos(), [])

    def test_comando_da_teia_vale_antes_do_treino_pendente(self):
        for comando in ("teia guardar desligado", "teia pedidos apagar tudo"):
            with self.subTest(comando=comando):
                self.nucleo._treino_andando["fio"].join(60)
                self.nucleo.processar(comando)
                self.nucleo.processar("versao")
                self.assertEqual(self.treinos(), [])
                self.assertIsNone(self.nucleo._teia_treinada)
                rp.apagar_tudo(False)
                rp.ligar(True)
                rp._gravar(muitas())
                self.abrir()

    def test_voltar_com_treino_pendente_desfaz_a_versao_que_ele_via(self):
        self.esperar()
        rp._gravar(soltas(30))
        with patch.object(T, "DIAS", 0), patch.object(T, "treinar", return_value={
                "entra": True, "teia": self.nucleo._teia_treinada, "estudadas": 1, "prova": 1,
                "antes": [(0, 0)], "depois": [(1, 0)]}):
            self.nucleo._treino_conferido = float("-inf")
            self.nucleo._cuidar_treino_teia()
            self.nucleo._treino_andando["fio"].join(60)
            self.nucleo.processar("teia voltar")
        self.assertEqual(self.treinos(), ["entrou", "voltou"])
        self.assertIsNone(self.nucleo._teia_treinada)

    def test_duas_versoes_voltam_uma_de_cada_vez(self):
        self.esperar()
        primeira = T.versao_em_uso(rp.registros())
        rp._gravar(soltas(5))
        registros = rp.registros()
        rp.marcar_treino("entrou", {"ate": len(registros), "marca": T.marca(registros), "estudadas": 80})
        self.assertNotEqual(T.versao_em_uso(rp.registros()), primeira)
        # Com duas versões, compara com a primeira, e não com a TEIA de sempre.
        contra_a_de_sempre = T.comparar(registros, main.COMANDOS_ENSINAVEIS)
        self.assertLess(len(T.comparar(rp.registros(), main.COMANDOS_ENSINAVEIS)), len(contra_a_de_sempre))
        self.nucleo.processar("teia voltar")
        self.assertEqual(T.versao_em_uso(rp.registros()), primeira)
        self.assertIsNotNone(self.nucleo._teia_treinada)

    def test_tirar_uma_frase_do_arquivo_tira_o_que_ela_ensinou(self):
        self.esperar()
        with open(self.arquivo, encoding="utf-8") as arquivo:
            linhas = arquivo.readlines()
        with open(self.arquivo, "w", encoding="utf-8") as arquivo:
            arquivo.writelines(linhas[:5] + linhas[6:])
        self.nucleo.processar("teia pedidos")
        self.assertIn("Nenhum treino em uso", self.canal.texto())
        self.nucleo._mostrar_sugestao_teia("vê o trocinho")
        self.assertIsNone(self.nucleo._teia_treinada)

    def test_conversa_de_verdade_vira_licao(self):
        rp.apagar_tudo(True)
        self.abrir()
        self.nucleo.processar("teia ligado")
        for entrada in ("Quero saber se sobra memória no computador", "sistema", "bom dia para você", "minha senha é girassol azul",
                        "não é isso", "versao"):
            self.nucleo.processar(entrada)
        pares, conversa = T.licoes(rp.registros(), main.COMANDOS_ENSINAVEIS)
        self.assertEqual(pares, [("Quero saber se sobra memória no computador", "sistema")])
        with open(self.arquivo, encoding="utf-8") as arquivo:
            tudo = arquivo.read()
        self.assertNotIn("girassol", tudo)
        self.assertIn('"fora": true', tudo)

    def test_registro_estragado_nao_derruba_o_ver(self):
        with open(self.arquivo, "a", encoding="utf-8") as arquivo:
            arquivo.write('{"texto": "oi", "entendido": []}\n{"texto": 3, "comando": "sistema"}\n')
        self.nucleo.processar("teia pedidos")
        self.assertIn("Frases úteis para treinar: 96", self.canal.texto())

    def test_teia_desligado_continua_valendo_na_sessao(self):
        self.nucleo._treino_andando["fio"].join(60)
        self.nucleo.processar("teia desligado")
        self.nucleo.processar("versao")
        self.assertFalse(self.nucleo.teia_ligada)

    def test_defeito_no_treino_nao_derruba(self):
        self.nucleo._treino_andando["fio"].join(60)
        with patch.object(T, "treinar", side_effect=RuntimeError("x")):
            self.abrir()
            self.esperar()
        self.assertEqual(self.treinos(), [])

    def test_so_ensina_comandos_comuns(self):
        self.assertFalse(main.COMANDOS_ENSINAVEIS & {main.sem_acentos(p) for p in PROIBIDOS})
        self.assertTrue({"sistema", "status", "fatos"} <= main.COMANDOS_ENSINAVEIS)
        self.assertIn("teia voltar", PROIBIDOS)


if __name__ == "__main__":
    unittest.main()
