"""Etapa 1 do plano "tarefa inteira na tela" (24/12/2026): lê os NOMES dos botões e campos de uma janela. Só leitura.

Desenho em `docs/tela_etapa1_ler_botoes.md`. Usa a UI Automation, o recurso do Windows que os leitores de tela usam.

O que este módulo NÃO faz: clicar, digitar, mudar foco, mudar texto, ler o conteúdo digitado num campo, tirar imagem,
usar a rede ou gravar em disco. A garantia não é só a intenção: `ctypes` aqui é uma exceção FECHADA da auditoria
(`auditoria_codigo._CTYPES_PERMITIDO`), com as funções abaixo e nenhuma outra. A mesma biblioteca do Windows tem funções
que apertam botões (`InvokePattern_Invoke`, `ValuePattern_SetValue`); elas estão fora da lista, e usá-las reprova a suíte.
- `uiautomationcore`: `UiaNodeFromHandle`, `UiaFind`, `UiaNodeRelease`. São as funções diretas, que a Microsoft mantém
  por compatibilidade. A alternativa (COM) chama funções por posição na memória, o que a auditoria não consegue vigiar.
- `oleaut32`: ler e liberar a tabela que o Windows devolve. `kernel32`: `lstrcpynW`, que copia um texto com limite.

Etapa do ciclo: perceber. Nível de autonomia: 1 (só observa, quando o Flavio pede).
"""

import math
import struct

import porta_acao

NOME_LER = "ler_botoes_tela"
NOME_TAREFA = "tarefa_tela"  # etapa 3: procura o alvo pelo nome na hora de agir

# Propriedades pedidas ao Windows, nesta ordem. O valor digitado num campo (ValueValue) não está na lista de propósito.
_PROPRIEDADES = (30003, 30005, 30010, 30022, 30016, 30019, 30001, 30008)
_CAMPOS = ("tipo", "nome", "ativo", "fora_da_tela", "controle", "senha", "caixa", "foco")  # caixa = (esquerda, topo, direita, baixo)
_PROFUNDIDADE = 40
MAX_ELEMENTOS = 5000
MAX_LETRAS = 255  # igual ao MAX_TITULO_LIDO do `agir`: título que chega aí pode ter perdido o fim, e é recusado
MAX_LETRAS_MOSTRADAS = 120
MAX_MOSTRADOS = 60
NAVEGADORES = ("msedge.exe", "chrome.exe", "firefox.exe", "brave.exe", "opera.exe")

TIPOS = {
    50000: "botão", 50002: "caixa de marcar", 50003: "caixa de escolha", 50004: "campo de texto", 50005: "link",
    50007: "item de lista", 50011: "item de menu", 50013: "opção", 50015: "controle deslizante", 50016: "campo de número",
    50019: "aba", 50024: "item de árvore", 50030: "área de texto", 50031: "botão com menu",
}


class ErroLeitura(Exception):
    """Não deu para ler a janela; a mensagem é segura para a tela."""


def _bibliotecas():
    import ctypes
    uiautomationcore = ctypes.WinDLL("uiautomationcore")
    oleaut32 = ctypes.WinDLL("oleaut32")
    kernel32 = ctypes.WinDLL("kernel32")
    return ctypes, uiautomationcore, oleaut32, kernel32


class LeitorBotoesWindows:
    """Implementação real (só Windows). Os testes usam um leitor falso com o mesmo método."""

    def ler(self, janela):
        """[{os `_CAMPOS`}]; o primeiro é a própria janela."""
        porta_acao.exigir_autorizacao(NOME_LER, NOME_TAREFA)
        ctypes, uiautomationcore, oleaut32, kernel32 = _bibliotecas()
        no = ctypes.c_void_p()
        if uiautomationcore.UiaNodeFromHandle(ctypes.c_void_p(int(janela)), ctypes.byref(no)) < 0 or not no.value:
            raise ErroLeitura("O Windows não deixou ler essa janela.")
        # As estruturas vão como bytes, no formato do Windows (`struct` "@" alinha igual).
        todos = ctypes.create_string_buffer(struct.pack("@i", 0))  # ConditionType_True
        ids = ctypes.create_string_buffer(struct.pack("@%di" % len(_PROPRIEDADES), *_PROPRIEDADES))
        busca = ctypes.create_string_buffer(struct.pack("@iiiP", _PROFUNDIDADE, 0, 0, ctypes.addressof(todos)))
        pedido = ctypes.create_string_buffer(struct.pack(  # só o próprio elemento, só estas propriedades, sem guardar nós
            "@PiPiPii", ctypes.addressof(todos), 1, ctypes.addressof(ids), len(_PROPRIEDADES), 0, 0, 0))
        tabela, deslocamentos, arvores = ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_void_p()
        try:
            codigo = uiautomationcore.UiaFind(no, busca, pedido, ctypes.byref(tabela), ctypes.byref(deslocamentos),
                                              ctypes.byref(arvores))
            if codigo < 0 or not tabela.value:
                raise ErroLeitura("O Windows não respondeu com os nomes dessa janela.")
            return self._linhas(tabela)
        finally:
            for lista in (tabela, deslocamentos, arvores):
                if lista.value:
                    oleaut32.SafeArrayDestroy(lista)
            uiautomationcore.UiaNodeRelease(no)

    @staticmethod
    def _linhas(tabela):
        ctypes, uiautomationcore, oleaut32, kernel32 = _bibliotecas()
        limites = ctypes.create_string_buffer(8)
        if oleaut32.SafeArrayGetDim(tabela) != 2:
            raise ErroLeitura("O Windows respondeu num formato que não conheço.")
        oleaut32.SafeArrayGetUBound(tabela, 1, limites)
        ultima_linha = struct.unpack_from("@i", limites)[0]
        oleaut32.SafeArrayGetUBound(tabela, 2, limites)
        # Coluna 0 = o nó (vazio, porque não foi pedido); as propriedades vêm depois.
        if struct.unpack_from("@i", limites)[0] != len(_PROPRIEDADES):
            raise ErroLeitura("O Windows respondeu num formato que não conheço.")
        linhas = []
        for linha in range(min(ultima_linha + 1, MAX_ELEMENTOS)):
            valores = []
            for coluna in range(1, len(_PROPRIEDADES) + 1):
                variante = ctypes.create_string_buffer(24)
                posicao = ctypes.create_string_buffer(struct.pack("@ii", linha, coluna))
                if oleaut32.SafeArrayGetElement(tabela, posicao, variante) < 0:
                    raise ErroLeitura("O Windows respondeu num formato que não conheço.")
                try:
                    formato = struct.unpack_from("@H", variante)[0]
                    if formato == 8:  # texto
                        endereco = ctypes.c_void_p(struct.unpack_from("@P", variante, 8)[0])
                        texto = ctypes.create_unicode_buffer(MAX_LETRAS + 1)
                        if endereco.value:
                            kernel32.lstrcpynW(texto, endereco, MAX_LETRAS + 1)
                        valores.append(texto.value)
                    elif formato == 3:  # número
                        valores.append(struct.unpack_from("@i", variante, 8)[0])
                    elif formato == 11:  # sim ou não
                        valores.append(struct.unpack_from("@h", variante, 8)[0] != 0)
                    elif formato == 0x2005:  # lista de números: posição na tela (esquerda, topo, largura, altura)
                        lista = ctypes.c_void_p(struct.unpack_from("@P", variante, 8)[0])
                        numeros = []
                        for indice in range(4):
                            numero = ctypes.create_string_buffer(8)
                            qual = ctypes.create_string_buffer(struct.pack("@i", indice))
                            if oleaut32.SafeArrayGetElement(lista, qual, numero) >= 0:
                                numeros.append(struct.unpack_from("@d", numero)[0])
                        valores.append(_caixa(numeros))
                    else:
                        valores.append(None)
                finally:
                    oleaut32.VariantClear(variante)
            linhas.append(dict(zip(_CAMPOS, valores)))
        return linhas


def _limpar(nome):
    """Uma linha, sem caracteres invisíveis nem de controle (o nome vem de outro programa)."""
    visivel = "".join(c if c.isprintable() else " " for c in str(nome or ""))
    return " ".join(visivel.split())


def _caixa(numeros):
    """(esquerda, topo, direita, baixo) em pixels, ou None se o Windows não disse ou a área é vazia."""
    if len(numeros) != 4 or not all(math.isfinite(n) and abs(n) < 1e6 for n in numeros) or min(numeros[2:]) < 1:
        return None
    esquerda, topo, largura, altura = numeros
    return int(esquerda), int(topo), int(esquerda + largura), int(topo + altura)


def classificar(elemento, bloqueado):
    """(situação, tipo, nome). Situação: "ignorado", "escondido", "reservado", "sem_nome" ou "livre"."""
    tipo = TIPOS.get(elemento.get("tipo"))
    if tipo is None or elemento.get("controle") is False:
        return "ignorado", None, ""
    if elemento.get("fora_da_tela") is True:
        return "escondido", tipo, ""
    nome = _limpar(elemento.get("nome"))
    # Campo de texto: sem a certeza de que NÃO é senha, fica reservado. O nome cru pega "p\u200bix".
    senha = elemento.get("senha") is True or (elemento["tipo"] == 50004 and elemento.get("senha") is not False)
    if senha or bloqueado(elemento.get("nome")) or bloqueado(nome):
        return "reservado", tipo, ""
    return ("livre", tipo, nome) if nome else ("sem_nome", tipo, "")


def organizar(elementos, bloqueado):
    """Separa o que dá para mostrar. Devolve {"itens", "sem_nome", "reservados", "escondidos", "tem_pagina", "cortado"}.

    `itens` = [{"tipo", "nome", "ativo", "vezes"}], na ordem da janela, juntando os iguais (tipo e nome).
    `bloqueado(nome)` diz se o nome fala de senha, banco, pagamento ou compra: esses só são contados."""
    itens, contagem = {}, {"sem_nome": 0, "reservado": 0, "escondido": 0, "ignorado": 0}
    for elemento in elementos:
        situacao, tipo, nome = classificar(elemento, bloqueado)
        if situacao != "livre":
            contagem[situacao] += 1
            continue
        item = itens.setdefault((tipo, nome), {"tipo": tipo, "nome": nome, "ativo": False, "vezes": 0})
        item["vezes"] += 1
        item["ativo"] = item["ativo"] or elemento.get("ativo") is True
    return {"itens": list(itens.values()), "sem_nome": contagem["sem_nome"], "reservados": contagem["reservado"],
            "escondidos": contagem["escondido"],
            "tem_pagina": any(e.get("tipo") == 50030 and _limpar(e.get("nome")) for e in elementos), "cortado": len(elementos) >= MAX_ELEMENTOS}


def em_texto(titulo, programa, lido, tudo=False):
    """A lista para a tela do Flavio. `tudo`: sem cortar, porque ela vai ser enviada."""
    limite = len(lido["itens"]) if tudo else MAX_MOSTRADOS
    itens = lido["itens"]
    linhas = []
    if itens:
        linhas.append(f"Botões e campos que consigo ler em «{_limpar(titulo)}» ({programa}): {len(itens)}")
        for item in itens[:limite]:
            extras = [] if item["ativo"] else ["desativado"]
            if item["vezes"] > 1:
                extras.append(f"aparece {item['vezes']} vezes")
            nome = item["nome"]
            nome = nome if len(nome) <= MAX_LETRAS_MOSTRADAS else nome[:MAX_LETRAS_MOSTRADAS] + "…"
            linhas.append(f"  • {item['tipo']}: {nome}" + (f" ({', '.join(extras)})" if extras else ""))
        if len(itens) > limite:
            linhas.append(f"  … e mais {len(itens) - limite}.")
    else:
        linhas.append(f"Não achei nenhum botão ou campo com nome em «{_limpar(titulo)}» ({programa}).")
    if lido["sem_nome"]:
        linhas.append(f"Sem nome, não daria para escolher: {lido['sem_nome']}.")
    if lido["reservados"]:
        linhas.append(f"Reservados para você (senha, banco, pagamento ou compra): {lido['reservados']}.")
    if lido["escondidos"]:
        linhas.append(f"Fora da parte visível da janela: {lido['escondidos']}.")
    if str(programa).casefold() in NAVEGADORES and not lido["tem_pagina"]:
        # O navegador só passa a contar o que há na página depois da primeira consulta (medido no Edge, 24/12/2026).
        linhas.append("Os botões da página ainda não vieram, só os do navegador: repita agir botoes em 3 segundos.")
    if lido["cortado"]:
        linhas.append("A janela é grande demais: li só uma parte.")
    linhas.append("Só li os nomes: nada foi clicado, enviado nem gravado.")
    return "\n".join(linhas)
