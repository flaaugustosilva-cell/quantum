import os
import re
import threading
from contextlib import contextmanager

import httpx
from functools import cached_property

# O SDK cria um cliente global ao ser importado, que lê estas variáveis. Um proxy com esquema que o httpx não
# conhece, ou um OLLAMA_HOST malformado, derrubava a importação. O QUANTUM não usa esse cliente nem o ambiente.
_VARIAVEIS_DO_SDK = ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY", "OLLAMA_HOST")
_TRAVA_DO_SDK = threading.RLock()


@contextmanager
def _ambiente_neutro():
    """Esconde proxy e endereço só enquanto o SDK é importado e devolve tudo como estava."""
    nomes = {n for base in _VARIAVEIS_DO_SDK for n in (base, base.lower())}
    with _TRAVA_DO_SDK:
        guardadas = {n: os.environ.pop(n) for n in nomes if n in os.environ}
        os.environ["NO_PROXY"] = "*"  # sem isto, o proxy do Windows entraria no lugar
        try:
            yield
        finally:
            os.environ.pop("NO_PROXY", None)
            os.environ.update(guardadas)


class _Ollama:
    """Adia a dependência até a primeira operação do provedor."""

    falha = ""  # tipo do erro, quando o SDK existe mas não abre

    @cached_property
    def _tipos(self):
        try:
            with _ambiente_neutro():
                import ollama
        except Exception as erro:  # noqa: BLE001  (instalação quebrada não falha só com ImportError)
            if not isinstance(erro, ImportError):
                self.falha = type(erro).__name__
            # Sem SDK, nenhum erro pode ser ResponseError. A tupla vazia
            # mantém o except válido sem repetir a importação ao tratar a falha.
            return None, ()
        return ollama.Client, ollama.ResponseError

    @cached_property
    def Client(self):
        cliente, _ = self._tipos
        if cliente is None:
            if self.falha:
                raise ErroSemSDK(f"A dependência do Ollama não abriu ({self.falha}). Reinstale-a e reinicie.")
            raise ErroSemSDK("Falta a dependência do Ollama. Confira o ambiente e reinicie.")
        return cliente

    @property
    def ResponseError(self):
        return self._tipos[1]


ollama = _Ollama()


from analise_nuvem import MODELO_ANALISE_NUVEM, TETO_SAIDA_NUVEM
from compreensao import ANALISE_NUM_PREDICT
from papeis_conversa import montar_mensagens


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

# Quanto tempo o Ollama mantém o modelo local na memória depois do último
# uso. O padrão dele é 5 minutos: depois disso o modelo é descarregado e a
# próxima chamada gasta de 25 a 40 s só para carregar (medido em 07/11/2026
# no planejador: 44,4 s com o carregamento, 9,5 s sem). 15 minutos, não mais: o PC
# tem 8 GB e o modelo parado ocupa uns 4,6 GB (T32, ameaça T7). Não muda o que o
# modelo recebe nem o que sai do computador.
OLLAMA_KEEP_ALIVE = "15m"

# True = liga o "pensamento" do Qwen3 (ele raciocina antes de
# responder). Na avaliação de 05/10, o qwen3:1.7b fez 39/52 com
# pensamento (53 s por resposta) e 22/52 sem (24 s). O Flavio escolheu
# qualidade: ligado. Mude para False se precisar de mais velocidade.
OLLAMA_PENSAR = True

# Padrão de pensamento por modelo do chat local (decisões de 09/10 e 16/10): o
# Qwen3 pensa; gemma4 (em 16/10, gemma4:e2b fez 43/52 em 20,1 s desligado e
# 43/52 em 73,0 s ligado), llama3.2 e gemma3 ficam com pensamento desligado.
# A chave é o nome do modelo sem a etiqueta (o que vem depois de ':'). Modelo
# fora da tabela usa OLLAMA_PENSAR.
OLLAMA_PENSAR_POR_MODELO = {
    "qwen3": True,
    "gemma4": False,
    "llama3.2": False,
    "gemma3": False,
}

# Modelos cujo chat vai com papéis (regras em "system" e a conversa em turnos). Só os medidos
# (tarefa 16, docs/item16_prompt_papeis.md); os outros recebem o bloco único de sempre.
OLLAMA_MODELOS_COM_PAPEIS = frozenset({"gemma4:e2b"})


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

# Planejador de pedidos (I2): sempre o modelo LOCAL, sem pensamento, temperatura
# 0 e saída curta (um JSON pequeno). Tempo limite próprio: planejar que demora
# demais não vale a pena e o QUANTUM segue pelo caminho normal.
OLLAMA_PLANO_TIMEOUT = 60
OLLAMA_PLANO_NUM_PREDICT = 400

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


def _post_sem_proxy(*args, **kwargs):
    """`httpx.post` que nunca obedece ao proxy do sistema (item 11a). É o padrão de
    `ProvedorCompativelOpenAI._post`, então quem chama `provedor._post` (até os
    scripts de avaliação) herda a trava."""
    kwargs["trust_env"] = False
    return httpx.post(*args, **kwargs)


def _erro_modelo_de_nuvem_no_local(nome):
    return ErroProvedor(
        f"O modelo {nome!r} roda na nuvem da Ollama (tem 'cloud' no nome) e "
        "o modo local não o usa: nada foi enviado. Escolha um modelo "
        "local (ex.: usar modelo gemma4:e2b) ou use 'usar nuvem'."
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

# O registro central de provedores (identidade, nuvem, verificador, reserva e
# nomes de exibição) fica em provedores.py (Item 4f).
from provedores import (
    CODIGOS_HTTP_PLANO_B,
    InfoProvedor,
    NOMES_PROVEDORES,
    PROVEDOR_LOCAL,
    PROVEDORES_NUVEM,
    REGISTRO_PROVEDORES,
    RESERVA_DE,
    VERIFICADOR_DE,
    erro_http_aciona_plano_b,
    obter_info_provedor,
    reserva_de,
    validar_registro_provedores,
    verificador_de,
)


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


class ErroSemSDK(ErroProvedor):
    """A biblioteca do Ollama falta ou não abre: a mensagem já está pronta para a tela."""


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
    o Ollama não informou nada. É dado de medição: só aparece na tela e no registro
    local só de números (registro_medidas.py); nunca vai à memória, a modelo ou à nuvem. Os tempos do Ollama vêm em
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


def _cliente_local(timeout):
    # O SDK lê a credencial da nuvem inclusive com trust_env=False.
    # Remova-a antes da primeira requisição, sem alterar o ambiente do processo.
    cliente = ollama.Client(host=OLLAMA_HOST_LOCAL, timeout=timeout, trust_env=False)
    cliente._client.headers.pop("authorization", None)
    return cliente


class OllamaProvider(AIProvider):
    nome = "Ollama"
    modelo = "gemma4:e2b"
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
    # Só a medição troca na instância (vazio = bloco único para todos).
    modelos_com_papeis = OLLAMA_MODELOS_COM_PAPEIS

    @cached_property
    def cliente(self):
        return _cliente_local(OLLAMA_TIMEOUT)

    @cached_property
    def cliente_status(self):
        return _cliente_local(OLLAMA_STATUS_TIMEOUT)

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

    def _mensagens(self, contexto):
        """O contexto do chat com papéis, ou no bloco único se não se aplicar."""
        if self.modelo in self.modelos_com_papeis:
            mensagens = montar_mensagens(contexto)
            if mensagens is not None:
                return mensagens
        return [{"role": "user", "content": contexto}]

    def _chat(self, contexto):
        """Chat com o pensamento efetivo; se o modelo não pensa, tenta de novo
        uma vez sem o parâmetro 'think' (sem mostrar o aviso de atualizar)."""
        self._recusar_modelo_de_nuvem()
        argumentos = {
            "model": self.modelo,
            "messages": self._mensagens(contexto),
            "keep_alive": OLLAMA_KEEP_ALIVE,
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

            # Sem versão no nome ("phi4-mini"), o Ollama usa e lista "phi4-mini:latest".
            if self.modelo in nomes or (":" not in self.modelo and f"{self.modelo}:latest" in nomes):
                return {"ativo": True, "provedor": self.nome, "modelo": self.modelo, "motivo": "Modelo local disponível.", "pensamento": self.pensar}
            return {"ativo": False, "provedor": self.nome, "modelo": self.modelo, "motivo": "Modelo não encontrado no Ollama.", "pensamento": self.pensar}
        except ErroSemSDK as erro:
            return {"ativo": False, "provedor": self.nome, "modelo": self.modelo, "motivo": str(erro), "pensamento": self.pensar}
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

        except ErroSemSDK:
            raise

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

    def gerar_analise(self, prompt, modelo=None):
        """Gera análise local e devolve somente texto e métricas da janela.

        `modelo` (opcional) fixa o modelo desta chamada sem mexer no do chat
        (a C2 usa o medido, `gemma4:e2b`); sem ele vale o modelo atual."""
        self._recusar_modelo_de_nuvem()
        modelo_usado = self.modelo if modelo is None else modelo
        if modelo is not None:
            if not nome_modelo_ollama_valido(modelo):
                raise ErroProvedor("Nome de modelo inválido para a análise.")
            if modelo_ollama_e_de_nuvem(modelo):
                raise _erro_modelo_de_nuvem_no_local(modelo)
        try:
            resposta = self.cliente.chat(
                model=modelo_usado,
                messages=[{"role": "user", "content": prompt}],
                keep_alive=OLLAMA_KEEP_ALIVE,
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

        except ErroSemSDK:
            raise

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


    def gerar_plano(self, prompt, esquema=None, modelo=None, num_predict=None):
        """Planejamento local (I2): devolve {"texto": ...} com o JSON do plano.

        Só o modelo local (nunca nuvem). `modelo` é o modelo do planejador (o
        Nucleo passa sempre o medido, `planejador.MODELO_PLANEJADOR`), sem
        mexer no modelo do chat; sem ele, usa o modelo atual deste provedor
        (é o que o `avaliar_planejador.py` mede). Tenta limitar a saída pelo
        esquema JSON; se o Ollama não aceitar, tenta `format="json"` e, por
        último, sem formato (o validador do planejador confere tudo de
        qualquer jeito). `num_predict` (opcional, T28) troca só o teto de saída;
        sem ele vale `OLLAMA_PLANO_NUM_PREDICT`.
        """
        # Limpa antes: uma falha nunca deixa a medição do plano anterior.
        self.ultima_medicao_plano = None
        modelo_plano = self.modelo if modelo is None else modelo
        if not nome_modelo_ollama_valido(modelo_plano):
            raise ErroProvedor("Nome de modelo inválido para o planejador.")
        if modelo_ollama_e_de_nuvem(modelo_plano):
            raise _erro_modelo_de_nuvem_no_local(modelo_plano)
        cliente = getattr(self, "_cliente_plano", None)
        if cliente is None:
            cliente = _cliente_local(OLLAMA_PLANO_TIMEOUT)
            self._cliente_plano = cliente
        formatos = ([esquema] if esquema else []) + ["json", None]
        resposta = None
        for posicao, formato in enumerate(formatos):
            argumentos = {
                "model": modelo_plano,
                "messages": [{"role": "user", "content": prompt}],
                "keep_alive": OLLAMA_KEEP_ALIVE,
                "think": False,
                "options": {
                    "temperature": 0,
                    "num_ctx": OLLAMA_NUM_CTX,
                    "num_predict": (
                        OLLAMA_PLANO_NUM_PREDICT if num_predict is None else num_predict
                    ),
                },
            }
            if formato is not None:
                argumentos["format"] = formato
            try:
                resposta = cliente.chat(**argumentos)
                break
            except httpx.TimeoutException as erro:
                raise ErroProvedor(
                    f"O planejador local demorou mais de {OLLAMA_PLANO_TIMEOUT} segundos."
                ) from erro
            except ConnectionError as erro:
                raise ErroProvedor("Não consegui conectar ao Ollama. Ele está aberto?") from erro
            except TypeError as erro:
                if "think" in str(erro):
                    raise ErroProvedor(_AVISO_ATUALIZAR_OLLAMA) from erro
                raise ErroProvedor(f"Erro inesperado no modelo local: {erro}") from erro
            except ollama.ResponseError as erro:
                ultimo_formato = posicao == len(formatos) - 1
                if erro.status_code == 400 and not ultimo_formato:
                    continue  # o Ollama não aceitou este formato: tenta o próximo
                if erro.status_code == 400 and "think" in str(erro.error).lower():
                    raise ErroProvedor(_AVISO_ATUALIZAR_OLLAMA) from erro
                raise ErroProvedor(
                    f"O Ollama retornou um erro (código {erro.status_code}): {erro.error}"
                ) from erro
            except Exception as erro:
                raise ErroProvedor(f"Erro inesperado no modelo local: {erro}") from erro

        mensagem = _campo_resposta(resposta, "message")
        texto = _campo_resposta(mensagem, "content")
        if not isinstance(texto, str) or not texto.strip():
            raise ErroProvedor("O modelo local não retornou texto.")
        try:
            self.ultima_medicao_plano = medicao_da_resposta(resposta)
        except Exception:
            self.ultima_medicao_plano = None  # medir nunca derruba o plano
        return {"texto": texto.strip()}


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
                trust_env=False,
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
        pensamento. Só é chamado pelas ferramentas `analisar_nuvem` e
        `sintetizar_nuvem` (v1.26.0) do portão, e pelo `avaliar_sintese.py`
        depois do aviso e do `sim`.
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
        except ErroSemSDK:
            raise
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
        self._post = post or _post_sem_proxy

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
                trust_env=False,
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

    def gerar_plano(self, prompt, esquema=None, modelo=None, num_predict=None):
        """Planejamento de pedidos (I2): SEMPRE o modelo local, qualquer que seja
        o modo de conversa. O texto do planejador nunca vai à nuvem. `modelo`
        escolhe o modelo local do plano sem trocar o modelo do chat; `num_predict`
        (T28) troca só o teto de saída."""
        if num_predict is None:
            return self.provedores[PROVEDOR_LOCAL].gerar_plano(
                prompt, esquema, modelo=modelo
            )
        return self.provedores[PROVEDOR_LOCAL].gerar_plano(
            prompt, esquema, modelo=modelo, num_predict=num_predict
        )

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
        reserva = reserva_de(nome)
        if not eh_provedor_nuvem(reserva) or reserva == nome:
            return None
        provedor = self.provedores.get(reserva)
        if provedor is None or not provedor.status().get("ativo"):
            return None
        return reserva

    def medicao_do_ultimo_plano(self):
        """Medição (tempos e tokens) da última chamada do planejador local.

        Só números, só para a tela; None se não houve ou o Ollama não informou.
        """
        medicao = getattr(
            self.provedores.get(PROVEDOR_LOCAL), "ultima_medicao_plano", None
        )
        return medicao if isinstance(medicao, dict) else None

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
        verificador = verificador_de(self.provedor_atual)
        if verificador is None or verificador == self.provedor_atual:
            raise ErroProvedor(
                "Não há verificação cruzada para o provedor "
                f"{self.provedor_atual}."
            )
        return self.provedores[verificador].gerar_resposta(prompt)
