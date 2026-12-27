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
    "conversa": "sua pergunta, as regras fixas do QUANTUM e só o histórico desse serviço",
    "subida": "só a sua pergunta, com as regras fixas do QUANTUM",
    "plano_b": "sua pergunta, as regras fixas do QUANTUM e só o que esse serviço já conhecia",
    "conferencia": "sua pergunta e a resposta, sem o histórico",
}
_COMO_TERMINOU = {
    SAIU: "enviado",
    PODE_TER_SAIDO: "o envio não terminou bem; pode ter saído",
    NAO_AUTORIZADO: "não saiu: você não autorizou",
}


@dataclass
class Percurso:
    """Metadados de UMA pergunta. Começa vazio e é preenchido pelo `CaminhoModelo`."""

    quem: Optional[str] = None  # quem respondeu; None = não houve resposta
    por_que: str = ""
    conferencia: str = ""
    envios: List[tuple] = field(default_factory=list)  # (serviço, finalidade, como terminou)

    def anotar_envio(self, servico, finalidade, situacao):
        if finalidade not in O_QUE_VAI or situacao not in _COMO_TERMINOU:
            raise ValueError("Envio desconhecido no percurso da resposta.")
        self.envios.append((servico, finalidade, situacao))

    def linhas(self):
        """Linhas para o `status`. Só vale para conversas: comandos mostram o próprio envio."""
        linhas = [f"Quem respondeu: {self.quem or 'ninguém; não houve resposta'}."]
        if self.por_que:
            linhas.append(f"Por quê: {self.por_que}.")
        if not self.envios:
            linhas.append("O que saiu do computador: nada.")
        else:
            linhas.append("O que saiu do computador:")
            for servico, finalidade, situacao in self.envios:
                linhas.append(
                    f"  - {servico}: {O_QUE_VAI[finalidade]} ({_COMO_TERMINOU[situacao]}).")
        if self.conferencia:
            linhas.append(f"Conferência por outra IA: {self.conferencia}.")
        return linhas

