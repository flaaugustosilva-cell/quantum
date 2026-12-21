"""Composição contextual autorizada com prova sobre observações revisáveis."""
from dataclasses import dataclass
from itertools import islice

from teia690 import _chave_relacional, _validar_textos
from teia730 import RegistroEmLotes, Teia as Base

LIMITE_INTERMEDIARIOS = 256
LIMITE_REGRAS = 32


@dataclass(frozen=True)
class RegraDeComposicao:
    primeira: str
    segunda: str
    conclusao: str

    def __post_init__(self):
        _validar_textos(self.primeira, self.segunda, self.conclusao)


@dataclass(frozen=True)
class Premissa:
    chave: tuple[str, str, str, str]
    identificador: str
    fonte: str


@dataclass(frozen=True)
class Prova:
    regra: RegraDeComposicao
    premissas: tuple[Premissa, Premissa]


@dataclass(frozen=True)
class Derivacao:
    estado: str
    prova: Prova | None = None


class RegistroComDerivacao(RegistroEmLotes):
    def __init__(self, caminho=':memory:'):
        super().__init__(caminho)
        try:
            self._db.execute("""
                CREATE INDEX IF NOT EXISTS testemunha74
                ON observacao69 (c,a,r,b,ativa,sinal,id)
            """)
        except BaseException:
            self.close()
            raise

    def _testemunha(self, chave):
        id_, fonte = self._db.execute("""
            SELECT id,fonte FROM observacao69
            WHERE c=? AND a=? AND r=? AND b=? AND ativa=1 AND sinal=1
            ORDER BY id LIMIT 1
        """, chave).fetchone()
        return Premissa(chave, id_, fonte)

    def consultar_derivacao(self, chave, regras):
        """Consulta fatos relatados e deriva apenas de premissas ativas sem conflito."""
        c, a, relacao, b = _chave_relacional(chave)
        regras = tuple(islice(regras, LIMITE_REGRAS + 1))
        if len(regras) > LIMITE_REGRAS or any(type(r) is not RegraDeComposicao for r in regras):
            raise ValueError('Limite ou tipo de regra inválido')

        self._db.execute('BEGIN')
        try:
            return self._derivar_snapshot((c, a, relacao, b), regras)
        finally:
            self._db.rollback()

    def _derivar_snapshot(self, chave, regras):
        c, a, relacao, b = chave
        direto = self.consultar((c, a, relacao, b))
        if direto.favoraveis or direto.contrarias:
            return Derivacao(direto.estado)
        alcance_limitado = False
        for regra in regras:
            if regra.conclusao != relacao:
                continue
            linhas = self._db.execute("""
                SELECT b FROM apoio69 WHERE c=? AND a=? AND r=? AND pos>0 AND neg=0
                ORDER BY b LIMIT ?
            """, (c, a, regra.primeira, LIMITE_INTERMEDIARIOS + 1)).fetchall()
            if not linhas:
                continue
            alcance_limitado |= len(linhas) > LIMITE_INTERMEDIARIOS
            intermediarios = [x for x, in linhas[:LIMITE_INTERMEDIARIOS]]
            parametros = ','.join('?' for _ in intermediarios)
            segunda = self._db.execute(f"""
                SELECT a FROM apoio69 WHERE c=? AND r=? AND b=? AND pos>0 AND neg=0
                AND a IN ({parametros}) ORDER BY a LIMIT 1
            """, (c, regra.segunda, b, *intermediarios)).fetchone()
            if segunda is not None:
                x, = segunda
                prova = Prova(regra, (
                    self._testemunha((c, a, regra.primeira, x)),
                    self._testemunha((c, x, regra.segunda, b)),
                ))
                return Derivacao('derivada', prova)
        return Derivacao('limite' if alcance_limitado else 'desconhecida')


class Teia(Base):
    abrir_registro_com_derivacao = staticmethod(RegistroComDerivacao)
