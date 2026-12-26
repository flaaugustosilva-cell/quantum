"""Pedidos do Flavio guardados no PC para treinar a TEIA (só depois de `teia guardar ligado`).

Só este registro e o `registro_erros_teia.py` guardam texto livre, então as regras são estreitas:
- nasce DESLIGADO; a escolha fica gravada no próprio arquivo e o QUANTUM avisa ao abrir;
- só entra o que o Flavio digitou, nunca resposta, fonte, histórico ou erro;
- fica de fora a frase com o nome salvo do Flavio, contato, número longo, sinal de senha ou chave,
  assunto sensível, nota ou biblioteca. É um filtro por padrões: nome de outra pessoa pode passar;
- fica em `dados/`, fora do Git; nada é enviado, e nenhum modelo lê este arquivo;
- limites de 2 MiB por arquivo e 500 letras por frase; `teia pedidos apagar tudo` apaga.

Formato (o mesmo do app do celular): um JSON por linha,
{"v": 1, "quando": "2026-12-23T15:04-03:00", "origem": "texto", "texto": "...", "entendido": "..."}.
A linha sem "texto" e com "guardar" diz se o registro está ligado (vale a última). A linha com "comando" guarda só o nome
de um comando sem argumento ("status"), digitado ou clicado no menu: depois de uma frase mal entendida, ele mostra o que o
Flavio queria. "Não é isso" e a pergunta repetida entram como frases comuns, na ordem em que foram ditas.
"""

import datetime
import json
import os
import re

from caminhos_dados import ancorar, caminho_dados, garantir_pasta
from experiencias import mascarar_texto
from limpeza_texto import limpar_linha
from modo_automatico import contem_dados_sensiveis, contem_identificadores_ou_contatos
from privacidade import (
    contem_dado_pessoal_nuvem,
    motivo_bloqueio_consulta_externa,
    pergunta_se_apresenta,
    sem_acentos_minusculo,
)


# O nome segue o padrão `quantum_casos*`, já coberto pelo .gitignore e pela R3 da auditoria.
ARQUIVO_PEDIDOS = caminho_dados("quantum_casos_pedidos.jsonl")
LIMITE_ARQUIVO_BYTES = 2 * 1024 * 1024
MAX_TEXTO = 500  # igual ao app do celular
MAX_ENTENDIDO = 40

GRAVADO = "gravado"
LIMITE = "limite"
DESLIGADO = "desligado"
FORA = "fora"
FALHOU = "falhou"

_PALAVRAS_DE_SEGREDO = re.compile(
    r"\b(?:senhas?|password|token|pin|cvv|cpf|cnpj|rg|cartao|pix|secret|chaves?|api key|cvc|otp)\b"
    # "Código" com cara de segredo, mesmo curto ou sem número: de acesso, do banco, por SMS, de uso único...
    r"|\bcodigos?\b(?:\s+[a-z]+){0,2}\s+(?:acesso|autenticacao|banco|celular|cofre|confirmacao|e-?mail|entrada|login|"
    r"porta|portao|alarme|seguranca|sms|uso unico|verificacao|whatsapp|wifi|wi-fi)\b"
    r"|\bcodigos?\b\s*[:=]|\bcodigos?\b[^\d\n]{0,40}\d(?:[\s.-]?\d){2}|\d(?:[\s.-]?\d){2}[^\d\n]{0,25}\bcodigos?\b"
)
# Vida pessoal, e o que tem lugar próprio (notas e biblioteca nunca entram aqui).
_ASSUNTO_PESSOAL = re.compile(
    r"\b(?:rua|avenida|moro|enderecos?|gravida|medic[oa]s?|hospita(?:l|is)|remedios?|salarios?|dividas?|"
    r"notas?|anotac\w*|anot[aeo]\w*|bibliotecas?|"
    # saúde
    r"doen\w+|quimioterapia|radioterapia|hiv|aids|cancer|exames?|cirurgia|internad[oa]|depress\w+|ansiedade|terapia|terapeuta|"
    r"psicolog[oa]|psiquiatra|gravidez|menstrua\w*|sintomas?|diagnosticad[oa]|"
    # família e dinheiro dele
    r"(?:meu|minha|meus|minhas) (?:mae|pai|pais|filh[oa]s?|esposa|marido|mulher|namorad[oa]|irma|irmao|irmaos|irmas|avo|avos|ti[oa]s?|"
    r"prim[oa]s?|sogr[oa]s?|chefe|amig[oa]s?|vizinh[oa]|familia|cunhad[oa]|conta|saldo|renda|fatura)|(?:devo|deve|ganho|pago|recebi|recebo) (?:r\$ ?)?\d+)\b"
)
# "@lilas" e "exemplo.org/interno": contato e endereço, mesmo sem http.
_CONTATO = re.compile(r"(?<!\w)@\w{2,}|\b[\w-]+(?:\.[\w-]+)*\.(?:com|org|net|br|io|app|gov|edu|dev|me|ai|info|pt)\b", re.IGNORECASE)
# Seis algarismos ou mais, mesmo separados por ponto, traço, barra, parêntese ou espaço.
_NUMERO_LONGO = re.compile(r"\d(?:[\s.\-/()]*\d){5,}")
# Letras e números misturados numa palavra comprida: cara de chave ou código.
_CARA_DE_CHAVE = re.compile(r"(?=[\w\-]*\d)(?=[\w\-]*[A-Za-z])[\w\-]{12,}")


def _palavra_solta_com_numero(texto):
    """Uma palavra só, com letra e número: pode ser uma senha digitada por engano."""
    palavra = texto.strip()
    return (len(palavra.split()) == 1 and any(c.isdigit() for c in palavra)
            and any(c.isalpha() for c in palavra))


def pode_guardar(texto, fatos):
    """True só para uma frase comum, sem sinal de dado pessoal ou segredo."""
    if not isinstance(texto, str) or not 2 <= len(texto.strip()) <= MAX_TEXTO:
        return False
    if not texto.strip().isprintable():
        return False
    return not (
        contem_dado_pessoal_nuvem(fatos, texto)
        or pergunta_se_apresenta(texto)
        or motivo_bloqueio_consulta_externa(fatos, texto) is not None
        or contem_dados_sensiveis(texto)
        or contem_identificadores_ou_contatos(texto)
        or mascarar_texto(texto) != texto
        or _PALAVRAS_DE_SEGREDO.search(sem_acentos_minusculo(texto))
        or _ASSUNTO_PESSOAL.search(sem_acentos_minusculo(texto))
        or _CONTATO.search(texto)
        or _palavra_solta_com_numero(texto)
        or _NUMERO_LONGO.search(texto)
        or _CARA_DE_CHAVE.search(texto)
    )


def _agora():
    return datetime.datetime.now().astimezone().isoformat(timespec="minutes")


def _gravar(registros, apagar=False, arquivo=None):
    """Única função que escreve: acrescenta linhas ou, com `apagar`, recomeça o arquivo.

    O limite vale para frases; a escolha de ligar ou desligar sempre cabe.
    `arquivo` é só do `registro_erros_teia.py`, que grava com as mesmas regras."""
    destino = ancorar(arquivo or ARQUIVO_PEDIDOS)
    dados = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in registros)
    try:
        garantir_pasta(destino)
        tamanho = os.path.getsize(destino) if os.path.exists(destino) else 0
        tem_frase = any("guardar" not in r and "treino" not in r for r in registros)
        if not apagar and tem_frase and tamanho + len(dados.encode("utf-8")) > LIMITE_ARQUIVO_BYTES:
            return LIMITE
        if tamanho and not apagar:
            with open(destino, "rb") as leitura:
                leitura.seek(-1, os.SEEK_END)
                if leitura.read(1) != b"\n":  # linha cortada por queda de energia: não gruda nela
                    dados = "\n" + dados
        with open(destino, "w" if apagar else "a", encoding="utf-8", newline="\n") as saida:
            saida.write(dados)
        return GRAVADO
    except (OSError, UnicodeError):
        return FALHOU


def _linhas(arquivo=None, avisar=False):
    """Lê o arquivo; linha estragada é ignorada. Com `avisar`, falha de leitura não vira lista vazia: sobe o OSError."""
    try:
        with open(ancorar(arquivo or ARQUIVO_PEDIDOS), "rb") as entrada:
            tamanho = entrada.seek(0, os.SEEK_END)
            entrada.seek(max(0, tamanho - 2 * LIMITE_ARQUIVO_BYTES))  # sempre o fim do arquivo
            texto = entrada.read().decode("utf-8", errors="replace")
    except FileNotFoundError:
        return []
    except OSError:
        if avisar:
            raise
        return []
    saida = []
    for linha in texto.split("\n"):
        try:
            registro = json.loads(linha)
        except (ValueError, RecursionError):
            continue
        if isinstance(registro, dict):
            saida.append(registro)
    return saida


def _fim_cortado(arquivo=None):
    """A última linha está incompleta (queda de energia no meio da gravação)?"""
    try:
        with open(ancorar(arquivo or ARQUIVO_PEDIDOS), "rb") as entrada:
            tamanho = entrada.seek(0, os.SEEK_END)
            entrada.seek(max(0, tamanho - 8192))
            fim = entrada.read()
    except OSError:
        return False
    if not fim or fim.endswith(b"\n"):
        return False
    try:
        return not isinstance(json.loads(fim.split(b"\n")[-1].decode("utf-8")), dict)
    except (ValueError, RecursionError):
        return True


def esta_ligado():
    """A última escolha gravada; sem escolha, sem arquivo ou com a última linha cortada, desligado."""
    if _fim_cortado():
        return False  # a linha perdida podia ser um "desligar"
    for registro in reversed(_linhas()):
        if "texto" not in registro and isinstance(registro.get("guardar"), bool):
            return registro["guardar"]
    return False


def ligar(ligado):
    return _gravar([{"v": 1, "quando": _agora(), "guardar": bool(ligado)}])


def guardar(texto, entendido, fatos):
    """Guarda uma frase digitada. `entendido` é o comando que o QUANTUM reconheceu, ou ''.

    A escolha é lida no arquivo a cada frase: outra janela do QUANTUM pode ter desligado depois que esta abriu."""
    if not esta_ligado():
        return DESLIGADO
    if not pode_guardar(texto, fatos):
        return FORA
    registro = {"v": 1, "quando": _agora(), "origem": "texto", "texto": texto.strip()}
    if entendido:
        registro["entendido"] = str(entendido)[:MAX_ENTENDIDO]
    return _gravar([registro])


def guardar_comando(nome):
    """Guarda só o nome de um comando sem argumento, digitado ou clicado."""
    if not esta_ligado():
        return DESLIGADO
    return _gravar([{"v": 1, "quando": _agora(), "comando": str(nome)[:MAX_ENTENDIDO]}])


def registros():
    """Tudo o que está no arquivo, para o treino. Sobe o OSError se não conseguir ler."""
    return _linhas(avisar=True)


def marcar_treino(acao, dados=None):
    """Anota o resultado de um treino ("entrou", "recusada") ou a volta ("voltou"): só datas, contagens e a marca.

    Treinar pede a coleta ligada; voltar atrás vale sempre."""
    if acao != "voltou" and not esta_ligado():
        return DESLIGADO
    return _gravar([{"v": 1, "quando": _agora(), "treino": acao, **(dados or {})}])


def guardar_mostrou(nome):
    """Guarda, logo depois da frase, o que a TEIA mostrou: o nome de um comando sem argumento ou "aula"."""
    if not esta_ligado():
        return DESLIGADO
    return _gravar([{"v": 1, "quando": _agora(), "mostrou": str(nome)[:MAX_ENTENDIDO]}])


def guardar_pulo():
    """Marca que ali houve uma frase que o filtro deixou de fora, sem nada dela: o treino não liga a anterior à seguinte."""
    if not esta_ligado():
        return DESLIGADO
    return _gravar([{"v": 1, "quando": _agora(), "fora": True}])


def pedidos():
    """As frases guardadas, limpas para a tela. Sobe o OSError se não conseguir ler."""
    return [limpar_linha(r["texto"], MAX_TEXTO) for r in _linhas(avisar=True) if isinstance(r.get("texto"), str)]


def comandos():
    """Os nomes dos comandos guardados, limpos para a tela."""
    return [limpar_linha(r["comando"], MAX_ENTENDIDO) for r in _linhas(avisar=True) if isinstance(r.get("comando"), str)]


def apagar_tudo(ligado):
    """Apaga todas as frases e grava só a escolha de guardar ou não. Nunca religa: só fica ligado se
    esta sessão (`ligado`) e o arquivo disserem que está."""
    return _gravar([{"v": 1, "quando": _agora(), "guardar": bool(ligado) and esta_ligado()}], apagar=True)
