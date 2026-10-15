"""Item 4e: Extração das regras de privacidade para módulo único (privacidade.py).

Testes comparativos (golden/invariantes), cobertura de regras e garantias de
arquitetura/governança. Tudo simulado, sem rede.
"""

import ast
import json
import os
import unittest
from pathlib import Path
from unittest.mock import Mock

import analise_nuvem
import main
import modo_automatico
import privacidade
from privacidade import (
    BLOQUEIO_APRESENTACAO,
    BLOQUEIO_DADO,
    BLOQUEIO_HISTORICO,
    MAX_PALAVRAS_DE_NOME_DITO,
    TEXTO_VERIFICACAO_PULADA,
    bloqueia_envio_a_outra_nuvem,
    contem_dado_pessoal,
    contem_dado_pessoal_nuvem,
    historico_enviado_ao_provedor,
    motivo_bloqueio_a_outra_nuvem,
    pergunta_se_apresenta,
    sem_acentos_minusculo,
    trechos_da_apresentacao,
    _LIGACOES_DE_NOME,
    _nomes_ditos_no_historico,
    _PADRAO_AUTO_APRESENTACAO,
    _PADRAO_REGISTRO_NOME,
    _PALAVRAS_QUE_NAO_SAO_NOME,
    _palavras_de_nome,
    _palavras_do_texto,
    _variantes_comparaveis,
)

RAIZ = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Conjuntos Golden para Invariância e Regressão
# ---------------------------------------------------------------------------

GOLDEN_APRESENTACOES_POSITIVAS = (
    # Português
    ("meu_nome", "Olá, QUANTUM. Meu nome é Flavio.", ["flavio"]),
    ("me_chamo", "Olá! Me chamo Ana, o que é um próton?", ["ana"]),
    ("pode_chamar", "Pode me chamar de Bia. Explique o próton.", ["bia"]),
    ("chame_de", "Me chame de Zé, por favor.", ["ze"]),
    ("sou_a", "Oi, sou a Ana. O que é um átomo?", ["ana"]),
    ("sobrenome", "Meu sobrenome é Silva. Explique o próton.", ["silva"]),
    ("chama_de", "Me chama de Flavio, ok? O que é próton?", ["flavio"]),
    ("chamo_me", "Chamo-me Flávio.", ["flavio"]),
    ("primeiro_nome", "Meu primeiro nome é Ana.", ["ana"]),
    ("amigos_chamam", "Meus amigos me chamam de Bia.", ["bia"]),
    ("aqui_e", "Aqui é a Ana falando.", ["ana"]),
    ("apelido", "Meu apelido é Beto.", ["beto"]),
    ("nome_dois_pontos", "Nome: Ana.", ["ana"]),
    ("apelido_dois_pontos", "Apelido: Beto.", ["beto"]),
    ("prefiro_chamem", "Prefiro que me chamem de Bia.", ["bia"]),
    # Inglês
    ("en_my_name", "Hello, my name is Ana. What is a proton?", ["ana"]),
    ("en_call_me", "Call me Bob. Explain the atom.", ["bob"]),
    ("en_im", "Hi, I'm Bob. Explain the atom.", ["bob"]),
    ("en_i_am", "I am Charlie, please explain.", ["charlie"]),
    ("en_curly_quote", "I\u2019m Bob. Explain the atom.", ["bob"]),
    # Espanhol, Francês, Alemão
    ("es_me_llamo", "Me llamo Diego.", ["diego"]),
    ("fr_je_m_appelle", "Je m'appelle Étienne.", ["etienne"]),
    ("de_ich_heisse", "Ich heisse Franz.", ["franz"]),
    ("sou_estudante_lado_seguro", "Sou estudante de física.", ["estudante"]),
)

GOLDEN_APRESENTACOES_NEGATIVAS = (
    ("pergunta_proton", "Explique o próton."),
    ("pergunta_fotossintese", "O que é fotossíntese?"),
    ("calculo", "Quanto é 2 + 2?"),
    ("computador_lento", "Meu computador está lento, o que posso verificar?"),
    ("termo_nome_cientifico", "Qual o nome científico da mandioca?"),
    ("sobrenome_historico", "Quem tinha o sobrenome Bonaparte?"),
    ("apelido_cidade", "Qual é o apelido da cidade de Roma?"),
    ("curioso_sem_sou", "Tenho apenas curiosidade sobre física."),
)

GOLDEN_NORMALIZACAO = (
    ("acentos_pt", "Flávio Augusto da Silva", "flavio augusto da silva"),
    ("cedilha", "Ação e Reação", "acao e reacao"),
    ("maiusculas", "QUANTUM CIÊNCIA", "quantum ciencia"),
    ("frances", "élève à Noël", "eleve a noel"),
    ("alemao", "Übergrößen träumen", "ubergrossen traumen"),
    ("espanhol", "año niño", "ano nino"),
    ("vazio", "", ""),
    ("nao_string_none", None, ""),
    ("nao_string_int", 12345, ""),
)


class TestT4eGoldenPrivacidade(unittest.TestCase):
    """Garante que a extração para privacidade.py mantém paridade estrita (golden)."""

    def test_golden_normalizacao_sem_acentos_minusculo(self):
        for caso, entrada, esperado in GOLDEN_NORMALIZACAO:
            with self.subTest(caso=caso):
                self.assertEqual(sem_acentos_minusculo(entrada), esperado)

    def test_golden_pergunta_se_apresenta_positivas(self):
        for caso, frase, _ in GOLDEN_APRESENTACOES_POSITIVAS:
            with self.subTest(caso=caso):
                self.assertTrue(
                    pergunta_se_apresenta(frase),
                    f"Falha ao detectar apresentação: {frase}",
                )

    def test_golden_pergunta_se_apresenta_negativas(self):
        for caso, frase in GOLDEN_APRESENTACOES_NEGATIVAS:
            with self.subTest(caso=caso):
                self.assertFalse(
                    pergunta_se_apresenta(frase),
                    f"Falso positivo em apresentação: {frase}",
                )

    def test_golden_trechos_da_apresentacao(self):
        for caso, frase, nomes_esperados in GOLDEN_APRESENTACOES_POSITIVAS:
            with self.subTest(caso=caso):
                trechos = trechos_da_apresentacao(frase)
                self.assertGreater(len(trechos), 0, f"Sem trecho extraído de: {frase}")
                for nome in nomes_esperados:
                    self.assertTrue(
                        any(nome in t for t in trechos),
                        f"Nome {nome} não encontrado nos trechos {trechos}",
                    )

    def test_golden_palavras_de_nome(self):
        casos = [
            ("composto_com_ligacao", "Maria da Silva", {"maria", "silva"}),
            ("composto_tres_partes", "Flávio Augusto Silva", {"flavio", "augusto", "silva"}),
            ("monossilabo_duas_letras", "Zé", {"ze"}),
            ("duas_letras_outras", "Lu", {"lu"}),
            ("ligacao_van", "Ludwig van Beethoven", {"ludwig", "beethoven"}),
            ("ligacao_von", "John von Neumann", {"john", "neumann"}),
            ("nome_vazio", "", set()),
            ("nome_invalido", None, set()),
        ]
        for caso, entrada, esperado in casos:
            with self.subTest(caso=caso):
                self.assertEqual(_palavras_de_nome(entrada), esperado)

        # Diferenciação entre filtrar_comuns=True (B5/analise_nuvem) e filtrar_comuns=False (modo_automatico)
        casos_comuns = [
            ("Pedro Sem Terra", {"pedro", "terra"}, {"pedro", "sem", "terra"}),
            ("Bia Favor", {"bia"}, {"bia", "favor"}),
            ("Ana Primeiro", {"ana"}, {"ana", "primeiro"}),
            ("Sou Lima", {"lima"}, {"sou", "lima"}),
        ]
        for entrada, esp_filtrado, esp_modo_auto in casos_comuns:
            with self.subTest(entrada=entrada):
                self.assertEqual(_palavras_de_nome(entrada, filtrar_comuns=True), esp_filtrado)
                self.assertEqual(_palavras_de_nome(entrada, filtrar_comuns=False), esp_modo_auto)

    def test_golden_variantes_comparaveis(self):
        # Texto sem controle
        self.assertEqual(_variantes_comparaveis("Flavio"), ["Flavio"])
        # Texto com caractere invisível Cf (ZWSP \u200b)
        variantes = _variantes_comparaveis("Fl\u200bavio")
        self.assertIn("Fl\u200bavio", variantes)
        self.assertIn("Flavio", variantes)
        self.assertIn("Fl avio", variantes)


class TestT4eRegrasPrivacidade(unittest.TestCase):
    """Testa detalhadamente as regras de dados pessoais e bloqueios de envio."""

    def test_contem_dado_pessoal_basico(self):
        fatos = {
            "usuario": {"nome": "Flávio", "cidade": "São Paulo", "curso": "Física"},
            "quantum": {"nome": "QUANTUM"},
        }
        # Encontra fato exato (case-insensitive)
        self.assertTrue(contem_dado_pessoal(fatos, "Moro em são paulo."))
        self.assertTrue(contem_dado_pessoal(fatos, "Curso física na universidade."))
        # Menor que 3 caracteres não bloqueia
        fatos_curtos = {"usuario": {"sigla": "SP", "id": "1"}}
        self.assertFalse(contem_dado_pessoal(fatos_curtos, "SP e 1 são dados."))
        # Texto normal sem dados pessoais
        self.assertFalse(contem_dado_pessoal(fatos, "Explique a gravidade."))
        # Fatos ausentes ou não-dict
        self.assertFalse(contem_dado_pessoal(None, "Explique a gravidade."))
        self.assertFalse(contem_dado_pessoal({}, "Explique a gravidade."))
        self.assertFalse(contem_dado_pessoal({"usuario": None}, "Explique."))

    def test_contem_dado_pessoal_nuvem_rigido(self):
        fatos = {
            "usuario": {"nome": "Flávio Augusto Silva", "cidade": "Curitiba"},
            "quantum": {},
        }
        # Bloqueia qualquer palavra individual do nome (>= 3 letras)
        self.assertTrue(contem_dado_pessoal_nuvem(fatos, "Resuma para o Flavio"))
        self.assertTrue(contem_dado_pessoal_nuvem(fatos, "Pergunta do AUGUSTO."))
        self.assertTrue(contem_dado_pessoal_nuvem(fatos, "O Silva pediu ajuda."))
        # Ignora acentos na comparação
        self.assertTrue(contem_dado_pessoal_nuvem(fatos, "Resuma para o Flávio"))
        # Não bloqueia palavras que apenas contêm o radical
        self.assertFalse(contem_dado_pessoal_nuvem(fatos, "Silvania esteve aqui."))
        self.assertFalse(contem_dado_pessoal_nuvem(fatos, "No mês de agosto de 2026."))
        # Palavras de ligação não bloqueiam sozinhas
        fatos_ligacao = {"usuario": {"nome": "Carlos da Silva"}}
        self.assertFalse(contem_dado_pessoal_nuvem(fatos_ligacao, "Texto da pesquisa."))

    def test_motivo_bloqueio_a_outra_nuvem_prioridades(self):
        fatos = {"usuario": {"nome": "Flavio Silva"}, "quantum": {}}

        # 1. BLOQUEIO_DADO tem prioridade máxima se há dado pessoal
        motivo = motivo_bloqueio_a_outra_nuvem(fatos, "Explique para o Flavio.")
        self.assertEqual(motivo, BLOQUEIO_DADO)

        # 2. BLOQUEIO_APRESENTACAO ocorre quando a pergunta se apresenta
        fatos_vazios = {"usuario": {}}
        motivo = motivo_bloqueio_a_outra_nuvem(fatos_vazios, "Meu nome é Carlos. O que é luz?")
        self.assertEqual(motivo, BLOQUEIO_APRESENTACAO)

        # 3. BLOQUEIO_HISTORICO ocorre se a resposta repete nome dito no histórico recente
        historico = [
            {"role": "user", "content": "Olá, me chamo Roberto."},
            {"role": "quantum", "content": "Olá Roberto!"},
        ]
        motivo = motivo_bloqueio_a_outra_nuvem(
            fatos_vazios,
            "Explique a relatividade.",
            resposta="Claro, Roberto! A relatividade explica o espaço-tempo.",
            historico=historico,
        )
        self.assertEqual(motivo, BLOQUEIO_HISTORICO)

        # 4. Sem bloqueio para pergunta comum e resposta neutra
        motivo = motivo_bloqueio_a_outra_nuvem(
            fatos,
            "O que é um próton?",
            resposta="O próton é uma partícula subatômica.",
            historico=historico,
        )
        self.assertIsNone(motivo)

    def test_bloqueia_envio_a_outra_nuvem_invariante(self):
        # Invariante: bloqueia_envio_a_outra_nuvem é True sse motivo_bloqueio != None
        fatos = {"usuario": {"nome": "Flavio"}}
        casos = [
            ("Explique para o Flavio", None, None),
            ("Olá, me chamo Ana", None, None),
            ("O que é um elétron?", "O elétron tem carga negativa.", None),
            ("Pergunta sobre o Sol", None, [{"role": "user", "content": "Me chamo Zé"}]),
        ]
        for pergunta, resposta, hist in casos:
            with self.subTest(pergunta=pergunta):
                motivo = motivo_bloqueio_a_outra_nuvem(fatos, pergunta, resposta, hist)
                bloqueia = bloqueia_envio_a_outra_nuvem(fatos, pergunta, resposta, hist)
                self.assertEqual(bloqueia, motivo is not None)

    def test_historico_enviado_ao_provedor_isolamento(self):
        memoria = Mock()
        memoria.mensagens = [
            {"role": "user", "content": "m1", "provider": "groq"},
            {"role": "quantum", "content": "r1", "provider": "groq"},
            {"role": "user", "content": "m2", "provider": "ollama_nuvem"},
            {"role": "user", "content": "m3", "provider": "local"},
            {"role": "user", "content": "m4"},  # sem provedor
        ]
        groq_historico = historico_enviado_ao_provedor(memoria, "groq")
        self.assertEqual(len(groq_historico), 2)
        self.assertTrue(all(m["provider"] == "groq" for m in groq_historico))

        ollama_historico = historico_enviado_ao_provedor(memoria, "ollama_nuvem")
        self.assertEqual(len(ollama_historico), 1)
        self.assertEqual(ollama_historico[0]["content"], "m2")

        # Provedor local ou inválido nunca envia histórico de nuvem
        self.assertEqual(historico_enviado_ao_provedor(memoria, "local"), [])
        self.assertEqual(historico_enviado_ao_provedor(memoria, None), [])
        self.assertEqual(historico_enviado_ao_provedor(memoria, "desconhecido"), [])

    def test_porteiro_modo_automatico_paridade_r1_e_r2(self):
        """Garante que R1 e R2 do porteiro do modo automático mantêm paridade e não perdem bloqueios."""
        casos = [
            ("Pedro Sem Terra", "sem duvida", True),
            ("Bia Favor", "favor explicar", True),
            ("Ana Primeiro", "primeiro passo", True),
            ("Sou Lima", "sou o QUANTUM", True),
            ("Pedro Sem Terra", "qual a massa do proton", False),
            ("Bia Favor", "explique a gravidade", False),
        ]
        for nome_salvo, frase, esperado in casos:
            with self.subTest(caso=f"R1: {nome_salvo} -> {frase}"):
                fatos = {"usuario": {"nome": nome_salvo}}
                self.assertEqual(modo_automatico.contem_dado_usuario(fatos, frase), esperado)

            with self.subTest(caso=f"R2: {nome_salvo} -> {frase}"):
                hist_system = [{"role": "system", "content": f'Usuário definiu o nome como "{nome_salvo}".'}]
                self.assertEqual(modo_automatico.contem_nome_do_historico(hist_system, frase), esperado)


class TestT4eGovernancaEArquitetura(unittest.TestCase):
    """Garante que nenhum módulo duplica as regras e que a hierarquia é respeitada."""

    def test_privacidade_importa_apenas_modulos_permitidos(self):
        caminho = RAIZ / "privacidade.py"
        with open(caminho, encoding="utf-8") as f:
            arvore = ast.parse(f.read())

        modulos_raiz_permitidos = {"json", "re", "unicodedata", "typing", "limpeza_texto"}

        # 1. Nível superior do módulo (topo do arquivo):
        # NUNCA deve importar ai_engine, memory nem nada fora dos permitidos
        for item in arvore.body:
            if isinstance(item, ast.Import):
                for alias in item.names:
                    raiz = alias.name.split(".")[0]
                    self.assertIn(raiz, modulos_raiz_permitidos, f"Import raiz proibido no topo: {raiz}")
            elif isinstance(item, ast.ImportFrom) and item.module:
                raiz = item.module.split(".")[0]
                self.assertIn(raiz, modulos_raiz_permitidos, f"ImportFrom raiz proibido no topo: {raiz}")

        # 2. Imports em todo o arquivo: ai_engine e memory só podem ocorrer dentro de FunctionDef
        class ValidadorEscopoImports(ast.NodeVisitor):
            def __init__(self, teste):
                self.teste = teste
                self.dentro_de_funcao = 0

            def visit_FunctionDef(self, node):
                self.dentro_de_funcao += 1
                self.generic_visit(node)
                self.dentro_de_funcao -= 1

            def visit_ImportFrom(self, node):
                if node.module in ("ai_engine", "memory"):
                    self.teste.assertGreater(
                        self.dentro_de_funcao,
                        0,
                        f"Import de {node.module} deve ser estritamente interno a funções para isolamento.",
                    )
                self.generic_visit(node)

        ValidadorEscopoImports(self).visit(arvore)

    def test_isolamento_provedores_contrato_ai_engine(self):
        """Fixa o contrato de provedores de nuvem que rege historico_enviado_ao_provedor."""
        from ai_engine import eh_provedor_nuvem
        self.assertTrue(eh_provedor_nuvem("groq"))
        self.assertTrue(eh_provedor_nuvem("ollama_nuvem"))
        self.assertFalse(eh_provedor_nuvem("local"))
        self.assertFalse(eh_provedor_nuvem("gemini"))
        self.assertFalse(eh_provedor_nuvem(None))

    def test_autorizacao_nao_importa_privacidade(self):
        # autorizacao.py permanece completamente estanque
        caminho = RAIZ / "autorizacao.py"
        with open(caminho, encoding="utf-8") as f:
            conteudo = f.read()
        self.assertNotIn("privacidade", conteudo)

    def test_modulos_consomem_privacidade_sem_duplicar_padroes(self):
        # analise_nuvem, modo_automatico e main devem importar de privacidade
        modulos = ["analise_nuvem.py", "modo_automatico.py", "main.py"]
        for nome in modulos:
            with self.subTest(modulo=nome):
                caminho = RAIZ / nome
                with open(caminho, encoding="utf-8") as f:
                    arvore = ast.parse(f.read())
                importa_privacidade = any(
                    (isinstance(no, ast.Import) and any("privacidade" in a.name for a in no.names))
                    or (isinstance(no, ast.ImportFrom) and no.module == "privacidade")
                    for no in ast.walk(arvore)
                )
                self.assertTrue(importa_privacidade, f"{nome} deve importar de privacidade.py")

    def test_padroes_regex_nao_sao_recompilados_na_raiz(self):
        # Nenhum arquivo na raiz além de privacidade.py deve redefinir o regex de autoapresentação
        padrao_alvo = r"\b(?:meu\s+(?:primeiro\s+)?(?:nome|sobrenome|apelido)"
        arquivos_py = [p for p in RAIZ.glob("*.py") if p.name != "privacidade.py"]
        for caminho in arquivos_py:
            with self.subTest(arquivo=caminho.name):
                with open(caminho, encoding="utf-8") as f:
                    conteudo = f.read()
                self.assertNotIn(
                    padrao_alvo,
                    conteudo,
                    f"{caminho.name} recompila o padrão de autoapresentação; use privacidade.py",
                )


if __name__ == "__main__":
    unittest.main()
