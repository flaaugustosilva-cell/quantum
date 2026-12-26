"""v108 — escrever todas as formas de resposta, inclusive a que falhou na v107.

A v107 não aprendeu o molde geral da forma "falta": dentro dela, a segunda frase começa com
maiúscula ("... final. Supondo que ...") e a mesma parte, sozinha, começa com minúscula
("supondo que ..."). Como as duas não eram iguais letra por letra, a parte não servia de lacuna.

A v108 escreve as maiúsculas de começo de frase como um sinal separado: "⇑s" quer dizer "s
maiúsculo". Assim a mesma parte tem a mesma escrita em qualquer lugar, os moldes se alinham e a
maiúscula volta no fim. A generalização de itens do léxico da v107 se repete até não surgir
molde novo.

Operadores embutidos: os da v107 e a troca entre letra maiúscula e "⇑" + minúscula.
"""
from teia1070 import Escritor

SINAL = '⇑'


def marcar(texto):
    """Maiúscula depois de ". " vira SINAL + minúscula."""
    partes = texto.split('. ')
    return '. '.join([partes[0]] + [SINAL + p[:1].lower() + p[1:] if p[:1].isupper() else p for p in partes[1:]])


def desmarcar(texto):
    saida, i = [], 0
    while i < len(texto):
        if texto[i] == SINAL and i + 1 < len(texto):
            saida.append(texto[i + 1].upper())
            i += 2
        else:
            saida.append(texto[i])
            i += 1
    return ''.join(saida)


class EscritorMarcado(Escritor):
    def __init__(self, pares):
        super().__init__(pares)
        for _ in range(4):  # até não surgir molde novo
            novos = [m for m in self._generalizar() if m not in self.moldes]
            if not novos:
                break
            self.moldes += novos


class Aprendiz:
    """`Aprendiz(pares)` com pares (forma, português); `escrever(forma)` devolve a frase ou None."""

    def __init__(self, pares):
        if not pares:
            raise ValueError('são necessários pares de treino')
        self.escritor = EscritorMarcado([(f, marcar(t)) for f, t in pares])

    def escrever(self, forma):
        self.escritor._feitos = {}
        texto = self.escritor.traduzir(forma)
        if texto is None:
            return None
        texto = desmarcar(texto)
        return texto[:1].upper() + texto[1:]

    def bytes_modelo(self):
        return sum(len((o + a).encode()) + 2 for o, a in self.escritor.moldes) + sum(
            len((o + a).encode()) + 2 for o, a in self.escritor.dicionario.items())
