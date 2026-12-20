"""Planejamento ativo limitado em modelos causais booleanos concorrentes."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product

from teia540 import _ordenar_modelo
from teia640 import Teia as Base


@dataclass(frozen=True, order=True)
class Experimento:
    contexto: str
    fixacoes: tuple[tuple[str, bool], ...]

    def __post_init__(self):
        if (not _rotulo(self.contexto) or not isinstance(self.fixacoes, tuple)
                or any(not isinstance(x, tuple) or len(x) != 2
                       or not _rotulo(x[0]) or type(x[1]) is not bool for x in self.fixacoes)
                or tuple(sorted(dict(self.fixacoes).items())) != self.fixacoes):
            raise ValueError('Intervenção fora do formato canônico')


@dataclass(frozen=True)
class RegistroCausal:
    tipo: str
    experimento: Experimento
    medidas: tuple[tuple[str, bool], ...]
    fonte: str
    eliminadas: tuple[str, ...]


class SessaoCausal:
    """Sessão em memória. O chamador executa as intervenções e relata as medidas."""

    def __init__(self, hipoteses, contextos, *, leituras, alvos, max_fixacoes=1,
                 contextos_experimentais=None):
        if (not 1 <= len(hipoteses) <= 64 or not 1 <= len(contextos) <= 16
                or type(max_fixacoes) is not int or not 1 <= max_fixacoes <= 2
                or not all(map(_rotulo, hipoteses)) or not all(map(_rotulo, contextos))):
            raise ValueError('Limites ou identificadores inválidos')
        self._nomes = tuple(sorted(hipoteses))
        primeiro = hipoteses[self._nomes[0]]
        exogeno = next(iter(contextos.values()))
        if (not primeiro or set(primeiro) & exogeno.keys() or len(primeiro) + len(exogeno) > 64
                or any(c.keys() != exogeno.keys() or any(type(v) is not bool for v in c.values())
                       for c in contextos.values())
                or any(h.keys() != primeiro.keys() for h in hipoteses.values())):
            raise ValueError('As hipóteses devem ter as mesmas variáveis e contextos exógenos completos')
        ordens = [_ordenar_modelo(hipoteses[n], exogeno, {}) for n in self._nomes]
        nos = sorted(set(primeiro) | set(exogeno))
        self._bits = {n: 1 << i for i, n in enumerate(nos)}
        self._leituras = frozenset(leituras)
        if not 1 <= len(self._leituras) <= 32 or self._leituras - self._bits.keys():
            raise ValueError('Leituras inválidas')
        self._mascara_leituras = sum(self._bits[n] for n in self._leituras)
        self._contextos = {n: self._fixar(c.items())[1] for n, c in contextos.items()}
        self._programas = tuple(self._compilar(hipoteses[n], ordem)
                               for n, ordem in zip(self._nomes, ordens, strict=True))
        escopo = (tuple(contextos) if contextos_experimentais is None
                  else tuple(dict.fromkeys(contextos_experimentais)))
        if set(escopo) - contextos.keys():
            raise ValueError('Contexto experimental desconhecido')
        self._experimentos = _gerar(alvos, escopo, self._bits.keys(), max_fixacoes)
        self._permitidos = frozenset(self._experimentos)
        self._sobreviventes = tuple(range(len(self._nomes)))
        self._previsoes = {}
        self._medidos = {}
        self._historico = []

    def _fixar(self, pares):
        mascara = resultado = 0
        for no, valor in pares:
            bit = self._bits[no]
            mascara |= bit
            if valor:
                resultado |= bit
        return mascara, resultado

    def _compilar(self, regras, ordem):
        return tuple((self._bits[n], tuple(self._fixar(c.items()) for c in regras[n]))
                     for n in ordem if n in regras)

    @property
    def sobreviventes(self):
        return tuple(self._nomes[i] for i in self._sobreviventes)

    @property
    def historico(self):
        return tuple(self._historico)

    def disponiveis(self):
        return tuple(x for x in self._experimentos
                     if self._medidos.get(x, 0) != self._mascara_leituras)

    def _assinaturas(self, experimento):
        if experimento not in self._previsoes:
            mascara, alteracoes = self._fixar(experimento.fixacoes)
            inicial = (self._contextos[experimento.contexto] & ~mascara) | alteracoes
            previsoes = []
            for programa in self._programas:
                estado = inicial
                for saida, clausulas in programa:
                    if not (saida & mascara) and any(
                            estado & pais == valor for pais, valor in clausulas):
                        estado |= saida
                previsoes.append(estado & self._mascara_leituras)
            self._previsoes[experimento] = tuple(previsoes)
        return self._previsoes[experimento]

    def sugerir(self):
        """Retorna uma intervenção e tamanhos da partição prevista, ou None."""
        n = len(self._sobreviventes)
        if n < 2:
            return None
        melhor = None
        melhor_chave = None
        for experimento in self.disponiveis():
            sinais = self._assinaturas(experimento)
            grupos = sorted(Counter(sinais[i] for i in self._sobreviventes).values(), reverse=True)
            separados = (n * n - sum(v * v for v in grupos)) // 2
            chave = (-separados, len(experimento.fixacoes), experimento)
            if separados and (melhor_chave is None or chave < melhor_chave):
                melhor_chave = chave
                melhor = {'experimento': experimento, 'pares_separados': separados,
                          'tamanhos_previstos': tuple(grupos)}
        return melhor

    def observar(self, contexto, medidas, *, fonte):
        if contexto not in self._contextos:
            raise ValueError('Contexto desconhecido')
        return self._registrar('observação', Experimento(contexto, ()), medidas, fonte)

    def registrar_intervencao(self, experimento, medidas, *, fonte):
        if not isinstance(experimento, Experimento) or experimento not in self._permitidos:
            raise ValueError('Intervenção fora do espaço permitido')
        return self._registrar('intervenção', experimento, medidas, fonte)

    def _registrar(self, tipo, experimento, medidas, fonte):
        if (not medidas or medidas.keys() - self._leituras or not _rotulo(fonte)
                or any(type(v) is not bool for v in medidas.values())
                or len(self._historico) >= 1024):
            raise ValueError('Evidência inválida ou histórico cheio')
        mascara, resultado = self._fixar(medidas.items())
        sinais = self._assinaturas(experimento)
        restantes = tuple(i for i in self._sobreviventes if sinais[i] & mascara == resultado)
        removidas = tuple(self._nomes[i] for i in self._sobreviventes if sinais[i] & mascara != resultado)
        registro = RegistroCausal(tipo, experimento, tuple(sorted(medidas.items())), fonte, removidas)
        self._historico.append(registro)
        self._medidos[experimento] = self._medidos.get(experimento, 0) | mascara
        self._sobreviventes = restantes
        return registro

    def diagnosticar(self):
        observacionais = self._classes(Experimento(c, ()) for c in sorted(self._contextos))
        experimentais = self._classes(self._experimentos)
        n = len(self._sobreviventes)
        if not n:
            estado = 'inconsistente'
        elif n == 1:
            estado = 'identificada_no_conjunto' if self._historico and len(self._nomes) > 1 else 'hipotese_unica'
        elif len(experimentais) == 1:
            estado = 'indistinguivel_no_espaco'
        else:
            estado = 'distinguivel_no_espaco'
        return {'estado': estado, 'sobreviventes': self.sobreviventes,
                'classes_observacionais': observacionais, 'classes_experimentais': experimentais}

    def _classes(self, experimentos):
        assinaturas = [self._assinaturas(x) for x in experimentos]
        grupos = defaultdict(list)
        for i in self._sobreviventes:
            grupos[tuple(a[i] for a in assinaturas)].append(self._nomes[i])
        return tuple(tuple(g) for g in grupos.values())


def _rotulo(s):
    return isinstance(s, str) and 1 <= len(s) <= 128 and bool(s.strip())


def _gerar(alvos, contextos, nos, max_fixacoes):
    if alvos.keys() - nos:
        raise ValueError('Alvo de intervenção desconhecido')
    valores = {}
    for no, permitidos in alvos.items():
        opcoes = tuple(permitidos)
        if not opcoes or any(type(v) is not bool for v in opcoes):
            raise ValueError('Valor de intervenção inválido')
        valores[no] = sorted(set(opcoes))
    exps = []
    for c in sorted(contextos):
        for k in range(1, max_fixacoes + 1):
            for selecionados in combinations(sorted(valores), k):
                for opcoes in product(*(valores[n] for n in selecionados)):
                    if len(exps) >= 512:
                        raise ValueError('Limite de intervenções candidatas')
                    exps.append(Experimento(c, tuple(zip(selecionados, opcoes, strict=True))))
    return tuple(exps)


class Teia(Base):
    planejar_causal = staticmethod(SessaoCausal)
