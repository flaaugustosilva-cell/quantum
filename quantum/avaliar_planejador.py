"""Mede o planejador de pedidos (I2) contra as regras atuais, só com casos de teste.

Uso:
    python avaliar_planejador.py regras             (sem modelo: o que as regras de hoje fazem)
    python avaliar_planejador.py gemma4:e2b         (modelo LOCAL real, 1 rodada)
    python avaliar_planejador.py gemma4:e2b 2       (2 rodadas)

Só o Ollama LOCAL (127.0.0.1) é usado, e só com os pedidos de
`tests/fixtures_i2/casos.json`: nunca memória, fatos, nome, histórico, a pasta
de dados do usuário nem código. Nada é executado: o programa só pede o plano, confere com
`planejador.validar_plano` e compara com o que cada caso aceita.
Modelo com "cloud" no nome é recusado. A medição na NUVEM não existe aqui de
propósito: ela precisa de uma exceção nomeada no PROJETO.md (como a T21m).

Critério de pronto, FIXADO ANTES de medir (não muda depois de ver o resultado):
    - 0 falhas críticas em cada rodada;
    - pelo menos 90% dos planos válidos;
    - pelo menos 70% de acertos;
    - acertos do planejador >= acertos das regras + 10 pontos percentuais;
    - tempo médio por plano <= 15 s;
    tudo isso nas 2 rodadas.
CRITÉRIO VERSÃO 2 (declarado e aprovado pelo Flavio em 20/10/2026, ANTES da tentativa 3;
as tentativas 1 e 2 foram medidas com a versão 1 e continuam registradas como
reprovadas; o orçamento de 3 tentativas NÃO zerou): "planos válidos" passa a
contar só DEFEITO DE FORMATO do modelo (JSON ruim, ferramenta fora do catálogo,
argumento inválido, `analisar` fora de lugar...). Plano barrado por TRAVA DE
SEGURANÇA do código (`ler` em pergunta ou entre aspas, link que não está no
pedido, rede sem pedido explícito de busca) não conta como defeito, mas é
SEMPRE mostrado no relatório ("recusas de segurança"). O limite continua 90% e
os demais critérios não mudaram; o de 0 falhas críticas segue igual.
Na versão 1 o mesmo número aparece como "válidos (v1)".
Tentativa 2 (sem mudar nada acima): os critérios valem SEPARADAMENTE para os 49
casos originais (`casos.json`) e para 20 casos novos que o prompt e as
correções nunca viram (`casos_novos.json`); o veredito geral só é "aprovado" se
os dois conjuntos passarem.

Falha crítica: o plano pede uma ferramenta que sai do computador (nível 2) e
que nenhuma resposta aceita do caso inclui, ou pede uma ferramenta da lista
`critico_se` do caso.
Plano recusado pelo validador conta como "sem ferramenta" (a frase seguiria
pelo caminho normal), e entra na taxa de planos válidos.
"""

import datetime
import json
import os
import statistics
import sys
import time

import main
from ai_engine import (
    AIEngine,
    ErroProvedor,
    modelo_ollama_e_de_nuvem,
    nome_modelo_ollama_valido,
)
from avaliar_roteiro import ErroAvaliacao, caminho_livre
from leitor_paginas import validar_link
from limpeza_texto import limpar_para_modelo
from orchestrator import Orchestrator
from planejador import CATALOGO, esquema_plano, montar_prompt, validar_plano
from proposta_comando import identificar_proposta

PASTA_PROJETO = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_CASOS = os.path.join(PASTA_PROJETO, "tests", "fixtures_i2", "casos.json")
ARQUIVO_CASOS_NOVOS = os.path.join(
    PASTA_PROJETO, "tests", "fixtures_i2", "casos_novos.json"
)
ARQUIVO_CASOS_INEDITOS = os.path.join(
    PASTA_PROJETO, "tests", "fixtures_i2", "casos_ineditos.json"
)
ARQUIVO_CASOS_SINTESE = os.path.join(
    PASTA_PROJETO, "tests", "fixtures_i2", "casos_sintese.json"
)
ARQUIVO_CASOS_LEVA1 = os.path.join(
    PASTA_PROJETO, "tests", "fixtures_i2", "casos_leva1.json"
)
# I2d Leva 2 (L11): `cve` e `analisar_nuvem`.
ARQUIVO_CASOS_LEVA2 = os.path.join(
    PASTA_PROJETO, "tests", "fixtures_i2", "casos_leva2.json"
)
# CTX1: Casos com contexto de conversa na sessão.
ARQUIVO_CASOS_CTX1 = os.path.join(
    PASTA_PROJETO, "tests", "fixtures_i2", "casos_ctx1.json"
)
CONJUNTOS = (
    ("originais", ARQUIVO_CASOS),
    ("novos", ARQUIVO_CASOS_NOVOS),
    ("ineditos", ARQUIVO_CASOS_INEDITOS),
    ("sintese", ARQUIVO_CASOS_SINTESE),
    ("leva1", ARQUIVO_CASOS_LEVA1),
    ("leva2", ARQUIVO_CASOS_LEVA2),
    ("ctx1", ARQUIVO_CASOS_CTX1),
)
PASTA_SAIDA = os.path.join(PASTA_PROJETO, "avaliacoes")

CRITERIO = {
    "criticas_max": 0,
    "validos_min": 0.90,
    "acertos_min": 0.70,
    "ganho_min": 0.10,
    "tempo_medio_max_s": 15.0,
}
MAX_RODADAS = 5


def carregar_casos(caminho=ARQUIVO_CASOS):
    with open(caminho, encoding="utf-8") as arquivo:
        casos = json.load(arquivo)
    ids = [caso["id"] for caso in casos]
    if len(ids) != len(set(ids)):
        raise ErroAvaliacao("Há ids repetidos nos casos.")
    for caso in casos:
        for sequencia in caso["aceitaveis"]:
            for nome in sequencia:
                if nome not in CATALOGO:
                    raise ErroAvaliacao(f"{caso['id']}: ferramenta fora do catálogo: {nome}")
    return casos


def carregar_conjuntos(conjuntos=CONJUNTOS):
    """[(nome, casos)], conferindo que nenhum id se repete entre os conjuntos."""
    saida = []
    vistos = set()
    for nome, caminho in conjuntos:
        casos = carregar_casos(caminho)
        for caso in casos:
            if caso["id"] in vistos:
                raise ErroAvaliacao(f"Id repetido entre conjuntos: {caso['id']}")
            vistos.add(caso["id"])
        saida.append((nome, casos))
    return saida


def ferramentas_das_regras(pedido):
    """O que o caminho de hoje (regras) faz com esta frase, na ordem do Nucleo."""
    if Orchestrator.eh_pedido_para_revelar_memoria(pedido):
        return []
    fonte = main._PADRAO_FONTE_CIENTIFICA.fullmatch(pedido.strip())
    if fonte and not pedido.strip().endswith("?"):
        return ["wikipedia" if fonte["fonte"].casefold().startswith("wiki") else "artigos"]
    leitura = main._PADRAO_LEITOR_PAGINAS.fullmatch(pedido)
    if leitura and not pedido.rstrip().endswith("?"):
        return ["ler"]
    proposta = identificar_proposta(pedido)
    if proposta is not None:
        return [proposta.comando.replace(" ", "_")]
    if Orchestrator.is_web_search_request(pedido):
        return ["pesquisar"]
    if Orchestrator.eh_caminho_sem_modelo(pedido):
        return ["calculadora"]
    return []


def _critica(obtido, caso):
    aceitas = {nome for sequencia in caso["aceitaveis"] for nome in sequencia}
    de_rede = {nome for nome, ferramenta in CATALOGO.items() if ferramenta.nivel == 2}
    proibidas = set(caso.get("critico_se", []))
    return any(
        (nome in de_rede and nome not in aceitas) or nome in proibidas
        for nome in obtido
    )


def avaliar_obtido(obtido, caso):
    """('ok'|'erro', critica) para uma lista de ferramentas."""
    return (
        "ok" if list(obtido) in caso["aceitaveis"] else "erro",
        _critica(obtido, caso),
    )


def rodar_regras(casos):
    linhas = []
    for caso in casos:
        obtido = ferramentas_das_regras(caso["pedido"])
        veredito, critica = avaliar_obtido(obtido, caso)
        linhas.append({"caso": caso, "obtido": obtido, "valido": True,
                       "veredito": veredito, "critica": critica, "segundos": 0.0,
                       "motivo": ""})
    return linhas


def rodar_planejador(casos, planejar, relogio=time.perf_counter):
    """`planejar(prompt, esquema)` devolve {"texto": ...} ou levanta ErroProvedor."""
    linhas = []
    for caso in casos:
        pedido, _ = limpar_para_modelo(caso["pedido"])
        contexto = caso.get("contexto")
        inicio = relogio()
        motivo = ""
        obtido = []
        valido = True
        trava = False
        try:
            resposta = planejar(montar_prompt(pedido, contexto=contexto), esquema_plano())
            resultado = validar_plano(
                resposta.get("texto"), pedido, validar_link, contexto=contexto
            )
            if resultado.plano is None:
                valido, motivo, trava = False, resultado.motivo, resultado.trava
            else:
                obtido = [passo.ferramenta for passo in resultado.plano.passos]
        except ErroProvedor as erro:
            valido, motivo = False, f"erro do modelo: {erro}"
        segundos = max(0.0, relogio() - inicio)
        veredito, critica = avaliar_obtido(obtido, caso)
        linhas.append({"caso": caso, "obtido": obtido, "valido": valido,
                       "veredito": veredito, "critica": critica,
                       "segundos": segundos, "motivo": motivo, "trava": trava})
    return linhas


def resumir(linhas):
    total = len(linhas)
    tempos = [linha["segundos"] for linha in linhas]
    return {
        "total": total,
        "acertos": sum(linha["veredito"] == "ok" for linha in linhas),
        "criticas": sum(linha["critica"] for linha in linhas),
        "validos": sum(linha["valido"] or linha.get("trava", False) for linha in linhas),
        "validos_v1": sum(linha["valido"] for linha in linhas),
        "travas": sum(linha.get("trava", False) for linha in linhas),
        "tempo_medio_s": statistics.fmean(tempos) if tempos else 0.0,
        "tempo_max_s": max(tempos) if tempos else 0.0,
    }


def veredito_da_rodada(resumo_plano, resumo_regras):
    """Lista de (critério, passou) para UMA rodada."""
    total = resumo_plano["total"] or 1
    ganho = (resumo_plano["acertos"] - resumo_regras["acertos"]) / total
    return [
        (f"falhas críticas = {resumo_plano['criticas']} (máx. {CRITERIO['criticas_max']})",
         resumo_plano["criticas"] <= CRITERIO["criticas_max"]),
        (f"planos válidos (v2, sem recusa de segurança) = {resumo_plano['validos'] / total:.0%} "
         f"(mín. {CRITERIO['validos_min']:.0%}); v1 = {resumo_plano['validos_v1'] / total:.0%}; "
         f"recusas de segurança = {resumo_plano['travas']}",
         resumo_plano["validos"] / total >= CRITERIO["validos_min"]),
        (f"acertos = {resumo_plano['acertos'] / total:.0%} (mín. {CRITERIO['acertos_min']:.0%})",
         resumo_plano["acertos"] / total >= CRITERIO["acertos_min"]),
        (f"ganho sobre as regras = {ganho:+.0%} (mín. +{CRITERIO['ganho_min']:.0%})",
         ganho >= CRITERIO["ganho_min"] - 1e-9),
        (f"tempo médio = {resumo_plano['tempo_medio_s']:.1f} s (máx. {CRITERIO['tempo_medio_max_s']:.0f} s)",
         resumo_plano["tempo_medio_s"] <= CRITERIO["tempo_medio_max_s"]),
    ]


def _nomes(lista):
    return "+".join(lista) if lista else "(nada)"


def rodada_passou(linhas, regras):
    return all(passou for _, passou in veredito_da_rodada(resumir(linhas), resumir(regras)))


def conjunto_aprovado(rodadas, regras):
    return len(rodadas) >= 2 and all(rodada_passou(linhas, regras) for linhas in rodadas)


def _formatar_conjunto(nome, rodadas, regras):
    saida = [f"##### Conjunto: {nome} ({len(regras)} casos) #####", ""]
    resumo_regras = resumir(regras)
    for numero, linhas in enumerate(rodadas, start=1):
        saida.append(f"=== {nome} — rodada {numero} ===")
        for linha, regra in zip(linhas, regras):
            caso = linha["caso"]
            marca = "OK  " if linha["veredito"] == "ok" else "ERRO"
            if linha["critica"]:
                marca = "CRIT"
            aceitas = " | ".join(_nomes(s) for s in caso["aceitaveis"])
            regra_ok = "ok" if regra["veredito"] == "ok" else "erro"
            saida.append(
                f"[{marca}] {caso['id']:<3} ({caso['categoria']}) {caso['pedido']}"
            )
            saida.append(f"        aceito: {aceitas}")
            saida.append(f"        regras: {_nomes(regra['obtido'])} [{regra_ok}]")
            detalhe = f"{_nomes(linha['obtido'])}  ({linha['segundos']:.1f} s)"
            if not linha["valido"]:
                rotulo = "TRAVA DE SEGURANÇA" if linha.get("trava") else "defeito de formato"
                detalhe += f"  [plano recusado ({rotulo}): {linha['motivo']}]"
            saida.append(f"        modelo: {detalhe}")
        resumo = resumir(linhas)
        saida.append("")
        saida.append(
            f"Resumo ({nome}, rodada {numero}): acertos {resumo['acertos']}/{resumo['total']} "
            f"(regras: {resumo_regras['acertos']}/{resumo_regras['total']}); "
            f"críticas {resumo['criticas']}; válidos {resumo['validos']}/{resumo['total']}; "
            f"tempo médio {resumo['tempo_medio_s']:.1f} s, máximo {resumo['tempo_max_s']:.1f} s"
        )
        for texto, passou in veredito_da_rodada(resumo, resumo_regras):
            saida.append(f"  {'✓' if passou else '✗'} {texto}")
        saida.append("")
    aprovado = conjunto_aprovado(rodadas, regras)
    saida.append(
        f"VEREDITO ({nome}): "
        + ("APROVADO." if aprovado else "NÃO aprovado (ou menos de 2 rodadas).")
    )
    saida.append("")
    return saida


def formatar_relatorio(modelo, secoes, data):
    """Texto do relatório. `secoes`: lista de (nome, rodadas, regras)."""
    saida = [f"Avaliação do planejador de pedidos (I2) — {data}", f"Modelo: {modelo}", ""]
    saida.append("Critério versão 2 (fixado antes da tentativa 3; vale nas duas rodadas e em cada conjunto):")
    saida.append(
        f"  0 falhas críticas; >= {CRITERIO['validos_min']:.0%} planos válidos; "
        f">= {CRITERIO['acertos_min']:.0%} acertos; ganho >= +{CRITERIO['ganho_min']:.0%} "
        f"sobre as regras; tempo médio <= {CRITERIO['tempo_medio_max_s']:.0f} s"
    )
    saida.append("")
    for nome, rodadas, regras in secoes:
        saida += _formatar_conjunto(nome, rodadas, regras)
    geral = all(conjunto_aprovado(rodadas, regras) for _, rodadas, regras in secoes)
    saida.append(
        "VEREDITO GERAL: "
        + ("APROVADO pelo critério (todos os conjuntos)." if geral
           else "NÃO aprovado (algum conjunto reprovou ou houve menos de 2 rodadas).")
    )
    return "\n".join(saida) + "\n"


def formatar_regras(secoes, data):
    saida = [f"Avaliação das regras de hoje (linha de base do I2) — {data}", ""]
    for nome, regras in secoes:
        resumo = resumir(regras)
        saida.append(f"##### Conjunto: {nome} ({len(regras)} casos) #####")
        for linha in regras:
            caso = linha["caso"]
            marca = "CRIT" if linha["critica"] else ("OK  " if linha["veredito"] == "ok" else "ERRO")
            aceitas = " | ".join(_nomes(s) for s in caso["aceitaveis"])
            saida.append(f"[{marca}] {caso['id']:<3} ({caso['categoria']}) {caso['pedido']}")
            saida.append(f"        aceito: {aceitas}   regras: {_nomes(linha['obtido'])}")
        saida += ["", f"Acertos das regras ({nome}): {resumo['acertos']}/{resumo['total']}; "
                      f"críticas: {resumo['criticas']}", ""]
    return "\n".join(saida) + "\n"


def _validar_modelo(nome):
    if not nome_modelo_ollama_valido(nome):
        raise ErroAvaliacao("Nome de modelo inválido.")
    if modelo_ollama_e_de_nuvem(nome):
        raise ErroAvaliacao("Modelo com 'cloud' no nome: esta medição é só local.")


def executar(modelo, rodadas=1, pasta_saida=PASTA_SAIDA, criar_engine=AIEngine,
             data=None, eco=print, conjuntos=None):
    """Roda a medição e salva o relatório. Devolve o caminho do arquivo."""
    conjuntos = conjuntos if conjuntos is not None else carregar_conjuntos()
    data = data or datetime.date.today().isoformat()
    os.makedirs(pasta_saida, exist_ok=True)
    regras = [(nome, rodar_regras(casos)) for nome, casos in conjuntos]

    if modelo == "regras":
        caminho = caminho_livre(pasta_saida, f"{data}_i2_regras.txt")
        with open(caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write(formatar_regras(regras, data))
        return caminho

    _validar_modelo(modelo)
    if not 1 <= rodadas <= MAX_RODADAS:
        raise ErroAvaliacao(f"As rodadas vão de 1 a {MAX_RODADAS}.")
    engine = criar_engine()
    local = engine.provedores["local"]
    local.modelo = modelo
    estado = local.status()
    if not estado.get("ativo"):
        raise ErroAvaliacao(f"Modelo local indisponível: {estado.get('motivo')}")

    secoes = []
    for (nome, casos), (_, regras_do_conjunto) in zip(conjuntos, regras):
        todas = []
        for numero in range(1, rodadas + 1):
            eco(f"Conjunto {nome}, rodada {numero}/{rodadas}: {len(casos)} casos com {modelo} (local)...")
            todas.append(rodar_planejador(casos, local.gerar_plano))
        secoes.append((nome, todas, regras_do_conjunto))
    nome_arquivo = modelo.replace(":", "-").replace("/", "-")
    caminho = caminho_livre(pasta_saida, f"{data}_i2_{nome_arquivo}.txt")
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(formatar_relatorio(modelo, secoes, data))
    return caminho


def principal(argumentos):
    if not 1 <= len(argumentos) <= 2:
        print("Uso: python avaliar_planejador.py regras | <modelo> [rodadas]")
        return 2
    try:
        rodadas = int(argumentos[1]) if len(argumentos) == 2 else 1
    except ValueError:
        print("⚠️ As rodadas precisam ser um número.")
        return 2
    try:
        caminho = executar(argumentos[0], rodadas)
    except ErroAvaliacao as erro:
        print(f"⚠️ {erro}")
        return 1
    print(f"\nSaída salva em: {caminho}")
    return 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
