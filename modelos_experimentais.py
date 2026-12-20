"""QUANTUM — Modelos experimentais em sandbox (P4, 20/12/2026).

Prepara a conexão de modelos novos, como o QUANTUM Teia Cognitiva, sem acoplá-los ao núcleo,
ao portão de autorização nem à execução de ações.

Regras (Etapa 9 do plano do ecossistema, fase B "conexão experimental"):
- Um modelo experimental só RESPONDE a consultas. Não tem acesso à porta de ação, à memória
  nem a ferramentas; recebe só o texto da pergunta e devolve texto.
- Ele nunca substitui o provedor escolhido pelo Flavio. A comparação roda ao lado, para medir.
- Nada aqui importa, carrega ou executa código de outro repositório. O adaptador do Teia é só o
  contrato: fica "não conectado" até existir uma interface de inferência estável e revisada.
- As métricas e os limiares de cada classe de tarefa são fixados ANTES do experimento
  (CRITERIOS_FASE_B) e nunca mudados depois de medir.

Antes de ligar um modelo de verdade (revisão independente de 20/12): (1) pôr limite de tempo em `consultar` e
no `comparar`; (2) o AIEngine/portão devem recusar provedores com `experimental=True` no caminho de ação (hoje o
isolamento vem de este módulo não ser chamado por ninguém); (3) erros de outros provedores mostrados na tela passam
pelo mesmo filtro do main.py.

Ciclo: Compreender/Verificar. Autonomia: nível 0 (consultiva).
"""

import time
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional

from ai_engine import AIProvider, ErroProvedor

TAMANHO_MAXIMO_PERGUNTA = 4000


@dataclass(frozen=True)
class CriterioFaseB:
    """Critério fixado antes de medir, por classe de tarefa."""

    classe: str
    metrica: str
    limiar: float
    descricao: str


# Critérios provisórios para promover um modelo experimental da fase B para a C (tarefas delimitadas).
# Valem só para conjuntos de teste independentes, com controles; a versão do modelo não é critério.
CRITERIOS_FASE_B = (
    CriterioFaseB("consistencia_logica", "acerto", 0.95, "Respostas sobre proposições registradas sem contradição."),
    CriterioFaseB("abstencao", "abstencao_correta", 0.90, "Diz 'não sei' quando a base não sustenta a resposta."),
    CriterioFaseB("recuperacao", "f1", 0.80, "Recupera relações registradas num conjunto independente."),
    CriterioFaseB("latencia", "p95_segundos", 2.0, "No notebook de 8 GB, sem GPU."),
)


class ProvedorExperimental(AIProvider):
    """Base dos modelos experimentais: só consulta, nunca ações."""

    experimental = True
    pode_agir = False

    def responder(self, pergunta: str) -> str:
        raise ErroProvedor(f"{self.nome}: não conectado.")

    def gerar_resposta(self, contexto):
        # Recebe só a última pergunta do usuário em texto; nada de histórico, memória ou ferramentas.
        pergunta = _ultima_pergunta(contexto)
        if not pergunta:
            raise ErroProvedor(f"{self.nome}: pergunta vazia.")
        return self.responder(pergunta[:TAMANHO_MAXIMO_PERGUNTA])


class ProvedorTeia(ProvedorExperimental):
    """Contrato do QUANTUM Teia Cognitiva (motor simbólico-relacional, Python + SQLite).

    Ainda não conectado por decisão do Flavio (20/12/2026): o Teia é desenvolvido em repositório
    separado, e os PRs v51–v62 não foram revisados. Quando houver interface estável, a conexão
    entra aqui (uma classe que recebe uma função `consultar(texto) -> texto`), sem mudar o núcleo.
    """

    nome = "QUANTUM Teia Cognitiva"
    modelo = "não conectado"

    def __init__(self, consultar: Optional[Callable[[str], str]] = None):
        self._consultar = consultar

    def status(self):
        ativo = self._consultar is not None
        return {"ativo": ativo, "provedor": self.nome, "modelo": self.modelo if not ativo else "experimental",
                "motivo": "Experimental: só consultas e comparações, sem ações." if ativo
                else "Não conectado: aguarda interface de inferência estável e revisão científica."}

    def responder(self, pergunta: str) -> str:
        if self._consultar is None:
            raise ErroProvedor(f"{self.nome}: não conectado.")
        try:
            resposta = self._consultar(pergunta)
        except Exception as erro:  # o experimento nunca derruba o QUANTUM
            raise ErroProvedor(f"{self.nome}: falhou ({type(erro).__name__}).") from erro
        if not isinstance(resposta, str):
            raise ErroProvedor(f"{self.nome}: resposta não é texto.")
        return resposta


def _ultima_pergunta(contexto) -> str:
    if isinstance(contexto, str):
        return contexto.strip()
    if isinstance(contexto, list):
        for item in reversed(contexto):
            if isinstance(item, dict) and item.get("role") == "user" and isinstance(item.get("content"), str):
                return item["content"].strip()
    return ""


@dataclass
class ResultadoComparacao:
    provedor: str
    resposta: Optional[str]
    erro: Optional[str]
    segundos: float
    experimental: bool = False


@dataclass
class Comparacao:
    pergunta: str
    resultados: List[ResultadoComparacao] = field(default_factory=list)


def comparar(pergunta: str, provedores: Dict[str, AIProvider], relogio=time.monotonic) -> Comparacao:
    """Faz a mesma pergunta a cada provedor e registra resposta, erro e tempo, lado a lado.

    A pergunta vai a TODOS os provedores passados (os de nuvem a enviam pela rede). Não escolhe vencedor, não grava
    nada e não executa nada: só devolve os dados para avaliação, em memória.
    """
    comp = Comparacao(pergunta=pergunta)
    contexto = [{"role": "user", "content": pergunta}]
    for nome, prov in provedores.items():
        inicio = relogio()
        resposta, erro = None, None
        try:
            resposta = prov.gerar_resposta(contexto)
        except ErroProvedor as e:
            erro = str(e)
        except Exception as e:  # um provedor com defeito não impede os outros
            erro = f"{type(e).__name__}"
        comp.resultados.append(ResultadoComparacao(nome, resposta if isinstance(resposta, str) else None, erro,
                                                   round(relogio() - inicio, 3), getattr(prov, "experimental", False)))
    return comp
