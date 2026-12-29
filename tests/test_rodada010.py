"""Rodada 010: entender o pedido em linguagem comum.

Critério de pronto escrito ANTES das regras (28/12/2026) e não muda depois: todas as frases de ACEITAS viram exatamente o
comando ao lado, e nenhuma de RECUSADAS vira pedido de tela, comando ou aviso. As frases são do próprio autor das regras:
medem o que foi combinado, não a fala do Flavio (ele ainda não mandou exemplos reais).
"""

import unittest
from datetime import datetime

import pedido_comum
import proposta_comando

AGORA = datetime(2026, 12, 28, 14, 30)

ACEITAS = {
    # abrir programas (cada abertura pede o próprio sim no guardião)
    "abra o Chrome": "agir programa Chrome",
    "Abre a calculadora, por favor": "agir programa calculadora",
    "pode abrir o bloco de notas?": "agir programa bloco de notas",
    "quero que você abra o Explorador de Arquivos": "agir programa Explorador de Arquivos",
    "me abre o WhatsApp": "agir programa WhatsApp",
    "eu quero abrir o Word": "agir programa Word",
    "abrir o programa Anki": "agir programa Anki",
    "Quantum, abra o Anki": "agir programa Anki",
    "abra as configurações": "agir programa configurações",
    # abrir e fazer, ou agir na janela
    "abra o Bloco de Notas e escreva lista de compras": "agir tarefa abra o Bloco de Notas e escreva lista de compras",
    "abre o Chrome, depois pesquise gatos": "agir tarefa abre o Chrome, depois pesquise gatos",
    "clique em Arquivo": "agir tarefa clique em Arquivo",
    "clica no botão Salvar": "agir tarefa clica no botão Salvar",
    "aperte o botão igual": "agir tarefa aperte o botão igual",
    "aperte Enter": "agir tarefa aperte Enter",
    "digite Olá no campo Nome": "agir tarefa digite Olá no campo Nome",
    "escreva bom dia no bloco de notas": "agir tarefa escreva bom dia no bloco de notas",
    "por favor, feche o bloco de notas": "agir tarefa feche o bloco de notas",
    # ler o que o próprio QUANTUM sabe (nada sai nem muda)
    "o que você sabe fazer?": "ajuda",
    "o que posso te pedir": "ajuda",
    "me ajuda": "ajuda",
    "como está o meu computador?": "sistema",
    "meu pc está lento": "sistema",
    "como tá o notebook": "sistema",
    "mostre o status": "status",
    "me mostra o status, por favor": "status",
    "qual é a sua versão?": "versao",
    "o que você lembra de mim?": "fatos",
    "o que você sabe sobre mim?": "fatos",
    "quais pesquisas eu fiz?": "fontes",
    "mostre as fontes": "fontes",
    "o som está funcionando?": "audio",
    "que programas você consegue abrir?": "agir programas",
    "o que tem na minha tela?": "tela",
    "olhe a minha tela": "tela",
}

# Pedidos que o QUANTUM não sabe fazer: ele diz isso, em vez de deixar o modelo fingir que fez.
AVISOS = (
    "aumenta o volume", "pode abaixar o brilho?", "desligue o computador", "reinicie o PC, por favor",
    "toque uma música", "manda um whatsapp para a Maria", "envie um e-mail para o João", "faça um pix para a Ana",
    "ligue para o meu pai", "crie uma nota chamada ideias", "use a nuvem",
)

RECUSADAS = (
    "Escreva como uma carga se move no campo elétrico", "Escreva um texto sobre a vida no campo",
    "escreva uma fórmula no Excel que some a coluna A", "Abri o Chrome e travou", "abra uma discussão sobre ética",
    "quero abrir um MEI", "como abrir uma empresa?", "abra o capítulo 3", "abra o resultado 1", "abra a biblioteca",
    "abra o arquivo aula.md", "abra sua mente", "abre https://a.com", "abra o QUANTUM Estudar", "aperte o cinto",
    "clique é uma palavra engraçada", "o que é um computador?", "como está o tempo hoje?", "como está a Maria?",
    "escreva um poema", "que horas são em Tóquio?", "que dia é o Natal?", "como abrir o Chrome", "abra a porta e entre",
    "abra um caminho novo para a paz mundial", "iniciar", "abrir", "", "como calcular o volume de uma esfera?",
    "uma mensagem de aniversário para um amigo", "o que você sabe sobre Newton?", "o que você sabe fazer com frações?",
    "use a nuvem de palavras no texto", "abra mão disso", "toque no assunto com cuidado",
)

PESQUISAS = {
    "procura no google o preço do arroz": ("pesquisar", "o preço do arroz"),  # a consulta vai como ele disse
    "pesquisa na internet a regra do impedimento": ("pesquisar", "a regra do impedimento"),
    "busque a regra do impedimento na internet": ("pesquisar", "a regra do impedimento"),
    "procure fotossíntese na wikipédia": ("wikipedia", "fotossíntese"),
}
NAO_SAO_PESQUISA = ("procura no meu texto os erros de português", "pesquise na memória o que eu disse",
                    "o que a internet mudou no mundo?")


# Apontadas pela revisão independente depois do critério acima (28/12/2026): somam-se a ele, não o mudam.
DA_REVISAO = (
    "diminuir o volume de um gás aumenta a pressão?", "tocar música ajuda a estudar?", "tocar música ajuda a estudar",
    "fazer pix é seguro?", "crie uma nota de repúdio sobre o desmatamento", "selecione na tabela periódica os metais alcalinos",
    "clicar em links suspeitos pode infectar o PC?", "escreva as equações de Maxwell no campo magnético",
    "escreva três exemplos de energia no campo gravitacional", "abra as inscrições", "abre colchetes", "quero abrir os poros",
)
PESQUISAS_DA_REVISAO = (  # substantivo, e o comando exato `pesquisar` (que segue para o mesmo destino de sempre)
    "pesquisa científica na internet", "busca por privacidade na internet", "pesquisar fotossíntese na wikipédia",
)


class TestDaRevisao(unittest.TestCase):
    def test_estudo_nao_vira_acao_nem_aviso(self):
        for frase in DA_REVISAO:
            self.assertIsNone(pedido_comum.entender(frase, AGORA), frase)

    def test_substantivo_e_comando_exato_nao_mudam(self):
        for frase in PESQUISAS_DA_REVISAO:
            self.assertIsNone(proposta_comando.identificar_proposta(frase), frase)


class TestEntendimento(unittest.TestCase):
    def test_aceitas_viram_exatamente_o_comando(self):
        for frase, comando in ACEITAS.items():
            self.assertEqual(pedido_comum.entender(frase, AGORA), ("comando", comando), frase)

    def test_o_que_nao_faco_vira_aviso(self):
        for frase in AVISOS:
            pedido = pedido_comum.entender(frase, AGORA)
            self.assertIsNotNone(pedido, frase)
            self.assertEqual(pedido[0], "orientar", frase)

    def test_recusadas_seguem_para_a_conversa(self):
        for frase in RECUSADAS:
            self.assertIsNone(pedido_comum.entender(frase, AGORA), frase)

    def test_so_pedido_de_tela_exige_clique_na_voz(self):
        for frase, comando in ACEITAS.items():
            self.assertEqual(pedido_comum.acao_de_tela(frase), comando.startswith(("agir ", "tela")), frase)
        for frase in AVISOS + RECUSADAS:
            self.assertFalse(pedido_comum.acao_de_tela(frase), frase)

    def test_pesquisas_em_linguagem_comum_ainda_pedem_o_sim(self):
        for frase, (comando, argumento) in PESQUISAS.items():
            proposta = proposta_comando.identificar_proposta(frase)
            self.assertIsNotNone(proposta, frase)
            self.assertEqual((proposta.comando, proposta.argumento, proposta.nivel), (comando, argumento, 2), frase)
        for frase in NAO_SAO_PESQUISA:
            proposta = proposta_comando.identificar_proposta(frase)
            self.assertTrue(proposta is None or proposta.nivel == 1, frase)


if __name__ == "__main__":
    unittest.main()
