import os
import re

import httpx
import ollama

from analise_nuvem import MODELO_ANALISE_NUVEM, TETO_SAIDA_NUVEM
from compreensao import ANALISE_NUM_PREDICT


# ============================================================
# CONFIGURAÇÕES
# ============================================================

# --- Ollama (modelo local) ---

# Tempo máximo (segundos) esperando o modelo local responder.
# A primeira resposta demora mais porque o modelo é carregado.
OLLAMA_TIMEOUT = 180

# Tempo máximo (segundos) para o comando 'status' perguntar ao Ollama.
OLLAMA_STATUS_TIMEOUT = 5

# Quanto menor, mais previsível é a resposta.
OLLAMA_TEMPERATURE = 0.3

# Endereço do Ollama no próprio computador. Fica fixo de propósito: a
# biblioteca ollama usaria a variável OLLAMA_HOST se ela existisse, e um
# OLLAMA_HOST apontando para a internet mandaria o modo local para fora.
OLLAMA_HOST_LOCAL = "http://127.0.0.1:11434"

# Janela de contexto em tokens: quanto texto o modelo enxerga de
# uma vez (prompt + histórico + resposta). Se for pequena demais,
# o Ollama corta o começo do prompt.
OLLAMA_NUM_CTX = 4096

# True = liga o "pensamento" do Qwen3 (ele raciocina antes de
# responder). Na avaliação de 05/10, o qwen3:1.7b fez 39/52 com
# pensamento (53 s por resposta) e 22/52 sem (24 s). O Flavio escolheu
# qualidade: ligado. Mude para False se precisar de mais velocidade.
OLLAMA_PENSAR = True

# Padrão de pensamento por modelo do chat local (decisão de 09/10): o Qwen3
# pensa; llama3.2 e gemma3 não têm pensamento e o Ollama recusa o parâmetro
# 'think' neles. A chave é o nome do modelo sem a etiqueta (o que vem depois
# de ':'). Modelo fora da tabela usa OLLAMA_PENSAR.
OLLAMA_PENSAR_POR_MODELO = {
    "qwen3": True,
    "llama3.2": False,
    "gemma3": False,
}


def pensamento_padrao_do_modelo(modelo):
    """Padrão de pensamento do chat para um modelo local (ver a tabela acima)."""
    familia = str(modelo or "").lower().split("/")[-1].split(":")[0]
    return OLLAMA_PENSAR_POR_MODELO.get(familia, OLLAMA_PENSAR)


def _recusa_por_modelo_sem_pensamento(erro):
    """True se o Ollama recusou 'think' porque o MODELO não pensa.

    O servidor antigo recusa o campo ("unknown field"), sem dizer que o modelo
    não suporta pensamento: esse caso continua mostrando o aviso de atualizar.
    """
    if erro.status_code != 400:
        return False
    texto = str(erro.error).lower()
    return "think" in texto and "support" in texto

# Pensamento só da análise de fontes (comando `analisar`, T21). Na 2a rodada
# do Bloco G (09/10) o qwen3:1.7b fez 18/28 sem pensamento (7–36 s) e 17/28
# com pensamento (47–145 s, com um estouro de 180 s): fica desligado.
OLLAMA_PENSAR_ANALISE = False

_AVISO_ATUALIZAR_OLLAMA = (
    "O Ollama instalado não aceita desligar o pensamento (parâmetro "
    "'think'). Atualize o Ollama e a biblioteca (pip install -U ollama)."
)

# Nomes aceitos pelo comando 'usar modelo' (ex.: qwen3:4b): letras
# minúsculas, números, '.', '-', '_' e ':', começando por letra ou
# número. Qualquer outra coisa é recusada.
OLLAMA_MAX_TAMANHO_NOME_MODELO = 100
_PADRAO_NOME_MODELO_OLLAMA = re.compile(r"[a-z0-9][a-z0-9._:-]*")


def nome_modelo_ollama_valido(nome):
    """Diz se 'nome' tem o formato de um modelo do Ollama."""
    return (
        isinstance(nome, str)
        and len(nome) <= OLLAMA_MAX_TAMANHO_NOME_MODELO
        and _PADRAO_NOME_MODELO_OLLAMA.fullmatch(nome) is not None
    )


def modelo_ollama_e_de_nuvem(nome):
    """Diz se 'nome' é de um modelo que o Ollama roda na nuvem (T26b).

    O Ollama local repassa os modelos "...-cloud" (ex.: gpt-oss:120b-cloud) a
    ollama.com: o que o QUANTUM manda a eles SAI do computador. No modo
    local isso quebra a regra de privacidade, então qualquer nome com
    "cloud" (maiúscula ou minúscula, em qualquer posição) conta como nuvem.
    Pode recusar por engano um modelo local com "cloud" no nome; é o lado
    seguro. Fonte única da regra: main, avaliar_roteiro e avaliar_t21 usam
    esta função em vez de repetir a conta.
    """
    return isinstance(nome, str) and "cloud" in nome.casefold()


def _erro_modelo_de_nuvem_no_local(nome):
    return ErroProvedor(
        f"O modelo {nome!r} roda na nuvem da Ollama (tem 'cloud' no nome) e "
        "o modo local não o usa: nada foi enviado. Escolha um modelo "
        "local (ex.: usar modelo qwen3:1.7b) ou use 'usar nuvem'."
    )

# --- Ollama Cloud (nuvem) ---

# Mesma biblioteca ollama, mas falando com os servidores da Ollama pela
# internet. A chave fica só na variável de ambiente OLLAMA_API_KEY (criada
# em ollama.com/settings/keys). Para trocar de modelo sem mexer no código,
# crie a variável OLLAMA_NUVEM_MODELO (ex.: gpt-oss:120b).
# O plano grátis libera só alguns modelos ("starter") e a lista não é
# publicada; em 05/10/2026 o gemma4:31b (exemplo da documentação) e o
# gpt-oss:120b respondiam no plano grátis. Modelo fora do plano: HTTP 402.
OLLAMA_NUVEM_HOST = "https://ollama.com"
OLLAMA_NUVEM_MODELO_PADRAO = "gemma4:31b"
OLLAMA_NUVEM_TIMEOUT = 120  # segundos
OLLAMA_NUVEM_TEMPERATURE = 0.3

# --- Groq (nuvem) ---

# Mesmo formato da OpenAI. Chave em GROQ_API_KEY (console.groq.com/keys);
# modelo trocável pela variável GROQ_MODELO. Plano grátis em 06/10/2026:
# 30 pedidos/min, 1.000/dia e 8 mil tokens/min por modelo. O Groq declara
# não treinar com os dados.
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODELO_PADRAO = "openai/gpt-oss-120b"
GROQ_TIMEOUT = 60  # segundos
GROQ_TEMPERATURE = 0.3
# Chaves de API: só caracteres ASCII visíveis, sem aspas. Pontos, '/', '+'
# e '=' são aceitos (a chave do Ollama Cloud tem ponto). Espaço, aspas
# (inclusive as curvas do Word) e acentos quebrariam o cabeçalho HTTP.
_PADRAO_CHAVE_API = re.compile(r"[!#-&(-~]+")


# ============================================================
# PRIVACIDADE: LOCAL x NUVEM
# ============================================================

# O único provedor que roda no computador do usuário. Ele pode ver
# todo o histórico, porque nada sai do computador.
PROVEDOR_LOCAL = "local"

# Provedores que mandam dados pela internet. Cada um é um domínio de
# privacidade separado: só recebe o que nasceu nele mesmo (nada do
# modo local nem de outro serviço de nuvem).
# Todo serviço de nuvem novo que recebe CONVERSA (histórico, nome) PRECISA
# entrar nesta lista. Serviços que só recebem a consulta de pesquisa (como a
# Tavily) ficam fora: eles nunca recebem contexto. Um provedor
# que não seja 'local' nem esteja aqui não recebe histórico nem nome.
PROVEDORES_NUVEM = frozenset({"ollama_nuvem", "groq"})

# Verificação cruzada (T18a): quem verifica a resposta de quem. A resposta
# de uma nuvem só pode ser verificada por OUTRA nuvem, nunca por ela mesma
# (um modelo tende a concordar consigo mesmo). No modo local nada sai do
# computador, então não há verificação. Só a pergunta atual e a resposta
# são enviadas ao verificador: nunca histórico, nome nem fatos.
VERIFICADOR_DE = {
    "ollama_nuvem": "groq",
    "groq": "ollama_nuvem",
}

# Plano B (T11, etapa 1): se o serviço de nuvem atual falhar por um motivo
# TEMPORÁRIO, só a pergunta atual pode ir a este outro serviço de nuvem.
# Nunca há reserva para o modo local: nada do modo local sai do computador.
RESERVA_DE = {
    "ollama_nuvem": "groq",
    "groq": "ollama_nuvem",
}

# Códigos HTTP que acionam o plano B: 402 (créditos ou plano grátis
# acabaram; decisão do Flavio em 06/10), 429 (limite de uso) e 5xx (servidor
# fora do ar). Demora (timeout) também aciona. Chave recusada (401/403),
# modelo inexistente (404) ou pedido grande demais (413) não acionam: são
# problemas de configuração ou do pedido, e o outro serviço não resolve.
CODIGOS_HTTP_PLANO_B = frozenset({402, 429})


def erro_http_aciona_plano_b(codigo):
    """True se o código HTTP indica falha temporária do serviço."""
    return isinstance(codigo, int) and (
        codigo in CODIGOS_HTTP_PLANO_B or codigo >= 500
    )


# Nomes mostrados ao usuário nos avisos.
NOMES_PROVEDORES = {
    "local": "modelo local",
    "ollama_nuvem": "Ollama Cloud",
    "groq": "Groq",
    "tavily": "Tavily",
}


def eh_provedor_nuvem(nome):
    """Diz se 'nome' é um provedor de nuvem conhecido."""
    return isinstance(nome, str) and nome in PROVEDORES_NUVEM


def nome_do_provedor(nome):
    """Nome do provedor para mostrar ao usuário (ex.: 'groq' -> 'Groq')."""
    return NOMES_PROVEDORES.get(nome, nome)


# ============================================================
# ERRO PADRÃO DOS PROVEDORES
# ============================================================

class ErroProvedor(Exception):
    """
    Falha ao gerar uma resposta em algum provedor de IA.

    O main.py captura este erro, mostra o aviso e NÃO grava
    nada no histórico.

    'temporario' diz se a falha é passageira (limite, créditos, servidor
    fora do ar ou demora). Só falhas temporárias acionam o plano B.
    """

    def __init__(self, mensagem="", temporario=False):
        super().__init__(mensagem)
        self.temporario = bool(temporario)


class AIProvider:
    nome = "Provedor"
    modelo = "Nenhum"

    def status(self):
        return {
            "ativo": False,
            "provedor": self.nome,
            "modelo": self.modelo,
            "motivo": "Provedor não configurado."
        }

    def gerar_resposta(self, contexto):
        raise NotImplementedError("Este provedor ainda não possui geração.")


# ============================================================
# OLLAMA (LOCAL)
# ============================================================

def _numero_nao_negativo(valor):
    # Só números de verdade (bool e texto não contam) e nunca negativos.
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return None
    return valor if valor >= 0 else None


def medicao_da_resposta(resposta):
    """Tempos e tokens que o Ollama informa na resposta (lentidão, ajuste a2).

    Devolve um dicionário só com números (segundos e contagens), ou None se
    o Ollama não informou nada. É dado de medição: só aparece na tela, nunca
    vai à memória, a modelo ou à nuvem. Os tempos do Ollama vêm em
    nanossegundos.
    """

    def campo(nome):
        try:
            bruto = resposta[nome]
        except (KeyError, IndexError, TypeError, AttributeError):
            bruto = getattr(resposta, nome, None)
        return _numero_nao_negativo(bruto)

    def segundos(nome):
        ns = campo(nome)
        return None if ns is None else ns / 1_000_000_000

    def contagem(nome):
        n = campo(nome)
        return None if n is None else int(n)

    medicao = {
        "carregar_s": segundos("load_duration"),
        "contexto_s": segundos("prompt_eval_duration"),
        "contexto_tokens": contagem("prompt_eval_count"),
        "gerar_s": segundos("eval_duration"),
        "tokens": contagem("eval_count"),
    }
    if all(valor is None for valor in medicao.values()):
        return None
    return medicao


class OllamaProvider(AIProvider):
    nome = "Ollama"
    modelo = "qwen3:1.7b"
    # Medição da última resposta do chat (ver medicao_da_resposta). Fica
    # None quando a resposta falhou ou o Ollama não informou nada.
    ultima_medicao = None
    # Escolha do Flavio nesta sessão (comando `pensar ligado/desligado`).
    # None = usar o padrão OLLAMA_PENSAR. Não é gravada em lugar nenhum:
    # ao reabrir o QUANTUM, volta ao padrão. Só vale para o chat; a análise
    # de fontes tem a própria configuração (OLLAMA_PENSAR_ANALISE).
    _pensar_sessao = None
    # Modelos que o Ollama recusou 'think' por não terem pensamento (só nesta
    # sessão, só na instância). Para eles o pensamento efetivo é desligado.
    _sem_pensamento = frozenset()

    def __init__(self):
        self.cliente = ollama.Client(host=OLLAMA_HOST_LOCAL, timeout=OLLAMA_TIMEOUT)
        self.cliente_status = ollama.Client(
            host=OLLAMA_HOST_LOCAL, timeout=OLLAMA_STATUS_TIMEOUT
        )

    @property
    def pensar(self):
        """Pensamento do chat local agora (o efetivo, que vai ao Ollama).

        Ordem: modelo que o Ollama já recusou pensar (desligado); escolha da
        sessão (`pensar ligado/desligado`); padrão do modelo (tabela).
        """
        if self.modelo in self._sem_pensamento:
            return False
        if self._pensar_sessao is None:
            return pensamento_padrao_do_modelo(self.modelo)
        return self._pensar_sessao

    def definir_pensar(self, ligado):
        self._pensar_sessao = bool(ligado)

    def usar_pensamento_padrao_do_modelo(self):
        """Esquece a escolha da sessão: vale o padrão do modelo atual."""
        self._pensar_sessao = None

    def _recusar_modelo_de_nuvem(self):
        """Trava de privacidade (T26b): o modo local nunca fala com modelo
        '-cloud', mesmo que o nome tenha entrado por outro caminho."""
        if modelo_ollama_e_de_nuvem(self.modelo):
            raise _erro_modelo_de_nuvem_no_local(self.modelo)

    def _chat(self, contexto):
        """Chat com o pensamento efetivo; se o modelo não pensa, tenta de novo
        uma vez sem o parâmetro 'think' (sem mostrar o aviso de atualizar)."""
        self._recusar_modelo_de_nuvem()
        argumentos = {
            "model": self.modelo,
            "messages": [{"role": "user", "content": contexto}],
            "options": {
                "temperature": OLLAMA_TEMPERATURE,
                "num_ctx": OLLAMA_NUM_CTX,
            },
        }
        try:
            return self.cliente.chat(think=self.pensar, **argumentos)
        except ollama.ResponseError as erro:
            if not _recusa_por_modelo_sem_pensamento(erro):
                raise
        self._sem_pensamento = self._sem_pensamento | {self.modelo}
        try:
            return self.cliente.chat(**argumentos)
        except ollama.ResponseError as erro:
            # Já sem 'think': não é servidor antigo, então nada de aviso de
            # atualizar (e nenhuma terceira tentativa).
            raise ErroProvedor(
                f"O Ollama retornou um erro (código {erro.status_code}): {erro.error}"
            ) from erro

    def status(self):
        if modelo_ollama_e_de_nuvem(self.modelo):
            return {"ativo": False, "provedor": self.nome, "modelo": self.modelo, "motivo": "Modelo de nuvem ('cloud' no nome): o modo local não o usa.", "pensamento": self.pensar}
        try:
            modelos = self.cliente_status.list()
            nomes = [getattr(m, "model", None) for m in modelos.models if getattr(m, "model", None)]

            if self.modelo in nomes:
                return {"ativo": True, "provedor": self.nome, "modelo": self.modelo, "motivo": "Modelo local disponível.", "pensamento": self.pensar}
            return {"ativo": False, "provedor": self.nome, "modelo": self.modelo, "motivo": "Modelo não encontrado no Ollama.", "pensamento": self.pensar}
        except Exception as erro:
            return {"ativo": False, "provedor": self.nome, "modelo": self.modelo, "motivo": f"Ollama não respondeu: {erro}", "pensamento": self.pensar}

    def gerar_resposta(self, contexto):
        # Limpa antes: uma falha nunca deixa a medição da resposta anterior.
        self.ultima_medicao = None
        self._recusar_modelo_de_nuvem()
        try:
            resposta = self._chat(contexto)
            texto = resposta["message"]["content"]
            medicao = medicao_da_resposta(resposta)

        except httpx.TimeoutException as erro:
            raise ErroProvedor(
                f"O modelo local demorou mais de {OLLAMA_TIMEOUT} segundos para responder."
            ) from erro

        except ConnectionError as erro:
            raise ErroProvedor("Não consegui conectar ao Ollama. Ele está aberto?") from erro

        except TypeError as erro:
            # Biblioteca ollama antiga: não conhece o argumento 'think'.
            if "think" in str(erro):
                raise ErroProvedor(_AVISO_ATUALIZAR_OLLAMA) from erro
            raise ErroProvedor(f"Erro inesperado no modelo local: {erro}") from erro

        except ollama.ResponseError as erro:
            # Servidor Ollama antigo: recusa o campo 'think'.
            if erro.status_code == 400 and "think" in str(erro.error).lower():
                raise ErroProvedor(_AVISO_ATUALIZAR_OLLAMA) from erro
            raise ErroProvedor(
                f"O Ollama retornou um erro (código {erro.status_code}): {erro.error}"
            ) from erro

        except Exception as erro:
            raise ErroProvedor(f"Erro inesperado no modelo local: {erro}") from erro

        if not texto or not texto.strip():
            raise ErroProvedor("O modelo local não retornou texto.")

        self.ultima_medicao = medicao
        return texto.strip()

    def gerar_analise(self, prompt):
        """Gera análise local e devolve somente texto e métricas da janela."""
        self._recusar_modelo_de_nuvem()
        try:
            resposta = self.cliente.chat(
                model=self.modelo,
                messages=[{"role": "user", "content": prompt}],
                think=OLLAMA_PENSAR_ANALISE,
                options={
                    "temperature": OLLAMA_TEMPERATURE,
                    "num_ctx": OLLAMA_NUM_CTX,
                    "num_predict": ANALISE_NUM_PREDICT,
                },
            )

            def campo(objeto, nome):
                if isinstance(objeto, dict):
                    return objeto.get(nome)
                try:
                    return objeto[nome]
                except (KeyError, TypeError, AttributeError):
                    return getattr(objeto, nome, None)

            mensagem = campo(resposta, "message")
            texto = campo(mensagem, "content")

        except httpx.TimeoutException as erro:
            raise ErroProvedor(
                f"O modelo local demorou mais de {OLLAMA_TIMEOUT} segundos para responder."
            ) from erro

        except ConnectionError as erro:
            raise ErroProvedor("Não consegui conectar ao Ollama. Ele está aberto?") from erro

        except TypeError as erro:
            if "think" in str(erro):
                raise ErroProvedor(_AVISO_ATUALIZAR_OLLAMA) from erro
            raise ErroProvedor(f"Erro inesperado no modelo local: {erro}") from erro

        except ollama.ResponseError as erro:
            if erro.status_code == 400 and "think" in str(erro.error).lower():
                raise ErroProvedor(_AVISO_ATUALIZAR_OLLAMA) from erro
            raise ErroProvedor(
                f"O Ollama retornou um erro (código {erro.status_code}): {erro.error}"
            ) from erro

        except Exception as erro:
            raise ErroProvedor(f"Erro inesperado no modelo local: {erro}") from erro

        if not isinstance(texto, str) or not texto.strip():
            raise ErroProvedor("O modelo local não retornou texto.")

        return {
            "texto": texto.strip(),
            "done_reason": campo(resposta, "done_reason"),
            "prompt_eval_count": campo(resposta, "prompt_eval_count"),
            "prompt_eval_cached_count": campo(
                resposta, "prompt_eval_cached_count"
            ),
            "eval_count": campo(resposta, "eval_count"),
        }


# ============================================================
# OLLAMA CLOUD (NUVEM)
# ============================================================

def _campo_resposta(objeto, nome):
    """Lê um campo de uma resposta do ollama (dict ou objeto), ou None."""
    if isinstance(objeto, dict):
        return objeto.get(nome)
    try:
        return objeto[nome]
    except (KeyError, TypeError, AttributeError):
        return getattr(objeto, nome, None)


class OllamaNuvemProvider(AIProvider):
    """Modelos grandes nos servidores da Ollama (domínio 'ollama_nuvem').

    Usa a mesma biblioteca do modo local, mas os dados SAEM do computador:
    é um serviço de nuvem, separado do modo 'local'. A resposta deste modo
    é verificada pelo Groq (ver VERIFICADOR_DE).
    """

    nome = "Ollama Cloud"

    def __init__(self, cliente=None):
        self.api_key = (os.getenv("OLLAMA_API_KEY") or "").strip()
        modelo = (os.getenv("OLLAMA_NUVEM_MODELO") or "").strip()
        self.modelo = modelo or OLLAMA_NUVEM_MODELO_PADRAO
        # 'cliente' existe para os testes simularem a internet. Sem ele,
        # o cliente só é criado no primeiro pedido.
        self._cliente = cliente

    def _motivo_chave_invalida(self):
        if not self.api_key:
            return "OLLAMA_API_KEY não encontrada."
        if not _PADRAO_CHAVE_API.fullmatch(self.api_key):
            return (
                "A OLLAMA_API_KEY tem caracteres inválidos (aspas, acento "
                "ou espaço no meio). Cole a chave de novo."
            )
        return None

    def _motivo_inativo(self):
        motivo = self._motivo_chave_invalida()
        if motivo:
            return motivo
        if not nome_modelo_ollama_valido(self.modelo):
            return "O nome em OLLAMA_NUVEM_MODELO é inválido."
        return None

    def _obter_cliente(self):
        if self._cliente is None:
            # Endereço e chave explícitos: não dependem do OLLAMA_HOST.
            self._cliente = ollama.Client(
                host=OLLAMA_NUVEM_HOST,
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=OLLAMA_NUVEM_TIMEOUT,
            )
        return self._cliente

    def status(self):
        # Não faz pedido à internet: só confere a configuração.
        motivo = self._motivo_inativo()
        if motivo:
            return {"ativo": False, "provedor": self.nome, "modelo": self.modelo, "motivo": motivo}
        return {"ativo": True, "provedor": self.nome, "modelo": self.modelo, "motivo": "Chave do Ollama Cloud configurada."}

    def gerar_resposta(self, contexto):
        motivo = self._motivo_inativo()
        if motivo:
            raise ErroProvedor(motivo)

        resposta = self._chat(
            model=self.modelo,
            messages=[{"role": "user", "content": contexto}],
            options={"temperature": OLLAMA_NUVEM_TEMPERATURE},
        )

        try:
            texto = resposta["message"]["content"]
        except (KeyError, IndexError, TypeError):
            texto = None
        if not isinstance(texto, str) or not texto.strip():
            raise ErroProvedor("O Ollama Cloud não retornou texto.")
        return texto.strip()

    def status_analise(self):
        """Estado da análise de fontes na nuvem (T21, fase 1b). Sem pedido à internet.

        A análise usa SEMPRE o modelo medido (`MODELO_ANALISE_NUVEM`), nunca o de
        `OLLAMA_NUVEM_MODELO`; por isso só a chave precisa estar certa.
        """
        motivo = self._motivo_chave_invalida()
        return {
            "ativo": motivo is None,
            "modelo": MODELO_ANALISE_NUVEM,
            "motivo": motivo or "Chave do Ollama Cloud configurada.",
        }

    def gerar_analise(self, prompt):
        """Manda o prompt do `analisar` à nuvem e devolve texto e contagens da janela.

        Mesmas condições da medição T21m: modelo fixo, UMA mensagem de usuário,
        temperatura 0,3, teto de saída de 4096 tokens e nenhum parâmetro de
        pensamento. Só é chamado pela ferramenta `analisar_nuvem` do portão.
        """
        motivo = self._motivo_chave_invalida()
        if motivo:
            raise ErroProvedor(motivo)
        if not isinstance(prompt, str) or not prompt.strip():
            raise ErroProvedor("Prompt vazio; nada foi enviado.")
        if self.api_key in prompt:
            raise ErroProvedor(
                "A chave de API apareceu no texto a enviar; nada foi enviado."
            )
        resposta = self._chat(
            model=MODELO_ANALISE_NUVEM,
            messages=[{"role": "user", "content": prompt}],
            options={
                "temperature": OLLAMA_NUVEM_TEMPERATURE,
                "num_predict": TETO_SAIDA_NUVEM,
            },
        )
        done_reason = _campo_resposta(resposta, "done_reason")
        texto = _campo_resposta(_campo_resposta(resposta, "message"), "content")
        if not isinstance(texto, str) or not texto.strip():
            if done_reason == "length":
                texto = None  # o checar_janela explica que foi cortada
            else:
                raise ErroProvedor("O Ollama Cloud não retornou texto.")
        return {
            "texto": texto.strip() if isinstance(texto, str) else None,
            "done_reason": done_reason,
            "prompt_eval_count": _campo_resposta(resposta, "prompt_eval_count"),
            "prompt_eval_cached_count": _campo_resposta(
                resposta, "prompt_eval_cached_count"
            ),
            "eval_count": _campo_resposta(resposta, "eval_count"),
        }

    def _chat(self, **argumentos):
        """Um pedido de chat à nuvem; todo erro vira ErroProvedor sem a chave."""
        try:
            return self._obter_cliente().chat(**argumentos)
        except httpx.TimeoutException:
            raise ErroProvedor(
                f"O Ollama Cloud demorou mais de {OLLAMA_NUVEM_TIMEOUT} "
                "segundos para responder.",
                temporario=True,
            ) from None
        except (ConnectionError, httpx.HTTPError):
            # A mensagem original não é mostrada: só a nossa.
            raise ErroProvedor(
                "Falha de conexão com o Ollama Cloud. Confira a internet e "
                "tente de novo."
            ) from None
        except ollama.ResponseError as erro:
            raise ErroProvedor(
                self._mensagem_erro_http(
                    erro.status_code, argumentos.get("model")
                ),
                temporario=erro_http_aciona_plano_b(erro.status_code),
            ) from None
        except Exception as erro:
            # Só o tipo do erro: o texto poderia conter a chave.
            raise ErroProvedor(
                f"Erro inesperado no Ollama Cloud ({type(erro).__name__})."
            ) from None

    def _mensagem_erro_http(self, codigo, modelo=None):
        modelo = modelo or self.modelo
        if codigo in (401, 403):
            return (
                f"A chave OLLAMA_API_KEY foi recusada pelo Ollama Cloud (HTTP {codigo}). "
                "Confira se ela está correta e ativa."
            )
        if codigo == 402:
            return (
                f"O Ollama Cloud pediu pagamento (HTTP 402): o modelo "
                f"'{modelo}' não está no plano grátis ou os créditos do "
                "mês acabaram. Confira a variável OLLAMA_NUVEM_MODELO."
            )
        if codigo == 404:
            return (
                f"Modelo '{modelo}' não encontrado no Ollama Cloud "
                "(HTTP 404). Confira a variável OLLAMA_NUVEM_MODELO."
            )
        if codigo == 429:
            return (
                "Limite de uso do Ollama Cloud atingido (HTTP 429). "
                "Aguarde um pouco e tente de novo."
            )
        if isinstance(codigo, int) and codigo >= 500:
            return f"O servidor do Ollama Cloud está temporariamente indisponível (HTTP {codigo})."
        return f"O Ollama Cloud recusou a requisição (HTTP {codigo})."


# ============================================================
# SERVIÇOS NO FORMATO DA OPENAI (GROQ...)
# ============================================================

# Nomes de modelo desses serviços podem ter '/', ex.: openai/gpt-oss-120b.
_PADRAO_NOME_MODELO_API = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,99}")


def nome_modelo_api_valido(nome):
    """Formato de nome de modelo aceito para os serviços de nuvem."""
    return isinstance(nome, str) and _PADRAO_NOME_MODELO_API.fullmatch(nome) is not None


class ProvedorCompativelOpenAI(AIProvider):
    """Peça única para serviços de chat no formato da OpenAI.

    Cada serviço é só uma configuração: nome, artigo ("a"/"o", para as
    mensagens), URL, variável da chave, variável do modelo e modelo
    padrão. Usa o httpx.
    """

    def __init__(self, nome, artigo, url, variavel_chave, variavel_modelo,
                 modelo_padrao, timeout=60, temperatura=0.3, post=None):
        self.nome = nome
        self._artigo = artigo
        self._url = url
        self._variavel_chave = variavel_chave
        self._variavel_modelo = variavel_modelo
        self._timeout = timeout
        self._temperatura = temperatura
        self.api_key = (os.getenv(variavel_chave) or "").strip()
        modelo = (os.getenv(variavel_modelo) or "").strip()
        self.modelo = modelo or modelo_padrao
        # 'post' existe para os testes simularem a internet.
        self._post = post or httpx.post

    # "o Groq"; "do Groq".
    def _o(self, maiuscula=False):
        texto = f"{self._artigo} {self.nome}"
        return texto[0].upper() + texto[1:] if maiuscula else texto

    def _do(self):
        return f"d{self._artigo} {self.nome}"

    def _motivo_inativo(self):
        chave = self._variavel_chave
        if not self.api_key:
            return f"{chave} não encontrada."
        if not _PADRAO_CHAVE_API.fullmatch(self.api_key):
            return (
                f"A {chave} tem caracteres inválidos (aspas, acento "
                "ou espaço no meio). Cole a chave de novo."
            )
        if not nome_modelo_api_valido(self.modelo):
            return f"O nome em {self._variavel_modelo} é inválido."
        return None

    def status(self):
        motivo = self._motivo_inativo()
        if motivo:
            return {"ativo": False, "provedor": self.nome, "modelo": self.modelo, "motivo": motivo}
        return {"ativo": True, "provedor": self.nome, "modelo": self.modelo, "motivo": f"Chave {self._do()} configurada."}

    def gerar_resposta(self, contexto):
        motivo = self._motivo_inativo()
        if motivo:
            raise ErroProvedor(motivo)

        try:
            resposta = self._post(
                self._url,
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.modelo,
                    "messages": [{"role": "user", "content": contexto}],
                    "temperature": self._temperatura,
                },
                timeout=self._timeout,
            )
        except httpx.TimeoutException:
            raise ErroProvedor(
                f"{self._o(True)} demorou mais de {self._timeout} segundos para responder.",
                temporario=True,
            ) from None
        except httpx.HTTPError:
            # A mensagem original não é mostrada: só a nossa.
            raise ErroProvedor(
                f"Falha de conexão com {self._o()}. Confira a internet e tente de novo."
            ) from None

        codigo = resposta.status_code
        if codigo != 200:
            raise ErroProvedor(
                self._mensagem_erro_http(codigo),
                temporario=erro_http_aciona_plano_b(codigo),
            )

        try:
            dados = resposta.json()
        except ValueError:
            dados = None
        texto = self._extrair_texto(dados)
        if not texto:
            raise ErroProvedor(f"{self._o(True)} não retornou texto.")
        return texto

    def _mensagem_erro_http(self, codigo):
        if codigo in (401, 403):
            return (
                f"A chave {self._variavel_chave} foi recusada (HTTP {codigo}). "
                "Confira se ela está correta e ativa."
            )
        if codigo == 402:
            return (
                f"{self._o(True)} pediu pagamento (HTTP 402): o limite do "
                "plano grátis acabou."
            )
        if codigo == 404:
            return (
                f"Modelo '{self.modelo}' não encontrado n{self._artigo} {self.nome} (HTTP 404). "
                f"Confira a variável {self._variavel_modelo}."
            )
        if codigo == 413:
            return (
                f"A conversa ficou grande demais para o limite {self._do()} "
                "(HTTP 413). Tente uma pergunta mais curta ou espere um minuto."
            )
        if codigo == 429:
            return (
                f"Limite de requisições {self._do()} atingido (HTTP 429). "
                "Aguarde um pouco e tente de novo."
            )
        if codigo >= 500:
            return f"O servidor {self._do()} está temporariamente indisponível (HTTP {codigo})."
        return f"{self._o(True)} recusou a requisição (HTTP {codigo})."

    @staticmethod
    def _extrair_texto(dados):
        """choices[0].message.content: texto, ou lista de pedaços de texto.

        O raciocínio de modelos como o gpt-oss vem num campo separado
        ('reasoning') e não é mostrado.
        """
        try:
            conteudo = dados["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            return None
        if isinstance(conteudo, list):
            conteudo = "".join(
                pedaco.get("text", "")
                for pedaco in conteudo
                if isinstance(pedaco, dict) and pedaco.get("type") == "text"
            )
        if not isinstance(conteudo, str) or not conteudo.strip():
            return None
        return conteudo.strip()



class GroqProvider(ProvedorCompativelOpenAI):
    """Groq: modelos abertos grandes e muito rápidos, plano grátis sem cartão."""

    def __init__(self, post=None):
        super().__init__(
            "Groq", "o", GROQ_URL, "GROQ_API_KEY", "GROQ_MODELO",
            GROQ_MODELO_PADRAO, GROQ_TIMEOUT, GROQ_TEMPERATURE, post,
        )


# ============================================================
# MOTOR DE IA
# ============================================================

class AIEngine:
    def __init__(self):
        self.provedores = {
            "local": OllamaProvider(),
            "ollama_nuvem": OllamaNuvemProvider(),
            "groq": GroqProvider(),
        }
        self.provedor_atual = "local"

    def listar_provedores(self):
        return list(self.provedores.keys())

    def selecionar_provedor(self, nome):
        nome = nome.lower()
        if nome not in self.provedores:
            return False
        self.provedor_atual = nome
        return True

    def selecionar_modelo_local(self, nome):
        """
        Troca o modelo do Ollama e passa a usar o provedor local.
        Nome inválido ou de modelo de nuvem ('cloud' no nome, T26b): nada
        muda (nem o modelo, nem o provedor, nem o pensamento da sessão).
        """
        if not nome_modelo_ollama_valido(nome):
            return False
        if modelo_ollama_e_de_nuvem(nome):
            return False
        # Atributo da instância: o padrão da classe OllamaProvider
        # continua o mesmo para a próxima vez que o QUANTUM abrir.
        self.provedores["local"].modelo = nome
        # O modelo novo vale com o pensamento padrão dele; a escolha de
        # `pensar ligado/desligado` era do modelo anterior.
        self.provedores["local"].usar_pensamento_padrao_do_modelo()
        self.provedor_atual = "local"
        return True

    def definir_pensamento_local(self, ligado):
        """Liga ou desliga o pensamento do chat local (só nesta sessão).

        Não troca de provedor nem de modelo e não toca na nuvem.
        """
        self.provedores["local"].definir_pensar(ligado)

    def obter_provedor(self):
        return self.provedores[self.provedor_atual]

    def provedor_atual_eh_local(self):
        return self.provedor_atual == PROVEDOR_LOCAL

    def provedor_atual_eh_nuvem(self):
        return eh_provedor_nuvem(self.provedor_atual)

    def status(self):
        return self.obter_provedor().status()

    def status_todos(self):
        return {nome: prov.status() for nome, prov in self.provedores.items()}

    def gerar_resposta(self, contexto):
        return self.obter_provedor().gerar_resposta(contexto)

    def gerar_analise(self, prompt):
        """Usa a capacidade de análise específica do provedor local."""
        if not self.provedor_atual_eh_local():
            raise ErroProvedor("A análise de fontes está disponível só no modo local.")
        return self.obter_provedor().gerar_analise(prompt)

    def status_analise_nuvem(self):
        """Estado da análise de fontes na nuvem (só a chave; sem pedido à internet)."""
        return self.provedores["ollama_nuvem"].status_analise()

    def gerar_analise_nuvem(self, prompt):
        """Análise de fonte pública no Ollama Cloud (T21, fase 1b).

        Só a ferramenta `analisar_nuvem` do portão chama isto, depois da frase
        de confirmação. Nunca usa plano B nem verificação cruzada e nunca vai ao
        Groq. Devolve um dicionário: `erro` (texto, sem a chave) se falhou; senão
        `texto` e as contagens da janela.
        """
        try:
            return self.provedores["ollama_nuvem"].gerar_analise(prompt)
        except ErroProvedor as erro:
            return {"erro": str(erro)}

    def reserva_para(self, nome):
        """Serviço de nuvem reserva de 'nome' (plano B), ou None.

        None para o modo local (nunca há reserva), para provedores sem
        reserva e quando a reserva não está configurada (sem chave).
        """
        if not eh_provedor_nuvem(nome):
            return None
        reserva = RESERVA_DE.get(nome)
        if not eh_provedor_nuvem(reserva) or reserva == nome:
            return None
        provedor = self.provedores.get(reserva)
        if provedor is None or not provedor.status().get("ativo"):
            return None
        return reserva

    def medicao_da_ultima_resposta(self, nome):
        """Medição (tempos e tokens) da última resposta do provedor `nome`.

        Só o modo local informa; nuvens e provedores desconhecidos devolvem
        None. Nunca devolve algo que não seja um dicionário de números.
        """
        medicao = getattr(self.provedores.get(nome), "ultima_medicao", None)
        return medicao if isinstance(medicao, dict) else None

    def gerar_resposta_em(self, nome, contexto):
        """Gera a resposta num serviço de NUVEM escolhido, sem trocar o modo.

        Usado só pelo plano B. Recusa o modo local e nomes desconhecidos:
        quem chama já montou o contexto filtrado para esse serviço.
        """
        if not eh_provedor_nuvem(nome) or nome not in self.provedores:
            raise ErroProvedor(f"Serviço de nuvem desconhecido: {nome}.")
        return self.provedores[nome].gerar_resposta(contexto)

    def verificar_com_outra_nuvem(self, prompt):
        """Manda o prompt de verificação à outra nuvem (ver VERIFICADOR_DE).

        Devolve o texto do verificador. Sem verificador para o modo atual
        (ex.: local), nada é enviado.
        """
        verificador = VERIFICADOR_DE.get(self.provedor_atual)
        if verificador is None or verificador == self.provedor_atual:
            raise ErroProvedor(
                "Não há verificação cruzada para o provedor "
                f"{self.provedor_atual}."
            )
        return self.provedores[verificador].gerar_resposta(prompt)
