"""P1: filtro de dado sensível nas consultas externas (`pesquisar`, `wikipedia`, `artigos`).

Regras provadas aqui (privacidade, governa o sistema; ver PROJETO.md):
- `privacidade.motivo_bloqueio_consulta_externa` é pura: devolve um motivo curto (que
  nunca repete o dado) para CPF, e-mail, telefone com DDD, chave/senha/token, caminho
  local e nome ou fato salvo; números científicos, datas e CAS passam;
- os três caminhos (comando exato, frase normal da I2b/A2 e passo do planejador) passam
  pelo mesmo ponto (`Nucleo._consulta_tem_dado_sensivel`) ANTES do portão: com motivo,
  nada de proposta, simulação, s/n, rede, auditoria nem gravação em disco.
"""

import ast
import inspect
import os
import textwrap
import unittest
from pathlib import Path
from unittest.mock import patch

import main
import planejador
import privacidade
from privacidade import motivo_bloqueio_consulta_externa
from tests.test_item11b2_ligacao import BaseNucleo

RAIZ_REAL = Path(__file__).resolve().parent.parent

FATOS_COM_NOME = {"usuario": {"nome": "Flávio Augusto Silva", "cidade": "Campinas"}}

# (consulta, motivo esperado)
BLOQUEIAM = (
    ("cpf 123.456.789-09", privacidade.MOTIVO_CONSULTA_CPF),
    ("dono do 12345678909", privacidade.MOTIVO_CONSULTA_CPF),
    ("１２３.４５６.７８９-０９", privacidade.MOTIVO_CONSULTA_CPF),
    ("quem é fulano@exemplo.com.br", privacidade.MOTIVO_CONSULTA_EMAIL),
    ("(11) 98765-4321 de quem é", privacidade.MOTIVO_CONSULTA_TELEFONE),
    ("11 98765-4321", privacidade.MOTIVO_CONSULTA_TELEFONE),
    ("+55 19 3456-7890", privacidade.MOTIVO_CONSULTA_TELEFONE),
    ("gsk_AbCdEf1234567890", privacidade.MOTIVO_CONSULTA_CHAVE),
    ("tvly-dev-abc12345xyz", privacidade.MOTIVO_CONSULTA_CHAVE),
    ("erro com sk-proj-abcdefgh123", privacidade.MOTIVO_CONSULTA_CHAVE),
    ("senha: banana", privacidade.MOTIVO_CONSULTA_CHAVE),
    ("minha senha é abc123!", privacidade.MOTIVO_CONSULTA_CHAVE),
    ("token abc123def456ghi", privacidade.MOTIVO_CONSULTA_CHAVE),
    ("api_key=xyz", privacidade.MOTIVO_CONSULTA_CHAVE),
    (r"erro em C:\Users\flavi\Documentos\notas.txt", privacidade.MOTIVO_CONSULTA_CAMINHO),
    ("arquivo c:/users/flavi/x", privacidade.MOTIVO_CONSULTA_CAMINHO),
    (r"\\servidor\pasta compartilhada", privacidade.MOTIVO_CONSULTA_CAMINHO),
    (r"%USERPROFILE%\Desktop", privacidade.MOTIVO_CONSULTA_CAMINHO),
    # Formatos que escapavam (revisão independente, M3 e M4).
    ("cpf 123.456.789–09", privacidade.MOTIVO_CONSULTA_CPF),  # travessão (en dash)
    ("cpf 123 456 789 09", privacidade.MOTIVO_CONSULTA_CPF),
    ("cpf 123.456.789.09", privacidade.MOTIVO_CONSULTA_CPF),
    ("(11) 98765–4321", privacidade.MOTIVO_CONSULTA_TELEFONE),
    ("cpf 123.456.789−09", privacidade.MOTIVO_CONSULTA_CPF),  # sinal de menos
    ("(11) 9 8765-4321", privacidade.MOTIVO_CONSULTA_TELEFONE),
    ("11 9 8765 4321", privacidade.MOTIVO_CONSULTA_TELEFONE),
    ("011 98765-4321", privacidade.MOTIVO_CONSULTA_TELEFONE),
    ("(011) 3456-7890", privacidade.MOTIVO_CONSULTA_TELEFONE),
    ("de quem é 98765-4321", privacidade.MOTIVO_CONSULTA_TELEFONE),
    ("11987654321", privacidade.MOTIVO_CONSULTA_TELEFONE),
    ("minha senha do banco é abc12345", privacidade.MOTIVO_CONSULTA_CHAVE),
    ("my password is Hunter2!", privacidade.MOTIVO_CONSULTA_CHAVE),
    ("a chave da api é a1b2c3d4e5f6g7h8", privacidade.MOTIVO_CONSULTA_CHAVE),
    ("chave pix 123e4567-e89b-12d3-a456-426614174000", privacidade.MOTIVO_CONSULTA_CHAVE),
    ("token: abc123", privacidade.MOTIVO_CONSULTA_CHAVE),
)

BLOQUEIAM_COM_NOME = (
    "Flávio Augusto Silva",
    "flavio",          # palavra do nome sozinha, sem acento
    "SILVA genealogia",
    "Fla\u200bvio",     # invisível no meio do nome
    "clima em campinas",  # fato salvo
)

PASSAM = (
    "constante de Avogadro 6,022e23",
    "velocidade da luz 299 792 458 m/s",
    "299792458",
    "pi 3,14159",
    "3.14159265358979",
    "constante de Planck 6,62607015e-34",
    "0,000123456789",
    "eclipse de 25/10/2026",
    "2026-10-25",
    "água CAS 7732-18-5",
    "Primeira Guerra 1914-1918",
    "guerra 1939 1945",
    "ISBN 978-85-359-0277-5",
    "DOI 10.1038/nature12373",
    "token ERC-20",
    "chave de fenda",
    "palavra-chave em artigos",
    "chave RSA-2048",
    "senha forte",
    "o que é o CPF",
    "história do telefone celular",
    "razão C:N do solo",
    "https://pt.wikipedia.org/wiki/Átomo",
    "efeito fotoelétrico",
    "pH 7,4",
    "1.000.000 de habitantes",
    # Falsos positivos apontados pela revisão independente (M1 e M2).
    "como escolher uma senha segura?",
    "senha forte!",
    "melhor password manager?",
    "palavra-chave: fotossíntese",
    "token: definição",
    "1000000000",
    "2147483647",
    "4294967296",
    "ISBN 8535902775",
    "timestamp 1730000000",
    "top 10 1990-2000",
    "anos 20 1920-1929",
    "capítulo 12 1914-1918",
)


class TestFuncaoPura(unittest.TestCase):
    def test_bloqueiam_com_o_motivo_certo(self):
        self.assertGreaterEqual(len(BLOQUEIAM), 10)
        for consulta, motivo in BLOQUEIAM:
            with self.subTest(consulta=consulta):
                self.assertEqual(motivo_bloqueio_consulta_externa({}, consulta), motivo)

    def test_nome_e_fatos_salvos_bloqueiam_pela_comparacao_rigida(self):
        for consulta in BLOQUEIAM_COM_NOME:
            with self.subTest(consulta=consulta):
                self.assertEqual(
                    motivo_bloqueio_consulta_externa(FATOS_COM_NOME, consulta),
                    privacidade.MOTIVO_CONSULTA_DADO_PESSOAL,
                )
        # Nome de uma palavra só, com 2 letras, vale inteiro.
        self.assertEqual(
            motivo_bloqueio_consulta_externa({"usuario": {"nome": "Zé"}}, "zé pelintra"),
            privacidade.MOTIVO_CONSULTA_DADO_PESSOAL,
        )
        # Sem nome salvo, as mesmas palavras passam.
        self.assertIsNone(motivo_bloqueio_consulta_externa({}, "Silva genealogia"))

    def test_numeros_cientificos_e_termos_comuns_passam(self):
        self.assertGreaterEqual(len(PASSAM), 10)
        for consulta in PASSAM:
            with self.subTest(consulta=consulta):
                self.assertIsNone(motivo_bloqueio_consulta_externa(FATOS_COM_NOME, consulta))

    def test_o_motivo_nunca_repete_o_dado(self):
        motivos = {
            privacidade.MOTIVO_CONSULTA_DADO_PESSOAL, privacidade.MOTIVO_CONSULTA_CPF,
            privacidade.MOTIVO_CONSULTA_EMAIL, privacidade.MOTIVO_CONSULTA_TELEFONE,
            privacidade.MOTIVO_CONSULTA_CHAVE, privacidade.MOTIVO_CONSULTA_CAMINHO,
        }
        self.assertFalse(any(any(c.isdigit() for c in m) for m in motivos))
        for consulta, _ in BLOQUEIAM:
            motivo = motivo_bloqueio_consulta_externa({}, consulta)
            self.assertIn(motivo, motivos)
            for pedaco in consulta.split():
                if not pedaco.isalpha():  # o dado em si (dígitos, @, barras, símbolos)
                    self.assertNotIn(pedaco.casefold(), motivo.casefold())

    def test_entrada_que_nao_e_texto_nao_quebra(self):
        for valor in (None, 123, b"cpf", ["x"]):
            self.assertIsNone(motivo_bloqueio_consulta_externa(FATOS_COM_NOME, valor))
        self.assertIsNone(motivo_bloqueio_consulta_externa(None, "efeito fotoelétrico"))

    def test_e_pura_sem_disco_nem_rede(self):
        with patch("builtins.open", side_effect=AssertionError("abriu arquivo")), \
                patch("os.makedirs", side_effect=AssertionError("criou pasta")):
            for consulta, _ in BLOQUEIAM:
                motivo_bloqueio_consulta_externa(FATOS_COM_NOME, consulta)
        arvore = ast.parse(textwrap.dedent(inspect.getsource(motivo_bloqueio_consulta_externa)))
        nomes = {n.id for n in ast.walk(arvore) if isinstance(n, ast.Name)}
        self.assertFalse(nomes & {"open", "httpx", "ollama", "requests", "escrever", "print"})


# Consultas sensíveis por caminho: (frase digitada, comando).
COMANDOS_EXATOS = (
    ("pesquisar dono do cpf 123.456.789-09", "pesquisar"),
    ("wikipedia fulano@exemplo.com", "wikipedia"),
    ("artigos token abc123def456ghi", "artigos"),
)
DADO_DE_CADA = ("123.456.789-09", "fulano@exemplo.com", "abc123def456ghi")


class TestOsTresCaminhos(BaseNucleo):
    def conferir_bloqueio(self, nucleo, canal, dado):
        self.assertEqual(self.chamadas_de_rede(), 0)
        self.assertEqual(canal.perguntas, [])          # nada de s/n
        self.assertEqual(self.tela_do_portao, [])      # nada de simulação
        self.assertEqual(self.auditoria(), [])         # nada no disco
        tela = canal.texto()
        self.assertIn("nada foi enviado", tela)
        self.assertIn("Reescreva sem o dado", tela)
        self.assertNotIn(dado, tela)
        self.assertNotIn("→ Proposta", tela)
        self.assertEqual(sorted(os.listdir("dados")), [os.path.basename(main.FACTS_FILE)])

    def test_comando_exato_recusa_antes_do_portao(self):
        for (frase, _), dado in zip(COMANDOS_EXATOS, DADO_DE_CADA):
            with self.subTest(frase=frase):
                nucleo, canal = self.abrir(["s"])
                with patch.object(nucleo.portao, "propor") as propor:
                    nucleo.processar(frase)
                propor.assert_not_called()
                self.conferir_bloqueio(nucleo, canal, dado)

    def test_frase_normal_da_pesquisa_web_i2b_recusa_antes_do_portao(self):
        nucleo, canal = self.abrir(["s"])
        with patch.object(nucleo.portao, "propor") as propor:
            nucleo.processar("pesquise o dono do telefone (11) 98765-4321")
        propor.assert_not_called()
        self.conferir_bloqueio(nucleo, canal, "98765-4321")

    def test_frase_normal_da_a2_recusa_antes_do_portao(self):
        nucleo, canal = self.abrir(["s"])
        with patch.object(nucleo.portao, "propor") as propor:
            nucleo.processar("o que a wikipédia diz sobre fulano@exemplo.com?")
        propor.assert_not_called()
        self.conferir_bloqueio(nucleo, canal, "fulano@exemplo.com")

    def test_passo_do_planejador_recusa_antes_do_portao(self):
        casos = (
            planejador.Passo("pesquisar", (("consulta", r"erro em C:\Users\flavi\x.txt"),)),
            planejador.Passo("wikipedia", (("termo", "cpf 123.456.789-09"),)),
            planejador.Passo("artigos", (("termo", "senha: banana"),)),
        )
        for passo in casos:
            with self.subTest(passo=passo):
                nucleo, canal = self.abrir(["s"])
                with main.usar_canal(canal), patch.object(nucleo.portao, "propor") as propor:
                    self.assertFalse(nucleo._executar_passo(passo, "pedido"))
                propor.assert_not_called()
                self.conferir_bloqueio(nucleo, canal, passo.argumentos[0][1])

    def test_nome_salvo_tambem_bloqueia(self):
        nucleo, canal = self.abrir(["s"])
        nucleo.fatos["usuario"]["nome"] = "Flávio Augusto Silva"
        with patch.object(nucleo.portao, "propor") as propor:
            nucleo.processar("wikipedia Flavio")
        propor.assert_not_called()
        self.conferir_bloqueio(nucleo, canal, "Flavio")

    def test_cada_caminho_passa_pelo_ponto_comum(self):
        caminhos = (
            ("pesquisar efeito fotoelétrico", "pesquisar"),
            ("wikipedia átomo", "wikipedia"),
            ("artigos fotossíntese", "artigos"),
            ("pesquise quem descobriu o elétron", "pesquisar"),
            ("o que a wikipédia diz sobre buracos negros?", "wikipedia"),
        )
        for frase, comando in caminhos:
            with self.subTest(frase=frase):
                nucleo, canal = self.abrir(["s"])
                with patch.object(
                    nucleo, "_consulta_tem_dado_sensivel",
                    wraps=nucleo._consulta_tem_dado_sensivel,
                ) as filtro:
                    nucleo.processar(frase)
                self.assertTrue(filtro.called)
                self.assertEqual(filtro.call_args.args[0], comando)
                self.assertEqual(self.chamadas_de_rede(), 1)  # limpa: segue pelo portão
        nucleo, canal = self.abrir(["s"])
        passo = planejador.Passo("artigos", (("termo", "fotossíntese"),))
        with main.usar_canal(canal), patch.object(
            nucleo, "_consulta_tem_dado_sensivel", wraps=nucleo._consulta_tem_dado_sensivel,
        ) as filtro:
            self.assertTrue(nucleo._executar_passo(passo, "pedido"))
        self.assertEqual(filtro.call_args.args, ("artigos", "fotossíntese"))

    def test_consulta_limpa_com_numero_cientifico_vai_ao_portao(self):
        nucleo, canal = self.abrir(["s"])
        with patch.object(nucleo.portao, "propor", wraps=nucleo.portao.propor) as propor:
            nucleo.processar("pesquisar constante de Avogadro 6,022e23")
        propor.assert_called_once()
        self.assertEqual(canal.perguntas, ["Executar? (s/n): "])
        self.assertEqual(self.busca.call_count, 1)

    def test_a_trava_tambem_vale_dentro_de_propor_leitura_externa(self):
        nucleo, canal = self.abrir(["s"])
        with main.usar_canal(canal), patch.object(nucleo.portao, "propor") as propor:
            nucleo._propor_leitura_externa("wikipedia", "cpf 123.456.789-09")
        propor.assert_not_called()
        self.conferir_bloqueio(nucleo, canal, "123.456.789-09")

    def test_frase_da_a2_buscar_na_web_recusa_antes_do_portao(self):
        nucleo, canal = self.abrir(["s"])
        with patch.object(nucleo.portao, "propor") as propor:
            nucleo.processar("buscar na web cpf 123.456.789-09")
        propor.assert_not_called()
        self.conferir_bloqueio(nucleo, canal, "123.456.789-09")

    def test_com_o_portao_de_verdade_nada_aparece_nem_e_auditado(self):
        for frase, _ in COMANDOS_EXATOS:
            with self.subTest(frase=frase):
                nucleo, canal = self.abrir(["s"])
                nucleo.processar(frase)  # portão real, sem mock
                self.assertEqual(self.tela_do_portao, [])
                self.assertEqual(self.auditoria(), [])
                self.assertEqual(self.chamadas_de_rede(), 0)
                self.assertEqual(canal.perguntas, [])

    def test_texto_muito_longo_nao_trava(self):
        import time
        inicio = time.perf_counter()
        motivo_bloqueio_consulta_externa(FATOS_COM_NOME, "a" * 100_000)
        motivo_bloqueio_consulta_externa(FATOS_COM_NOME, "a." * 50_000)
        self.assertLess(time.perf_counter() - inicio, 5)

    def test_cve_nao_passa_pelo_filtro_de_texto(self):
        nucleo, canal = self.abrir(["s"])
        self.assertFalse(nucleo._consulta_tem_dado_sensivel("cve", "CVE-2021-44228"))
        nucleo.processar("cve CVE-2021-44228")
        self.assertEqual(self.cve, ["CVE-2021-44228"])


class TestOrdemNoCodigo(unittest.TestCase):
    """O filtro vem antes da proposta na tela e antes de `portao.propor`."""

    def posicoes(self, funcao, *trechos):
        # A última ocorrência: no `_tratar_proposta`, a proposta de nível 1 (local) vem antes.
        fonte = inspect.getsource(funcao)
        return [fonte.rindex(t) for t in trechos]

    def test_no_tratar_proposta_o_filtro_vem_antes_da_proposta(self):
        filtro, proposta, portao = self.posicoes(
            main.Nucleo._tratar_proposta, "_consulta_tem_dado_sensivel",
            'escrever(f"→ Proposta', "_propor_leitura_externa(",
        )
        self.assertLess(filtro, proposta)
        self.assertLess(filtro, portao)

    def test_no_propor_leitura_externa_o_filtro_vem_antes_do_portao(self):
        filtro, portao = self.posicoes(
            main.Nucleo._propor_leitura_externa, "_consulta_tem_dado_sensivel",
            "self.portao.propor(",
        )
        self.assertLess(filtro, portao)

    def test_comandos_filtrados(self):
        self.assertEqual(
            main._COMANDOS_COM_FILTRO_SENSIVEL, frozenset({"pesquisar", "wikipedia", "artigos"})
        )
        self.assertTrue(main._COMANDOS_COM_FILTRO_SENSIVEL <= set(main._FERRAMENTA_DO_COMANDO))


class TestDocumentacao(unittest.TestCase):
    def test_projeto_lista_este_teste_entre_os_que_governam_o_sistema(self):
        texto = (RAIZ_REAL / "PROJETO.md").read_text(encoding="utf-8")
        self.assertIn("tests/test_p1_consulta_externa.py", texto)
        self.assertIn("motivo_bloqueio_consulta_externa", texto)


if __name__ == "__main__":
    unittest.main()
