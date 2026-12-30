"""Etapa 02, pacote 02.1: o comportamento observável do QUANTUM continua o da v1.51.2.

A transcrição de referência (tests/fixtures_021/transcricao_v1.51.2.txt) foi gravada
ANTES de qualquer mudança de código do 02.1 e fica congelada: o primeiro teste confere
o SHA-256 dela. O segundo roda as mesmas sessões agora e compara cenário por cenário.

Cada diferença precisa estar em MUDANCAS_INTENCIONAIS, com a justificativa, e o texto
novo do cenário precisa ser igual ao da transcrição revisada mais recente
(`transcricao_v1.5.txt`, igual à `transcricao_v1.52.0-r2.txt` de 11/12/2026, menos a versão e o cabeçalho de autorização local). A revisada
anterior (`transcricao_v1.52.0.txt`, commit a2f679a) fica preservada e também congelada.
Diferença fora da lista é regressão e reprova.
"""

import hashlib
import unittest

from tests import transcricao_021 as transcricao

REFERENCIA = transcricao.PASTA_FIXTURES / "transcricao_v1.51.2.txt"
# SHA-256 do texto com fim de linha LF (igual em Windows e Linux).
SHA256_REFERENCIA = "f4f0d163bb90c094abbd6fbb64dfb2fa1ce1cdc7370177b57884ae4e4d1561b8"
REVISADA_ANTERIOR = transcricao.PASTA_FIXTURES / "transcricao_v1.52.0.txt"
SHA256_REVISADA_ANTERIOR = "f9afb0674c5f417b48e12897a39770ad6e22c305535116dd9401d01648e4523a"
# 26/12/2026: a v2.0.0 é a r2 com uma única diferença, o número da versão (pedido do Flavio); conferido abaixo.
REVISADA_R2 = transcricao.PASTA_FIXTURES / "transcricao_v1.52.0-r2.txt"
REVISADA_V2 = transcricao.PASTA_FIXTURES / "transcricao_v2.0.0.txt"
# 27/12/2026: a 1.3 e a 1.4 também são a r2 com outro número (a contagem recomeçou em 1.0 na rodada 001).
REVISADA_V1_3 = transcricao.PASTA_FIXTURES / "transcricao_v1.3.txt"
REVISADA_V1_4 = transcricao.PASTA_FIXTURES / "transcricao_v1.4.txt"
REVISADA_V1_5 = transcricao.PASTA_FIXTURES / "transcricao_v1.5.txt"
REVISADA_V1_6 = transcricao.PASTA_FIXTURES / "transcricao_v1.6.txt"
REVISADA_V1_7 = transcricao.PASTA_FIXTURES / "transcricao_v1.7.txt"
REVISADA_V1_8 = transcricao.PASTA_FIXTURES / "transcricao_v1.8.txt"
REVISADA_V1_9 = transcricao.PASTA_FIXTURES / "transcricao_v1.9.txt"
REVISADA = transcricao.PASTA_FIXTURES / "transcricao_v1.10.txt"

# cenário -> por que o comportamento mudou de propósito (preenchido só no 02.1, com a
# classificação do relatório; nada entra aqui para "fazer passar").
SEM_CREDENCIAL = "007 remove apenas o cabeçalho de autorização do pedido local."
MUDANCAS_INTENCIONAIS = {
    "analisar_local": SEM_CREDENCIAL,
    "chat_local": SEM_CREDENCIAL,
    "automatico_pergunta_local": SEM_CREDENCIAL,
    "melhorar_frase": SEM_CREDENCIAL,
    "sistema": (
        "Versão 1.51.2 -> 2.0.0 -> 1.0 -> 1.1 -> 1.2 -> 1.3 -> 1.4 -> 1.5 na abertura (1.0: reinício solicitado pelo Flavio na rodada 001; 1.1: rodada 002; 1.2: rodada 004; 1.3: junção com a janela única; 1.4: rodada 006) e comandos novos na lista de comandos (os últimos "
        "são 'biblioteca buscar <palavras>', item 18, e 'conferir auditoria', 22c; a v113 da TEIA "
        "acrescentou 'teia ligado' e 'teia desligado'; o registro de pedidos, 'teia guardar' e 'teia pedidos'). "
        "Versão 1.8 (rodada 010): 'agir programas' e 'agir programa <nome>' (PR 32, abrir programas)."),
    "analisar_nuvem": (
        "Rodada 010 (auditoria da 009): a pergunta do 'analisar nuvem' diz que vai à nuvem ('Pergunta à nuvem sobre a "
        "fonte'); a janela não aceita ditado nela. O que é enviado não mudou."),
    "parar": (
        "Revisão do Flavio, ponto 3: o aviso do freio diz que o chat continua só no modo "
        "local e que nada mais vai para a nuvem (o freio agora também bloqueia o chat "
        "direto na nuvem)."),
    "chat_nuvem_sem_verificacao": (
        "Revisão do Flavio, ponto 3: 'usar nuvem' diz o que passa a sair (cada mensagem, "
        "regras fixas, só o histórico desta nuvem) e como parar. O texto enviado ao "
        "Ollama Cloud é o mesmo (1868 caracteres, mesmo SHA-256)."),
    "chat_nuvem_com_freio": SEM_CREDENCIAL + " " + (
        "Cenário novo (ponto 3): com o freio, o chat no modo nuvem não envia nada (sem "
        "POST à nuvem); 'usar local' volta a responder no computador."),
    "chat_nuvem_com_verificacao": (
        "Verificação cruzada agora é a ferramenta verificacao_cruzada_groq do portão: "
        "simulação + s/n; sem resposta (EOF) é recusada, nada vai ao Groq e a resposta "
        "fica não verificada. Antes saía sem s/n. Desde a revisão do Flavio (ponto 2), a "
        "proposta também leva o SHA-256 do texto inteiro e o modelo, e 'usar nuvem' mostra "
        "o aviso de consentimento (ponto 3)."),
    "chat_groq": (
        "Mesma mudança, com verificacao_cruzada_ollama_nuvem: sem s/n nada vai ao "
        "Ollama Cloud e a resposta fica não verificada."),
    "plano_b_nuvem_falha": (
        "Plano B agora é a ferramenta plano_b_groq do portão: 'proponho enviar', "
        "simulação e s/n; aprovado, o mesmo texto (1868 caracteres, mesmo SHA-256) vai "
        "ao Groq e a auditoria ganha proposta/resultado/verificação do portão."),
    "plano_b_groq_falha": (
        "Mesma mudança, com plano_b_ollama_nuvem; mesmo texto enviado, mesma resposta."),
    "chat_nuvem_verificacao_aprovada": (
        "Cenário novo do 02.1: verificação cruzada aprovada com s; mesmo texto enviado ao "
        "Groq que a v1.51.2 mandava sem perguntar (2855 caracteres, mesmo SHA-256)."),
    "chat_groq_verificacao_aprovada": (
        "Cenário novo do 02.1: verificação aprovada com s; mesmo texto da v1.51.2 ao "
        "Ollama Cloud (2864 caracteres, mesmo SHA-256)."),
    "criar_nota_e_desfazer": (
        "22d (autorizada pelo Flavio em 22/12/2026): só o texto da lista do 'desfazer' mudou, porque com o "
        "guardião isolado ela também traz as notas criadas antes de ele reiniciar."),
    "automatico_subida_nao": SEM_CREDENCIAL + " " + (
        "Tarefa 16 (medida em 25/12/2026): só o pedido ao gemma4:e2b, no próprio computador, mudou de "
        "forma: regras em 'system' e a pergunta em 'user', no lugar de um bloco só. A tela, a auditoria "
        "e o que vai para a nuvem são os mesmos."),
}


def _ler(caminho):
    return caminho.read_bytes().decode("utf-8").replace("\r\n", "\n")


class TestTranscricaoDeReferencia(unittest.TestCase):
    def test_revisada_anterior_esta_preservada(self):
        texto = _ler(REVISADA_ANTERIOR)
        self.assertEqual(hashlib.sha256(texto.encode("utf-8")).hexdigest(),
                         SHA256_REVISADA_ANTERIOR)

    def test_v2_v1_3_e_v1_4_so_mudam_o_numero_da_versao(self):
        for arquivo, versao in ((REVISADA_V2, "2.0.0"), (REVISADA_V1_3, "1.3"), (REVISADA_V1_4, "1.4")):
            with self.subTest(versao=versao):
                self.assertEqual(_ler(arquivo), _ler(REVISADA_R2).replace("QUANTUM v1.52.0", f"QUANTUM v{versao}", 1))

    def test_v1_5_remove_so_autorizacao_local_e_atualiza_versao(self):
        anterior = _ler(REVISADA_V1_4)
        local = "POST http://127.0.0.1/api/chat"
        self.assertEqual(anterior.count(local + " | com Authorization"), 6)
        esperado = anterior.replace("QUANTUM v1.4", "QUANTUM v1.5", 1)
        self.assertEqual(_ler(REVISADA_V1_5), esperado.replace(local + " | com Authorization", local))

    def test_v1_7_so_muda_versao(self):
        self.assertEqual(_ler(REVISADA_V1_7), _ler(REVISADA_V1_6).replace("QUANTUM v1.6", "QUANTUM v1.7", 1))

    def test_v1_8_muda_a_versao_os_comandos_de_programas_e_a_pergunta_a_nuvem(self):
        esperado = _ler(REVISADA_V1_7).replace("QUANTUM v1.7", "QUANTUM v1.8", 1)
        esperado = esperado.replace("agir botoes, agir tarefa <objetivo>",
                                    "agir botoes, agir programas, agir programa <nome>, agir tarefa <objetivo>", 1)
        pergunta = "'Pergunta sobre a fonte (até 300 caracteres; Enter para resumo): '"
        self.assertEqual(esperado.count(pergunta), 2)  # a da nuvem (a primeira) e a do analisar local, que não muda
        esperado = esperado.replace(pergunta, pergunta.replace("Pergunta sobre", "Pergunta à nuvem sobre"), 1)
        self.assertEqual(_ler(REVISADA_V1_8), esperado)

    def test_v1_9_so_muda_versao(self):
        self.assertEqual(_ler(REVISADA_V1_9), _ler(REVISADA_V1_8).replace("QUANTUM v1.8", "QUANTUM v1.9", 1))

    def test_v1_10_so_muda_versao(self):
        self.assertEqual(_ler(REVISADA), _ler(REVISADA_V1_9).replace("QUANTUM v1.9", "QUANTUM v1.10", 1))

    def test_v1_6_so_muda_a_versao_e_acrescenta_um_comando(self):
        esperado = _ler(REVISADA_V1_5).replace("QUANTUM v1.5", "QUANTUM v1.6", 1)
        self.assertEqual(_ler(REVISADA_V1_6), esperado.replace(
            "conferir auditoria, criar nota <nome>", "conferir auditoria, ensaio fontes, criar nota <nome>"))

    def test_referencia_da_v1_51_2_esta_congelada(self):
        texto = _ler(REFERENCIA)
        self.assertEqual(hashlib.sha256(texto.encode("utf-8")).hexdigest(), SHA256_REFERENCIA)
        self.assertIn("QUANTUM v1.51.2", texto)

    def test_cenarios_da_referencia_estao_todos_no_roteiro(self):
        nomes = list(transcricao.separar_cenarios(_ler(REFERENCIA)))
        roteiro = [c.nome for c in transcricao.CENARIOS]
        self.assertEqual([n for n in roteiro if n in nomes], nomes)
        # Cenário novo só entra declarado (e com texto na transcrição revisada).
        for nome in roteiro:
            if nome not in nomes:
                self.assertIn(nome, MUDANCAS_INTENCIONAIS)

    def test_comportamento_atual_igual_ou_mudanca_declarada(self):
        atual = transcricao.separar_cenarios(transcricao.gerar())
        referencia = transcricao.separar_cenarios(_ler(REFERENCIA))
        revisada = transcricao.separar_cenarios(_ler(REVISADA)) if REVISADA.exists() else {}
        for nome, texto in atual.items():
            with self.subTest(cenario=nome):
                if texto == referencia.get(nome):
                    continue
                self.assertIn(nome, MUDANCAS_INTENCIONAIS,
                              "diferença não declarada em relação à v1.51.2 (regressão)")
                self.assertEqual(texto, revisada.get(nome),
                                 "mudança declarada, mas diferente da transcrição revisada")

    def test_mudanca_declarada_tem_justificativa_e_existe(self):
        nomes = {c.nome for c in transcricao.CENARIOS}
        for nome, motivo in MUDANCAS_INTENCIONAIS.items():
            with self.subTest(cenario=nome):
                self.assertIn(nome, nomes)
                self.assertGreater(len(motivo.strip()), 20)


class TestRoteiroSemDadosReais(unittest.TestCase):
    def test_nenhum_pedido_sai_sem_ser_simulado(self):
        referencia = _ler(REFERENCIA)
        self.assertNotIn("destino não simulado", referencia)
        self.assertNotIn("!! EXCEÇÃO", referencia)
        self.assertNotIn(transcricao.CHAVES_FALSAS["TAVILY_API_KEY"], referencia)

    def test_biblioteca_do_cenario_e_a_temporaria(self):
        # A pasta biblioteca/ de verdade (arquivos do Flavio) nunca entra no roteiro.
        bloco = transcricao.separar_cenarios(_ler(REFERENCIA))["biblioteca"]
        self.assertIn("texto.txt — 39 bytes", bloco)
        self.assertEqual(bloco.count(" bytes\n"), 1)


if __name__ == "__main__":
    unittest.main()
