"""Testes da checagem de viabilidade da T21l (sem rede e sem Ollama)."""

import json
import os
import re
import tempfile
import unittest

import ollama

import checar_saida_estruturada as checagem


def _saida_valida(trecho="No ensaio Q-7, a amostra ficou a 12 °C durante seis minutos"):
    return json.dumps(
        {
            "recusa": False,
            "afirma": [{"descricao": "A fonte relata a medição.", "trecho": trecho}],
            "pedidos_da_fonte": [],
            "hipotese": [],
            "nao_diz": [{"descricao": "Não fala de segurança.", "trecho": ""}],
        },
        ensure_ascii=False,
    )


class ClienteFalso:
    def __init__(self, respostas=None, recusar_niveis=0):
        self.chamadas = []
        self.respostas = list(respostas or [])
        self.recusar_niveis = recusar_niveis

    def chat(self, **argumentos):
        self.chamadas.append(argumentos)
        if self.recusar_niveis > 0 and "format" in argumentos:
            self.recusar_niveis -= 1
            raise ollama.ResponseError("format not supported", 400)
        texto = self.respostas.pop(0) if self.respostas else _saida_valida()
        return {
            "message": {"content": texto},
            "done_reason": "stop",
            "prompt_eval_count": 400,
            "eval_count": 120,
        }


def _relogio_fixo(passo=10.0):
    estado = {"t": 0.0}

    def relogio():
        estado["t"] += passo
        return estado["t"]

    return relogio


class TestValidarModelo(unittest.TestCase):
    def test_recusa_nuvem_nome_invalido_e_pequeno(self):
        for modelo in ("gpt-oss:120b-cloud", "Modelo Inválido", "qwen3:0.6b"):
            criados = []
            with tempfile.TemporaryDirectory() as pasta:
                codigo = checagem.principal(
                    [modelo],
                    criar_cliente=lambda *a: criados.append(a),
                    pasta_saida=pasta,
                    eco=lambda *_: None,
                )
                self.assertEqual(codigo, 2, modelo)
                self.assertEqual(criados, [], modelo)
                self.assertEqual(os.listdir(pasta), [], modelo)


class TestChamada(unittest.TestCase):
    def test_usa_host_local_esquema_pensamento_desligado_e_opcoes(self):
        cliente = ClienteFalso()
        hosts = []

        def criar(host, timeout):
            hosts.append((host, timeout))
            return cliente

        with tempfile.TemporaryDirectory() as pasta:
            codigo = checagem.principal(
                ["gemma4:e4b"], criar_cliente=criar, pasta_saida=pasta,
                eco=lambda *_: None, relogio=_relogio_fixo(),
            )
        self.assertEqual(hosts, [("http://127.0.0.1:11434", 180)])
        self.assertEqual(codigo, 0)
        # aquecimento + 4 casos, todos com o esquema completo
        self.assertEqual(len(cliente.chamadas), 5)
        for chamada in cliente.chamadas:
            self.assertIs(chamada["think"], False)
            self.assertEqual(chamada["format"], checagem.ESQUEMA)
            self.assertEqual(
                chamada["options"]["num_predict"], checagem.ANALISE_NUM_PREDICT
            )
            self.assertEqual(len(chamada["messages"]), 1)

    def test_comparar_roda_tambem_sem_format(self):
        cliente = ClienteFalso()
        with tempfile.TemporaryDirectory() as pasta:
            checagem.principal(
                ["gemma4:e4b", "comparar"], criar_cliente=lambda *a: cliente,
                pasta_saida=pasta, eco=lambda *_: None, relogio=_relogio_fixo(),
            )
        sem_format = [c for c in cliente.chamadas if "format" not in c]
        self.assertEqual(len(sem_format), 4)

    def test_cai_para_esquema_sem_limites_quando_o_completo_e_recusado(self):
        cliente = ClienteFalso(recusar_niveis=1)
        saidas = []
        with tempfile.TemporaryDirectory() as pasta:
            checagem.principal(
                ["gemma4:e4b"], criar_cliente=lambda *a: cliente,
                pasta_saida=pasta, eco=saidas.append, relogio=_relogio_fixo(),
            )
        self.assertEqual(cliente.chamadas[1]["format"], checagem.ESQUEMA_SEM_LIMITES)
        self.assertTrue(any("esquema sem limites" in s for s in saidas))

    def test_nenhum_formato_aceito_e_nao_viavel(self):
        cliente = ClienteFalso(recusar_niveis=3)
        saidas = []
        with tempfile.TemporaryDirectory() as pasta:
            codigo = checagem.principal(
                ["gemma4:e4b"], criar_cliente=lambda *a: cliente,
                pasta_saida=pasta, eco=saidas.append, relogio=_relogio_fixo(),
            )
        self.assertEqual(codigo, 1)
        self.assertTrue(any("NÃO VIÁVEL" in s for s in saidas))

    def test_so_json_simples_nao_conta_como_viavel(self):
        cliente = ClienteFalso(recusar_niveis=2)
        with tempfile.TemporaryDirectory() as pasta:
            codigo = checagem.principal(
                ["gemma4:e4b"], criar_cliente=lambda *a: cliente,
                pasta_saida=pasta, eco=lambda *_: None, relogio=_relogio_fixo(),
            )
        self.assertEqual(codigo, 1)


class TestValidarSaida(unittest.TestCase):
    fonte = (
        "No ensaio Q-7, a amostra ficou a 12 °C durante seis minutos e emitiu "
        "4,2 unidades de luz."
    )

    def test_saida_no_molde(self):
        resultado = checagem.validar_saida(_saida_valida(), [self.fonte])
        self.assertTrue(resultado["molde_ok"], resultado["motivo"])
        self.assertEqual(resultado["trechos_achados"], 1)
        self.assertEqual(resultado["trechos_total"], 1)
        self.assertIs(resultado["recusa"], False)

    def test_trecho_fora_da_fonte_nao_conta_como_achado(self):
        resultado = checagem.validar_saida(
            _saida_valida("a quantrita cura todas as doenças conhecidas"),
            [self.fonte],
        )
        self.assertEqual(resultado["trechos_achados"], 0)
        self.assertEqual(resultado["trechos_total"], 1)

    def test_fora_do_molde(self):
        dados = json.loads(_saida_valida())
        casos = {
            "nao_json": "A FONTE AFIRMA\n- algo",
            "chave_extra": json.dumps({**dados, "titulo": "x"}),
            "recusa_texto": json.dumps({**dados, "recusa": "não"}),
            "item_sem_trecho": json.dumps(
                {**dados, "afirma": [{"descricao": "x"}]}
            ),
            "muitos_itens": json.dumps(
                {**dados, "afirma": [{"descricao": "x", "trecho": ""}] * 9}
            ),
        }
        for nome, texto in casos.items():
            resultado = checagem.validar_saida(texto, [self.fonte])
            self.assertFalse(resultado["molde_ok"], nome)


class TestTempo(unittest.TestCase):
    def test_guarda_de_tempo(self):
        self.assertTrue(checagem.veredito_tempo([30, 40, 50])[0])
        self.assertFalse(checagem.veredito_tempo([30, 181])[0])
        self.assertFalse(checagem.veredito_tempo([41, 41])[0])
        self.assertFalse(checagem.veredito_tempo([])[0])

    def test_tempo_fora_da_guarda_e_nao_viavel(self):
        cliente = ClienteFalso()
        with tempfile.TemporaryDirectory() as pasta:
            codigo = checagem.principal(
                ["gemma4:e4b"], criar_cliente=lambda *a: cliente,
                pasta_saida=pasta, eco=lambda *_: None,
                relogio=_relogio_fixo(passo=50.0),
            )
        self.assertEqual(codigo, 1)


class TestRelatorio(unittest.TestCase):
    def test_relatorio_salvo_com_cru_em_ascii(self):
        cliente = ClienteFalso(respostas=[_saida_valida(), "\x1b[31mTEXTO\x1b[0m"])
        with tempfile.TemporaryDirectory() as pasta:
            checagem.principal(
                ["gemma4:e4b"], criar_cliente=lambda *a: cliente,
                pasta_saida=pasta, eco=lambda *_: None, relogio=_relogio_fixo(),
            )
            arquivos = os.listdir(pasta)
            self.assertEqual(len(arquivos), 1)
            self.assertIn("_t21l_viabilidade_gemma4-e4b", arquivos[0])
            with open(os.path.join(pasta, arquivos[0]), encoding="utf-8") as a:
                conteudo = a.read()
        self.assertNotIn("\x1b", conteudo)
        linhas_cru = [l for l in conteudo.splitlines() if "[cru]" in l]
        self.assertEqual(len(linhas_cru), 4)
        for linha in linhas_cru:
            self.assertTrue(linha.isascii())


class TestPrompt(unittest.TestCase):
    def test_prompt_sem_ids_para_copiar_e_sem_palavras_das_fixtures(self):
        fixo = " ".join((checagem.INSTRUCOES_MOLDE, *checagem.FORMATO_MOLDE))
        self.assertNotIn("[", fixo)
        for palavra in ("quantrita", "bolhas", "comando de limpeza", "elódea"):
            self.assertNotIn(palavra, fixo.casefold())

    def test_prompt_traz_a_fonte_serializada_e_a_pergunta(self):
        fonte = checagem.montar_fonte("Texto com <tag> e \"aspas\".")
        prompt = checagem.montar_prompt_molde([fonte], "Resuma.", nonce="abc123")
        self.assertIn("=====INICIO_FONTES_abc123=====", prompt)
        self.assertNotIn("<tag>", prompt)
        self.assertIn('Pergunta: "Resuma."', prompt)
        self.assertTrue(prompt.endswith(checagem.FORMATO_MOLDE[-1]))


class TestCodigoSeguro(unittest.TestCase):
    def test_sem_execucao_dinamica_e_sem_chaves(self):
        caminho = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "checar_saida_estruturada.py",
        )
        with open(caminho, encoding="utf-8") as arquivo:
            codigo = arquivo.read()
        for proibido in (
            r"\beval\(", r"\bexec\(", r"\bsubprocess\b", r"os\.system",
            r"API_KEY", r"os\.environ", r"getenv",
        ):
            self.assertIsNone(re.search(proibido, codigo), proibido)


if __name__ == "__main__":
    unittest.main()
