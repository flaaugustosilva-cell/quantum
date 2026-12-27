"""Menu e respostas por botão da janela do QUANTUM (menos digitação, pedido do Flavio de 26/12/2026).

Módulo puro: só listas e textos, sem Tk, sem rede, sem gravar. A `janela.py` desenha.

- Cada item do menu vira o MESMO comando que o Flavio digitaria: nada ganha poder novo, e o que pede
  autorização continua pedindo no guardião.
- Os botões de resposta valem só para perguntas da conversa. Pergunta do portão nunca passa por aqui.
- `parar` e `tela` já têm botão próprio, e `fila` só funciona no terminal: ficam fora do menu.
"""

import re
import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    nome: str            # o que aparece no menu
    comando: str         # o comando de sempre
    pergunta: str = ""   # o que falta escrever ("" = nada)
    botao: str = ""      # texto do botão que envia ou confirma
    confirmar: str = ""  # aviso que pede um segundo clique ("" = roda direto)


MENU = (
    ("Pesquisar", (
        Item("Pesquisar na internet…", "pesquisar", "O que você quer pesquisar?", "Pesquisar"),
        Item("Procurar na Wikipédia…", "wikipedia", "Qual assunto procurar na Wikipédia?", "Procurar"),
        Item("Procurar artigos científicos…", "artigos", "Artigos sobre qual assunto?", "Procurar"),
        Item("Ler uma página…", "ler", "Cole o link da página.", "Ler"),
        Item("Analisar o que acabei de ler", "analisar"),
        Item("Analisar com a IA da internet", "analisar nuvem"),
        Item("Ver as pesquisas desta conversa", "fontes"),
        Item("Comparar pesquisas com a IA da internet…", "sintetizar nuvem",
             "Quais números da lista de pesquisas? Exemplo: 1 2", "Comparar"),
        Item("Apagar as pesquisas desta conversa", "limpar fontes", botao="Apagar",
             confirmar="Apagar as pesquisas guardadas nesta conversa?"),
    )),
    ("Notas e arquivos", (
        Item("Criar uma nota…", "criar nota", "Qual o nome da nota?", "Continuar"),
        Item("Ver o que dá para desfazer", "desfazer"),
        Item("Ver minha biblioteca", "biblioteca"),
        Item("Abrir um arquivo da biblioteca…", "biblioteca", "Qual o nome do arquivo?", "Abrir"),
        Item("Procurar na biblioteca…", "biblioteca buscar", "Quais palavras procurar?", "Procurar"),
        Item("Conferir um arquivo baixado…", "conferir arquivo",
             "Qual o nome do arquivo na pasta Downloads?", "Conferir"),
    )),
    ("Mexer na tela", (
        Item("1. Escolher a janela", "agir janela"),
        Item("2. Pedir uma tarefa…", "agir tarefa", "O que devo fazer na janela escolhida?", "Pedir"),
        Item("Só mostrar os passos, sem fazer…", "agir ensaio", "Qual tarefa devo planejar?", "Mostrar"),
        Item("Ver os botões que reconheço", "agir botoes"),
        Item("Liberar tarefas mais longas nesta janela", "agir liberar", botao="Liberar",
             confirmar="Aceitar listas de até 15 passos nesta janela e nas que ela abrir?"),
        Item("Esquecer a janela escolhida", "agir fim"),
    )),
    ("Meu PC", (
        Item("Como está o meu computador", "sistema"),
        Item("Conferir a proteção do Windows", "seguranca"),
        Item("Conferir o som", "audio"),
        Item("Conferir se um link é suspeito…", "checar link", "Cole o link. Ele não será aberto.", "Conferir"),
        Item("Procurar uma falha de segurança pelo código…", "cve", "Qual o código? Exemplo: CVE-2021-44228", "Procurar"),
    )),
    ("Memória", (
        Item("O que você sabe sobre mim", "fatos"),
        Item("Procurar perguntas parecidas…", "casos semelhantes", "Parecidas com qual pergunta?", "Procurar"),
        Item("Registrar uma experiência", "registrar experiencia"),
        Item("Procurar uma experiência…", "buscar experiencia", "Quais palavras procurar?", "Procurar"),
        Item("TEIA: ver o que ela guardou", "teia pedidos"),
        Item("TEIA: aprender com as minhas conversas", "teia guardar ligado", botao="Ligar",
             confirmar="Guardar, só neste PC, suas frases, os comandos que usar e as perguntas de aula que ela errar, e treinar a TEIA sozinha com isso?"),
        Item("TEIA: parar de guardar", "teia guardar desligado"),
        Item("TEIA: ver as perguntas de aula que ela errou", "teia erros"),
        Item("TEIA: comparar com a versão anterior", "teia comparar"),
        Item("TEIA: voltar à versão anterior", "teia voltar", botao="Voltar",
             confirmar="Desfazer o último treino da TEIA com as suas frases?"),
        Item("TEIA: apagar tudo o que ela guardou", "teia pedidos apagar tudo", botao="Apagar tudo",
             confirmar="Apagar as frases, os comandos e as perguntas de aula que a TEIA guardou, e o que ela aprendeu com isso? Não dá para desfazer."),
    )),
    ("Ajustes", (
        Item("Usar a IA deste PC", "usar local"),
        Item("Escolher a IA sozinho", "usar automatico"),
        Item("Usar a IA da internet (Ollama)", "usar nuvem", botao="Usar a internet",
             confirmar="Suas próximas mensagens vão sair do computador, para o Ollama. Continuar?"),
        Item("Usar a IA da internet (Groq)", "usar groq", botao="Usar a internet",
             confirmar="Suas próximas mensagens vão sair do computador, para o Groq. Continuar?"),
        Item("Respostas melhores e mais lentas", "pensar ligado"),
        Item("Respostas mais rápidas", "pensar desligado"),
        Item("Conferir as respostas com outra IA da internet: ligar", "verificar ligado"),
        Item("Conferir as respostas com outra IA da internet: desligar", "verificar desligado"),
        Item("Entender pedidos sem comando: ligar", "planejar ligado"),
        Item("Entender pedidos sem comando: desligar", "planejar desligado"),
        Item("Sugestões da TEIA: ligar", "teia ligado"),
        Item("Sugestões da TEIA: desligar", "teia desligado"),
        Item("Como estou funcionando", "status"),
        Item("Fechar o QUANTUM", "sair", botao="Fechar", confirmar="Fechar o QUANTUM?"),
    )),
    ("Mais", (
        Item("Ver tudo o que sei fazer", "ajuda"),
        Item("Ver a versão", "versao"),
        Item("Ver as IAs disponíveis", "provedores"),
        Item("Trocar o modelo da IA deste PC…", "usar modelo", "Qual o nome do modelo?", "Trocar"),
        Item("Melhorar uma frase…", "melhorar frase", "Qual frase?", "Melhorar"),
        Item("Conferir o registro do guardião", "conferir auditoria"),
        Item("Conferir o meu próprio código", "auditar codigo"),
        Item("Sugerir melhorias para mim", "propor melhorias"),
        Item("A última resposta pedia: IA rápida", "corrigir rota rápido"),
        Item("A última resposta pedia: IA inteligente", "corrigir rota inteligente"),
        Item("A última resposta pedia: IA da internet", "corrigir rota nuvem"),
        Item("Estudo da gravidade", "gravidade"),
    )),
)

# Comandos da lista que não entram no menu, e por quê.
FORA_DO_MENU = {
    "parar": "tem botão próprio",
    "tela [pergunta]": "tem botão próprio (Ver a tela)",
    "teia erros ligado": "o botão 'TEIA: aprender com as minhas conversas' já faz isto junto com as frases",
    "teia erros desligado": "o botão 'TEIA: aprender com as minhas conversas' já faz isto junto com as frases",
    "teia erros apagar tudo": "'TEIA: apagar tudo o que ela guardou' já apaga",
    "fila": "pede o código da conta e só funciona no terminal",
    "agir <objetivo>": "o menu usa agir tarefa, que faz o mesmo e mostra a lista",
}


def _sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def _ajeitar(comando, texto):
    """(texto no formato que o comando aceita, None) ou (None, o que corrigir).

    Sem isto, uma resposta fora do formato viraria conversa e, com a IA da internet ligada, sairia do PC.
    """
    if comando in ("pesquisar", "wikipedia", "artigos"):
        texto = texto.rstrip("?!. ")
        return (texto, None) if texto else (None, "Escreva o assunto.")
    if comando == "criar nota":  # o nome vira nome de arquivo: "Lista de compras" -> "Lista-de-compras"
        nome = re.sub(r"[^A-Za-z0-9_]+", "-", _sem_acento(re.sub(r"\.md$", "", texto, flags=re.I))).strip("-_")
        return (nome, None) if nome else (None, "O nome precisa ter letras ou números.")
    if comando == "sintetizar nuvem":
        numeros = re.findall(r"[0-9]+", texto)
        if not numeros or re.sub(r"[0-9]+|[\s,;.]|\be\b", "", texto) or any(len(n) > 4 for n in numeros):
            return None, "Escreva só os números da lista. Exemplo: 1 2"
        return " ".join(numeros), None
    if comando == "cve":
        achado = re.fullmatch(r"(?:cve)?\W*([0-9]{4})\W+([0-9]{4,})\W*", texto, re.I)
        return (f"CVE-{achado[1]}-{achado[2]}", None) if achado else (None, "Use este formato: CVE-2021-44228")
    if comando in ("ler", "checar link", "usar modelo") and len(texto.split()) != 1:
        return None, "Cole só o link, sem outras palavras." if comando != "usar modelo" else "Escreva só o nome do modelo."
    if comando == "ler" and texto.endswith("?"):
        return None, "Tire o ponto de interrogação do fim do link."
    return texto, None


def montar(item, texto=""):
    """(a linha que o Flavio digitaria para este item, None) ou (None, o que corrigir)."""
    if not item.pergunta:
        return item.comando, None
    texto, corrigir = _ajeitar(item.comando, texto.strip())
    return (None, corrigir) if corrigir else (f"{item.comando} {texto}", None)


def palavra_que_vale_sempre(texto):
    """"parar" ou "sair" se for só isso, mesmo escrito no lugar do que o menu perguntou; senão, None."""
    achado = re.fullmatch(r"(parar|sair)[\s.!]*", texto.strip().casefold())
    return achado[1] if achado else None


CANCELAR = object()  # o botão desiste da pergunta: o núcleo recebe "sem resposta", que já vale não
PROMPT_NOTA = "> "

_SIM_NAO = (("Sim", "sim"), ("Não", "nao"))

# (texto exato da pergunta, texto simples para mostrar, botões). Pergunta que não está aqui fica sem botão.
_RESPOSTAS = (
    *((f"Qual era? ({'/'.join(n)}/nenhuma): ", "Qual era a resposta certa?",
       (*((x, x) for x in n), ("Nenhuma: perguntar à IA", "nenhuma"))) for n in ("1", "12", "123")),
    ("Continuar mesmo assim? Digite sim: ", "Continuar mesmo assim?", (("Continuar", "sim"), ("Não continuar", "nao"))),
    ("Executar? (s/n): ", "Posso fazer isso?", _SIM_NAO),
    (PROMPT_NOTA, "Escreva a nota. Quando terminar, clique em Salvar nota.",
     (("Salvar nota", "fim"), ("Desistir da nota", CANCELAR))),
    ("Verificada? (sim/não): ", "Essa solução foi conferida?", _SIM_NAO),
    ("Gravar? (sim/não): ", "Gravar esta experiência?", (("Gravar", "sim"), ("Não gravar", "nao"))),
    ("Eficácia (resolveu/parcial/nao_resolveu/nao_verificado): ", "Resolveu o problema?",
     (("Resolveu", "resolveu"), ("Em parte", "parcial"), ("Não resolveu", "nao_resolveu"),
      ("Ainda não sei", "nao_verificado"))),
    ("Origem (flavio/sistema/modelo_local/modelo_nuvem/externo): ", "De onde veio?",
     (("De mim", "flavio"), ("Do sistema", "sistema"), ("Da IA deste PC", "modelo_local"),
      ("Da IA da internet", "modelo_nuvem"), ("De fora", "externo"))),
)
# Perguntas com um número no meio: vale o começo.
_COMECOS = (
    ("Pergunta sobre a fonte (", "O que você quer saber sobre o texto?", (("Só resumir", ""),)),
    ("Pergunta para a síntese (", "O que você quer comparar?", (("Comparação geral", ""),)),
)


def respostas(prompt):
    """(texto simples, botões) para uma pergunta da conversa; (None, ()) se ela não é conhecida."""
    for exato, texto, botoes in _RESPOSTAS:
        if prompt == exato:
            return texto, botoes
    for comeco, texto, botoes in _COMECOS:
        if prompt.startswith(comeco):
            return texto, botoes
    return None, ()
