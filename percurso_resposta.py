"""O percurso da última pergunta respondida, mostrado no comando `status` (rodada 002).

Guarda, só na memória do programa e só da última pergunta, METADADOS: quem respondeu, por que
esse caminho, o que saiu do computador e como terminou a conferência. Nunca guarda a pergunta,
a resposta nem o histórico; nada vai a disco, a modelo ou à nuvem. Na dúvida sobre um envio,
o texto diz que pode ter saído, nunca que não saiu.
"""

from dataclasses import dataclass, field
from typing import List, Optional

SAIU = "saiu"
PODE_TER_SAIDO = "pode_ter_saido"
NAO_AUTORIZADO = "nao_autorizado"

# O que cada finalidade manda; o texto é fixo e não cita nada da conversa.
O_QUE_VAI = {
    "conversa": ("sua pergunta, as regras fixas do QUANTUM, só o histórico desse serviço "
                 "e o seu nome, se você o disse a ele"),
    "subida": "só a sua pergunta, com as regras fixas do QUANTUM",
    "plano_b": ("sua pergunta, as regras fixas do QUANTUM e só o que esse serviço já conhecia "
                "(histórico e nome ditos a ele)"),
    "conferencia": "sua pergunta e a resposta, sem o histórico",
}
_COMO_TERMINOU = {
    SAIU: "enviado",
    PODE_TER_SAIDO: "o envio não terminou bem; pode ter saído",
    NAO_AUTORIZADO: "não saiu: não houve autorização",
}


@dataclass(eq=False)  # dois envios iguais continuam sendo dois
class Envio:
    """UM envio. Nasce como "pode ter saído", antes da chamada, para que uma interrupção ou um
    erro inesperado nunca vire "nada saiu"."""

    servico: str
    finalidade: str
    situacao: str = PODE_TER_SAIDO


@dataclass
class Percurso:
    """Metadados de UMA pergunta. Começa vazio e é preenchido pelo `CaminhoModelo`."""

    quem: Optional[str] = None  # quem respondeu; None = não houve resposta
    por_que: str = ""
    conferencia: str = ""
    envios: List[Envio] = field(default_factory=list)

    def abrir_envio(self, servico, finalidade):
        """Chame ANTES de enviar. Devolve a função que diz como terminou (None: nada saiu)."""
        if finalidade not in O_QUE_VAI:
            raise ValueError("Finalidade de envio desconhecida.")
        envio = Envio(servico, finalidade)
        self.envios.append(envio)

        def terminou(situacao):
            if situacao is None:
                self.envios.remove(envio)
            elif situacao in _COMO_TERMINOU:
                envio.situacao = situacao
            else:
                raise ValueError("Situação de envio desconhecida.")

        return terminou

    def linhas(self):
        """Linhas para o `status`. Só vale para conversas: comandos mostram o próprio envio."""
        linhas = [f"Quem respondeu: {self.quem or 'ninguém; não houve resposta'}."]
        if self.por_que:
            linhas.append(f"Por quê: {self.por_que}.")
        if not self.envios:
            linhas.append("O que saiu do computador nessa pergunta: nada.")
        else:
            linhas.append("O que saiu do computador nessa pergunta:")
            for envio in self.envios:
                linhas.append(f"  - {envio.servico}: {O_QUE_VAI[envio.finalidade]}. "
                              f"Situação: {_COMO_TERMINOU[envio.situacao]}.")
        if self.conferencia:
            linhas.append(f"Conferência por outra IA: {self.conferencia}.")
        return linhas

