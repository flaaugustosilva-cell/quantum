"""Revisão causal reversível com canais ruidosos e adequação explícita."""
from collections import defaultdict
from dataclasses import dataclass
from math import exp, isfinite, log

from teia650 import Experimento, SessaoCausal, _rotulo
from teia650 import Teia as Base


@dataclass(frozen=True)
class Fonte:
    unidade: str
    acuracia: float


@dataclass(frozen=True)
class Medicao:
    valor: bool | None
    acuracia_max: float | None = None


@dataclass(frozen=True)
class Evidencia:
    id: int
    experimento: Experimento
    fonte: str
    proveniencia: Fonte
    medicoes: tuple[tuple[str, Medicao], ...]


@dataclass(frozen=True)
class Revisao:
    id: int
    evidencia: int
    ativa: bool
    motivo: str
    autor: str


def _acuracia(q):
    return type(q) in (int, float) and isfinite(q) and .5 <= q <= .999


def _caudas(erros):
    """Caudas P(K >= k) de uma soma de Bernoullis independentes."""
    dist = [1.]
    for q in erros:
        dist.append(0.)
        for i in range(len(dist) - 1, 0, -1):
            dist[i] = dist[i] * (1 - q) + dist[i - 1] * q
        dist[0] *= 1 - q
    for i in range(len(dist) - 2, -1, -1):
        dist[i] += dist[i + 1]
    return dist


class SessaoRevisavel:
    """Acumula evidência sem eliminar modelos nem escrever fatos da Teia."""

    def __init__(self, hipoteses, contextos, *, fontes, **espaco):
        if (not 1 <= len(fontes) <= 128
                or any(not _rotulo(n) or not isinstance(f, Fonte) or not _rotulo(f.unidade)
                       or not _acuracia(f.acuracia) for n, f in fontes.items())):
            raise ValueError('Proveniência ou acurácia inválida')
        self._fontes = dict(fontes)
        self._motor = SessaoCausal(hipoteses, contextos, **espaco)
        self._nomes = self._motor.sobreviventes
        self._observacoes = tuple(Experimento(c, ()) for c in sorted(contextos))
        self._experimentos = self._motor.disponiveis()
        self._permitidos = frozenset(self._observacoes + self._experimentos)
        self._leituras = frozenset(self._motor._leituras)
        self._historico = []
        self._inativas = set()
        self._cache = None

    @property
    def historico(self):
        return tuple(self._historico)

    def observar(self, contexto, medicoes, *, fonte):
        return self._registrar(Experimento(contexto, ()), medicoes, fonte)

    def registrar_intervencao(self, experimento, medicoes, *, fonte):
        if not isinstance(experimento, Experimento) or not experimento.fixacoes:
            raise ValueError('Intervenção inválida')
        return self._registrar(experimento, medicoes, fonte)

    def _registrar(self, experimento, medicoes, fonte):
        if (experimento not in self._permitidos or fonte not in self._fontes or not medicoes
                or medicoes.keys() - self._leituras or len(self._historico) >= 1024):
            raise ValueError('Experimento, fonte ou medições inválidas')
        normalizadas = []
        for leitura, m in sorted(medicoes.items()):
            if m is None or type(m) is bool:
                m = Medicao(m)
            if (not isinstance(m, Medicao) or (m.valor is not None and type(m.valor) is not bool)
                    or (m.acuracia_max is not None and not _acuracia(m.acuracia_max))):
                raise ValueError('Medição ou acurácia inválida')
            normalizadas.append((leitura, m))
        registro = Evidencia(len(self._historico) + 1, experimento, fonte,
                             self._fontes[fonte], tuple(normalizadas))
        self._historico.append(registro)
        self._cache = None
        return registro

    def revisar(self, evidencia, *, ativa, motivo, autor):
        if (type(evidencia) is not int or not 1 <= evidencia <= len(self._historico)
                or not isinstance(self._historico[evidencia - 1], Evidencia)
                or type(ativa) is not bool or ativa == (evidencia not in self._inativas)
                or not _rotulo(motivo) or not _rotulo(autor) or len(self._historico) >= 1024):
            raise ValueError('Revisão inválida')
        if ativa:
            self._inativas.remove(evidencia)
        else:
            self._inativas.add(evidencia)
        registro = Revisao(len(self._historico) + 1, evidencia, ativa, motivo, autor)
        self._historico.append(registro)
        self._cache = None
        return registro

    def _agregar(self):
        blocos = defaultdict(lambda: defaultdict(set))
        ausentes = 0
        for r in self._historico:
            if not isinstance(r, Evidencia) or r.id in self._inativas:
                continue
            f = r.proveniencia
            for leitura, m in r.medicoes:
                if m.valor is None:
                    ausentes += 1
                    continue
                q = min(f.acuracia, m.acuracia_max if m.acuracia_max is not None else f.acuracia)
                blocos[r.experimento, leitura][f.unidade].add((m.valor, q))
        celulas = {}
        for chave, unidades in blocos.items():
            sinais = {v for relatos in unidades.values() for v, _ in relatos}
            votos = {}
            for unidade, relatos in unidades.items():
                llr = sum((1 if v else -1) * log(q / (1 - q)) for v, q in sorted(relatos))
                llr /= len(relatos)
                if abs(llr) > 1e-12:
                    votos[unidade] = llr > 0, 1 / (1 + exp(-abs(llr))), llr
            celulas[chave] = votos, sinais, tuple(sorted(unidades))
        return celulas, ausentes

    def _predicoes(self, experimento, leitura):
        bit = self._motor._bits[leitura]
        return tuple(bool(x & bit) for x in self._motor._assinaturas(experimento))

    def _derivar(self):
        if self._cache is not None:
            return self._cache
        celulas, ausentes = self._agregar()
        n = len(self._nomes)
        escores, reprovados = [0.] * n, [[] for _ in range(n)]
        unidades = set()
        alpha = .01 / max(1, sum(bool(votos) for votos, _, _ in celulas.values()))
        for (e, leitura), (votos, _, _) in celulas.items():
            if not votos:
                continue
            unidade = tuple(votos.values())
            unidades.update(votos)
            evidencia = sum(llr for _, _, llr in unidade)
            cauda = _caudas([1 - q for _, q, _ in unidade]) if len(unidade) >= 3 else None
            for i, previsao in enumerate(self._predicoes(e, leitura)):
                if previsao:
                    escores[i] += evidencia
                if cauda is not None:
                    contrarios = sum(v != previsao for v, _, _ in unidade)
                    if cauda[contrarios] <= alpha:
                        reprovados[i].append((e, leitura, cauda[contrarios]))
        maximo = max(escores)
        pesos = [exp(v - maximo) for v in escores]
        soma = sum(pesos)
        self._cache = celulas, ausentes, tuple(p / soma for p in pesos), reprovados, unidades, alpha
        return self._cache

    def diagnosticar(self):
        celulas, ausentes, pesos, reprovados, unidades, alpha = self._derivar()
        lider = max(range(len(pesos)), key=pesos.__getitem__)
        eleito = None
        if not unidades:
            estado = 'evidencia_insuficiente'
        elif all(reprovados):
            estado = 'possivel_inadequacao_do_conjunto'
        elif not reprovados[lider] and pesos[lider] >= .90 and len(unidades) >= 2:
            estado, eleito = 'preferida_no_conjunto', self._nomes[lider]
        else:
            estado = 'inconclusivo'
        contradicoes, possiveis_erros = [], []
        for (e, leitura), (votos, sinais, _) in celulas.items():
            if len(sinais) == 2:
                contradicoes.append((e, leitura))
            if votos and not reprovados[lider]:
                previsao = self._predicoes(e, leitura)[lider]
                if sum(v == previsao for v, _, _ in votos.values()) >= 2:
                    possiveis_erros.extend((e, leitura, u) for u, (v, _, _) in votos.items()
                                            if v != previsao)
        return {'estado': estado, 'preferida': eleito,
                'confianca_relativa': dict(zip(self._nomes, pesos, strict=True)),
                'unidades_efetivas': len(unidades), 'medicoes_ausentes': ausentes,
                'contradicoes': tuple(contradicoes), 'possiveis_erros': tuple(possiveis_erros),
                'inativas': tuple(sorted(self._inativas)), 'alpha_por_celula': alpha,
                'reprovacoes': {n: tuple(r) for n, r in zip(self._nomes, reprovados, strict=True)}}

    def prever(self, experimento, leitura, *, fonte, acuracia_max=None):
        """Previsão da leitura no canal declarado e previsão latente condicionais à lista."""
        if (experimento not in self._permitidos or leitura not in self._leituras
                or fonte not in self._fontes or (acuracia_max is not None and not _acuracia(acuracia_max))):
            raise ValueError('Previsão fora do espaço ou canal inválido')
        pesos = self._derivar()[2]
        latente = sum(p for p, v in zip(pesos, self._predicoes(experimento, leitura), strict=True) if v)
        q = self._fontes[fonte].acuracia
        if acuracia_max is not None:
            q = min(q, acuracia_max)
        return {'latente': latente, 'leitura_positiva': (1 - q) + (2 * q - 1) * latente}

    def solicitar(self):
        """Sugere uma leitura adicional, sem executar ações nem escolher uma fonte."""
        celulas, _, pesos, reprovados, unidades, _ = self._derivar()
        falhas = defaultdict(int)
        if all(reprovados):
            for motivos in reprovados:
                for e, leitura, _ in motivos:
                    falhas[e, leitura] += 1
        if falhas:
            chave = min(falhas, key=lambda k: (-falhas[k], len(celulas[k][2]), k))
            return _pedido(chave, celulas, 'rever possível inadequação')
        contradicoes = [k for k, (_, sinais, _) in celulas.items() if len(sinais) == 2]
        if contradicoes:
            chave = min(contradicoes, key=lambda k: (len(celulas[k][2]), k))
            return _pedido(chave, celulas, 'replicar leitura contraditória')
        melhor = None
        for e in self._observacoes + self._experimentos:
            for leitura in sorted(self._leituras):
                chave = e, leitura
                p = sum(w for w, v in zip(pesos, self._predicoes(e, leitura), strict=True) if v)
                n = len(celulas.get(chave, ({}, set(), ()))[2])
                ordem = (-p * (1 - p), n, len(e.fixacoes), chave)
                if melhor is None or ordem < melhor:
                    melhor = ordem
        if melhor is not None and melhor[0] < -1e-12:
            return _pedido(melhor[-1], celulas, 'discriminar hipóteses')
        if not unidades:
            return _pedido((self._observacoes[0], min(self._leituras)), celulas, 'obter evidência inicial')
        return None


def _pedido(chave, celulas, motivo):
    return {'experimento': chave[0], 'leitura': chave[1], 'motivo': motivo,
            'evitar_unidades': celulas.get(chave, ({}, set(), ()))[2]}


class Teia(Base):
    revisar_causal = staticmethod(SessaoRevisavel)
