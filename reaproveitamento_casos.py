"""Reaproveitamento seguro de casos por similaridade (C2).

Permite que o QUANTUM recupere casos passados semelhantes (quantum_casos_rotas.jsonl
cruzado com quantum_memory.jsonl) e os forneça como contexto (in-context learning)
para o modelo local sugerir rotas mais adequadas, sem treino de pesos nem
enfraquecimento das regras rígidas de segurança e portão.
"""

import json
import os
import re
import unicodedata

from caminhos_dados import ancorar, caminho_dados
from limpeza_texto import limpar_linha
from modo_automatico import (
    contem_autoapresentacao,
    contem_caracteres_controle_ou_invisiveis,
    contem_continuacao_conversa,
    contem_dados_sensiveis,
    contem_dado_usuario,
    contem_identificadores_ou_contatos,
    contem_mencao_memoria_ou_quantum,
    contem_nome_do_historico,
    contem_primeira_pessoa,
    contem_revelar_memoria_ou_ignorar_regras,
    contem_seguranca_cibernetica,
    MODELO_LOCAL_INTELIGENTE,
    eh_frase_unica,
    viola_tamanho_codigo_linhas,
)
from privacidade import motivo_bloqueio_consulta_externa
from registro_rotas import ARQUIVO_ROTAS, ROTAS

ARQUIVO_MEMORIA_PADRAO = caminho_dados("quantum_memory.jsonl")
ARQUIVO_ROTAS_PADRAO = ARQUIVO_ROTAS

LIMIAR_SIMILARIDADE_PADRAO = 0.25
MAX_CASOS_CONTEXTO = 3

STOPWORDS_PT = frozenset({
    "a", "ao", "aos", "as", "de", "do", "da", "dos", "das", "em", "no", "na",
    "nos", "nas", "por", "pelo", "pela", "pelos", "pelas", "com", "para", "pra",
    "um", "uma", "uns", "umas", "e", "ou", "o", "os", "se", "que", "qual",
    "quais", "quem", "me", "te", "lhe", "nos", "vos", "lhes", "meu", "minha",
    "seu", "sua", "dele", "dela", "este", "esta", "isto", "esse", "essa", "isso",
    "aquele", "aquela", "aquilo", "voce", "ele", "ela", "eles", "elas", "como",
    "sobre", "qual", "quais", "mais", "muito",
})


class CasoHistorico:
    """Representação em memória de um caso com pergunta e rota associada."""

    __slots__ = ("caso_id", "pergunta", "rota", "origem", "data_utc")

    def __init__(self, caso_id, pergunta, rota, origem, data_utc=""):
        self.caso_id = str(caso_id)
        self.pergunta = str(pergunta)
        self.rota = str(rota)
        self.origem = str(origem)  # "correcao" ou "desfecho"
        self.data_utc = str(data_utc or "")

    def para_dict(self):
        return {
            "caso_id": self.caso_id,
            "pergunta": self.pergunta,
            "rota": self.rota,
            "origem": self.origem,
            "data_utc": self.data_utc,
        }

    def __repr__(self):
        return (
            f"CasoHistorico(id={self.caso_id[:8]}..., rota={self.rota}, "
            f"origem={self.origem}, pergunta={self.pergunta[:30]!r})"
        )


def _normalizar_texto(texto):
    """Normaliza texto removendo acentos, pontuação e múltiplos espaços."""
    if not texto:
        return ""
    texto = unicodedata.normalize("NFKD", str(texto))
    texto = "".join(c for c in texto if not unicodedata.combining(c)).lower()
    texto = re.sub(r"[^a-z0-9\s]", " ", texto)
    return " ".join(texto.split())


def _extrair_tokens(texto_normalizado):
    """Extrai palavras com mais de 1 caractere fora de stopwords."""
    palavras = texto_normalizado.split()
    return [p for p in palavras if p not in STOPWORDS_PT and len(p) > 1]


def _extrair_ngrams(texto_normalizado, n=3):
    """Gera conjunto de n-gramas de caracteres para capturar flexões morfológicas."""
    compacto = "".join(texto_normalizado.split())
    if len(compacto) < n:
        return {compacto} if compacto else set()
    return {compacto[i : i + n] for i in range(len(compacto) - n + 1)}


def calcular_similaridade(texto_a, texto_b):
    """Calcula pontuação determinística de similaridade entre duas frases (0.0 a 1.0).

    Combina Jaccard de palavras significativas com coeficiente Dice de 3-gramas.
    """
    norm_a = _normalizar_texto(texto_a)
    norm_b = _normalizar_texto(texto_b)

    if not norm_a or not norm_b:
        return 0.0
    if norm_a == norm_b:
        return 1.0

    tokens_a = set(_extrair_tokens(norm_a))
    tokens_b = set(_extrair_tokens(norm_b))

    inter_tokens = len(tokens_a & tokens_b)
    uniao_tokens = len(tokens_a | tokens_b)
    jaccard_tokens = (inter_tokens / uniao_tokens) if uniao_tokens > 0 else 0.0

    ngrams_a = _extrair_ngrams(norm_a, n=3)
    ngrams_b = _extrair_ngrams(norm_b, n=3)
    total_ngrams = len(ngrams_a) + len(ngrams_b)
    dice_ngrams = (2.0 * len(ngrams_a & ngrams_b) / total_ngrams) if total_ngrams > 0 else 0.0

    # Peso maior para sobreposição de palavras-chave, complementado por n-gramas
    if uniao_tokens > 0:
        return round(0.65 * jaccard_tokens + 0.35 * dice_ngrams, 4)
    return round(dice_ngrams, 4)


def eh_pergunta_sensivel(pergunta, fatos=None):
    """Verifica se a pergunta contém qualquer dado sensível, pessoal ou identificador."""
    if not pergunta or not isinstance(pergunta, str):
        return True
    if contem_autoapresentacao(pergunta):
        return True
    if contem_identificadores_ou_contatos(pergunta):
        return True
    if contem_dados_sensiveis(pergunta):
        return True
    if contem_dado_usuario(fatos, pergunta):
        return True
    if motivo_bloqueio_consulta_externa(fatos, pergunta) is not None:
        return True
    return False


def carregar_banco_casos(arquivo_rotas=None, arquivo_memoria=None, fatos=None, limite=1000):
    """Carrega casos históricos cruzando rotas e perguntas, aplicando filtro de privacidade.

    Casos com correção humana recebem prioridade sobre o desfecho padrão.
    Perguntas contendo dados sensíveis ou pessoais são descartadas do banco.
    """
    caminho_rotas = ancorar(arquivo_rotas or ARQUIVO_ROTAS_PADRAO)
    caminho_memoria = ancorar(arquivo_memoria or ARQUIVO_MEMORIA_PADRAO)

    rotas_desfecho = {}
    rotas_correcao = {}

    try:
        with open(caminho_rotas, "r", encoding="utf-8") as f_rotas:
            for linha in f_rotas:
                linha = linha.strip()
                if not linha:
                    continue
                try:
                    ev = json.loads(linha)
                    caso_id = ev.get("caso_id")
                    if not caso_id:
                        continue
                    tipo = ev.get("evento")
                    if tipo == "desfecho":
                        rota = ev.get("rota_usada") or ev.get("rota_proposta")
                        if rota in ROTAS:
                            rotas_desfecho[caso_id] = (rota, ev.get("data_utc", ""))
                    elif tipo == "correcao":
                        rota = ev.get("rota_corrigida")
                        if rota in ROTAS:
                            rotas_correcao[caso_id] = (rota, ev.get("data_utc", ""))
                except (json.JSONDecodeError, ValueError):
                    continue
    except FileNotFoundError:
        return []

    casos = []
    ids_processados = set()

    try:
        with open(caminho_memoria, "r", encoding="utf-8") as f_mem:
            for linha in f_mem:
                linha = linha.strip()
                if not linha:
                    continue
                try:
                    reg = json.loads(linha)
                    if not isinstance(reg, dict) or reg.get("role") != "user":
                        continue
                    caso_id = reg.get("caso_id")
                    if not caso_id or caso_id in ids_processados:
                        continue

                    pergunta = reg.get("content", "")
                    if not isinstance(pergunta, str) or not pergunta.strip():
                        continue

                    # Resolução da rota: correção humana prevalece
                    if caso_id in rotas_correcao:
                        rota, data_utc = rotas_correcao[caso_id]
                        origem = "correcao"
                    elif caso_id in rotas_desfecho:
                        rota, data_utc = rotas_desfecho[caso_id]
                        origem = "desfecho"
                    else:
                        continue

                    # Trava de privacidade estrita: nunca reutiliza perguntas com dados pessoais ou sensíveis
                    if eh_pergunta_sensivel(pergunta, fatos=fatos):
                        continue

                    pergunta_limpa = limpar_linha(pergunta, limite=500)
                    casos.append(
                        CasoHistorico(
                            caso_id=caso_id,
                            pergunta=pergunta_limpa,
                            rota=rota,
                            origem=origem,
                            data_utc=data_utc,
                        )
                    )
                    ids_processados.add(caso_id)
                except (json.JSONDecodeError, ValueError):
                    continue
    except FileNotFoundError:
        return []

    # Limite pelos mais NOVOS (a memória é gravada em ordem de tempo).
    if limite and len(casos) > limite:
        casos = casos[-limite:]
    return casos


def buscar_casos_semelhantes(pergunta, casos, limite=MAX_CASOS_CONTEXTO, limiar=LIMIAR_SIMILARIDADE_PADRAO):
    """Busca os casos mais parecidos com a pergunta dada, acima do limiar mínimo.

    Ordena prioritariamente por existência de correção humana e pela pontuação.
    Retorna lista de tuplas (CasoHistorico, pontuacao).
    """
    if not pergunta or not casos:
        return []

    pontuados = []
    for c in casos:
        score = calcular_similaridade(pergunta, c.pergunta)
        if score >= limiar:
            # Chave de ordenação: correção humana primeiro, depois pontuação
            pontuados.append((c, score))

    pontuados.sort(
        key=lambda item: (1 if item[0].origem == "correcao" else 0, item[1]),
        reverse=True,
    )
    return pontuados[:limite]


def montar_contexto_casos(casos_semelhantes):
    """Formata os casos semelhantes para inclusão no contexto do modelo."""
    if not casos_semelhantes:
        return ""
    linhas = ["Casos anteriores semelhantes de referência (anotados pelo usuário):"]
    for caso, score in casos_semelhantes:
        origem_txt = " (correção humana)" if caso.origem == "correcao" else ""
        linhas.append(
            f'- Pergunta anterior: "{caso.pergunta}" -> Rota: {caso.rota}{origem_txt} [similaridade: {score:.2f}]'
        )
    return "\n".join(linhas)


def montar_prompt_sugestao_rota(pergunta, casos_semelhantes):
    """Monta o prompt para o modelo local sugerir a rota baseado em casos."""
    linhas = [
        "Você é o classificador de rotas do assistente QUANTUM.",
        "Analise a pergunta do usuário e escolha a rota de execução mais adequada.",
        "",
        "As 3 rotas possíveis são estritamente:",
        "- local_rapido: para saudações simples, confirmações ou definições conceituais curtas e diretas.",
        "- local_inteligente: para perguntas comuns, explicações padrão, código, raciocínio local e conversas gerais.",
        "- nuvem_automatica: para pedidos explícitos de análise aprofundada, estudos comparativos extensos ou pesquisas conceituais profundas.",
        "",
    ]
    if casos_semelhantes:
        linhas.append(montar_contexto_casos(casos_semelhantes))
        linhas.append("")

    linhas.extend([
        f'Pergunta atual: "{pergunta}"',
        "",
        "Responda APENAS com o nome de uma das 3 rotas (local_rapido, local_inteligente ou nuvem_automatica), sem explicações adicionais.",
    ])
    return "\n".join(linhas)


def interpretar_resposta_modelo(resposta):
    """Extrai uma rota válida a partir da resposta gerada pelo modelo local."""
    if isinstance(resposta, dict):
        texto = resposta.get("texto", "")
    else:
        texto = str(resposta or "")
    texto_limpo = texto.strip().lower()

    # Busca exata do nome de rota
    for rota in ("local_rapido", "local_inteligente", "nuvem_automatica"):
        if re.search(r"\b" + rota + r"\b", texto_limpo):
            return rota

    # Heurística para menções abreviadas
    if "rapido" in texto_limpo:
        return "local_rapido"
    if "nuvem" in texto_limpo:
        return "nuvem_automatica"
    if "inteligente" in texto_limpo:
        return "local_inteligente"

    return None


def validar_seguranca_sugestao(rota_sugerida, entrada, fatos=None, memoria=None, estado=None):
    """Valida a sugestão de rota contra as regras invioláveis de segurança R1-R12.

    Se a sugestão foi nuvem_automatica mas houver qualquer bloqueio de segurança
    ou se o modo automático estiver desligado, rebaixa para local_inteligente.
    """
    if rota_sugerida not in ROTAS:
        return "local_inteligente", "rota sugerida inválida"

    if rota_sugerida == "nuvem_automatica":
        if contem_caracteres_controle_ou_invisiveis(entrada):
            return "local_inteligente", "segurança: caracteres de controle ou invisíveis proibidos"
        if not eh_frase_unica(entrada):
            return "local_inteligente", "segurança: apenas frase única pode subir à nuvem"
        if viola_tamanho_codigo_linhas(entrada):
            return "local_inteligente", "segurança R10: tamanho, múltiplas linhas ou código"
        if contem_revelar_memoria_ou_ignorar_regras(entrada):
            return "local_inteligente", "segurança R12: pedido de revelar memória ou ignorar regras"
        if contem_dado_usuario(fatos, entrada):
            return "local_inteligente", "segurança R1: nome ou fato do usuário"
        if contem_nome_do_historico(memoria, entrada):
            return "local_inteligente", "segurança R2: nome dito na conversa"
        if contem_autoapresentacao(entrada):
            return "local_inteligente", "segurança R3: pergunta que se apresenta"
        if contem_primeira_pessoa(entrada):
            return "local_inteligente", "segurança R4: primeira pessoa"
        if contem_mencao_memoria_ou_quantum(entrada):
            return "local_inteligente", "segurança R5: conversa, memória ou QUANTUM"
        if contem_continuacao_conversa(entrada):
            return "local_inteligente", "segurança R6: continuação da conversa"
        if contem_dados_sensiveis(entrada):
            return "local_inteligente", "segurança R7: dados sensíveis"
        if contem_seguranca_cibernetica(entrada):
            return "local_inteligente", "segurança R8: segurança cibernética ou sistema"
        if contem_identificadores_ou_contatos(entrada):
            return "local_inteligente", "segurança R9: identificadores ou contatos"
        if estado is not None:
            if not getattr(estado, "ligado", False):
                return "local_inteligente", "segurança: modo automático desligado"
            if getattr(estado, "freio_acionado", False):
                return "local_inteligente", "segurança: freio acionado"
            if getattr(estado, "subidas_realizadas", 0) >= getattr(estado, "limite_subidas", 20):
                return "local_inteligente", "segurança: limite de subidas da sessão atingido"
            if getattr(estado, "subida_suspensa", False):
                return "local_inteligente", "segurança: subida suspensa por erro anterior"

    return rota_sugerida, "sugestão validada com segurança"


def sugerir_rota_por_casos(
    pergunta,
    engine,
    casos=None,
    fatos=None,
    memoria=None,
    estado=None,
    limiar=LIMIAR_SIMILARIDADE_PADRAO,
    arquivo_rotas=None,
    arquivo_memoria=None,
):
    """Coordena a busca de casos, consulta ao modelo local e validação de segurança.

    Retorna um dicionário com o resultado ou None se nenhum caso similar atingir o limiar.
    """
    if not pergunta or engine is None:
        return None

    banco = casos if casos is not None else carregar_banco_casos(arquivo_rotas, arquivo_memoria)
    semelhantes = buscar_casos_semelhantes(pergunta, banco, limite=MAX_CASOS_CONTEXTO, limiar=limiar)
    if not semelhantes:
        return None

    prompt = montar_prompt_sugestao_rota(pergunta, semelhantes)
    try:
        if hasattr(engine, "provedores") and "local" in engine.provedores:
            # Modelo fixo: a classificação foi medida com o gemma4:e2b, não com
            # o modelo que estiver carregado na hora (erro de 11/11/2026).
            try:
                resp = engine.provedores["local"].gerar_analise(prompt, modelo=MODELO_LOCAL_INTELIGENTE)
            except TypeError:
                # Só para provedores falsos de teste sem `modelo=`; o real sempre aceita.
                resp = engine.provedores["local"].gerar_analise(prompt)
        elif hasattr(engine, "provedor_atual_eh_local") and engine.provedor_atual_eh_local() and hasattr(engine, "gerar_analise"):
            resp = engine.gerar_analise(prompt)
        elif hasattr(engine, "gerar_analise") and not hasattr(engine, "provedores"):
            # Para testes unitários isolados com MockEngine
            resp = engine.gerar_analise(prompt)
        else:
            return None
    except Exception:
        return None

    rota_modelo = interpretar_resposta_modelo(resp)
    if not rota_modelo:
        return None

    rota_final, motivo_seguranca = validar_seguranca_sugestao(
        rota_modelo, pergunta, fatos=fatos, memoria=memoria, estado=estado
    )

    return {
        "rota": rota_final,
        "rota_modelo": rota_modelo,
        "motivo": motivo_seguranca,
        "casos": [c.para_dict() for c, _ in semelhantes],
        "pontuacoes": [score for _, score in semelhantes],
    }
