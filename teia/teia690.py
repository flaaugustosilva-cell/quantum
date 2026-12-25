"""Registro contextual de observações, separado da base de fatos."""
from dataclasses import dataclass
from itertools import islice
import sqlite3

from teia680 import Teia as Base


@dataclass(frozen=True)
class Apoio:
    favoraveis: int
    contrarias: int

    @property
    def estado(self):
        if self.favoraveis:
            return 'contraditória' if self.contrarias else 'sustentada'
        return 'refutada' if self.contrarias else 'desconhecida'


def _validar_textos(*valores):
    if any(type(v) is not str or not 1 <= len(v) <= 256 or '\x00' in v for v in valores):
        raise ValueError('Rótulo inválido')


def _chave_relacional(chave):
    if isinstance(chave, (str, bytes, bytearray)):
        raise ValueError('A chave requer quatro rótulos')
    chave = tuple(islice(chave, 5))
    if len(chave) != 4:
        raise ValueError('A chave requer quatro rótulos')
    _validar_textos(*chave)
    return chave


class RegistroContinuo:
    """Cada arquivo dedicado mantém as observações, revisões e contagens ativas."""

    def __init__(self, caminho=':memory:'):
        self._db = sqlite3.connect(caminho)
        try:
            self._db.executescript("""
                CREATE TABLE IF NOT EXISTS observacao69 (
                    id TEXT PRIMARY KEY, c TEXT NOT NULL, a TEXT NOT NULL,
                    r TEXT NOT NULL, b TEXT NOT NULL, fonte TEXT NOT NULL,
                    sinal INTEGER NOT NULL, ativa INTEGER NOT NULL
                ) WITHOUT ROWID;
                CREATE TABLE IF NOT EXISTS revisao69 (
                    id TEXT PRIMARY KEY, alvo TEXT NOT NULL, ativa INTEGER NOT NULL,
                    autor TEXT NOT NULL, motivo TEXT NOT NULL
                ) WITHOUT ROWID;
                CREATE TABLE IF NOT EXISTS apoio69 (
                    c TEXT, a TEXT, r TEXT, b TEXT, pos INTEGER NOT NULL, neg INTEGER NOT NULL,
                    PRIMARY KEY(c,a,r,b), CHECK(pos >= 0 AND neg >= 0)
                ) WITHOUT ROWID;
            """)
        except BaseException:
            self._db.close()
            raise

    def close(self):
        self._db.close()

    def observar(self, identificador, chave, sinal, *, fonte):
        chave = _chave_relacional(chave)
        if type(sinal) is not int or sinal not in (-1, 1):
            raise ValueError('Observação inválida')
        _validar_textos(identificador, fonte)
        dados = (*chave, fonte, sinal)
        with self._db:
            self._db.execute('BEGIN IMMEDIATE')
            anterior = self._db.execute("""
                SELECT c,a,r,b,fonte,sinal FROM observacao69 WHERE id=?
            """, (identificador,)).fetchone()
            if anterior is not None:
                if anterior != dados:
                    raise ValueError('ID de aquisição reutilizado com conteúdo diferente')
                return False
            self._db.execute('INSERT INTO observacao69 VALUES (?,?,?,?,?,?,?,1)',
                             (identificador, *dados))
            self._db.execute("""
                INSERT INTO apoio69 VALUES (?,?,?,?,?,?)
                ON CONFLICT(c,a,r,b) DO UPDATE SET pos=pos+excluded.pos, neg=neg+excluded.neg
            """, (*chave, int(sinal == 1), int(sinal == -1)))
        return True

    def revisar(self, identificador, alvo, *, ativa, autor, motivo):
        _validar_textos(identificador, alvo, autor, motivo)
        if type(ativa) is not bool:
            raise ValueError('Revisão inválida')
        dados = (alvo, int(ativa), autor, motivo)
        with self._db:
            self._db.execute('BEGIN IMMEDIATE')
            anterior = self._db.execute("""
                SELECT alvo,ativa,autor,motivo FROM revisao69 WHERE id=?
            """, (identificador,)).fetchone()
            if anterior is not None:
                if anterior != dados:
                    raise ValueError('ID de revisão reutilizado com conteúdo diferente')
                return False
            observacao = self._db.execute("""
                SELECT c,a,r,b,sinal,ativa FROM observacao69 WHERE id=?
            """, (alvo,)).fetchone()
            if observacao is None:
                raise ValueError('Observação ausente')
            c, a, r, b, sinal, anterior = observacao
            delta = int(ativa) - anterior
            self._db.execute('INSERT INTO revisao69 VALUES (?,?,?,?,?)', (identificador, *dados))
            if delta:
                self._db.execute('UPDATE observacao69 SET ativa=? WHERE id=?', (ativa, alvo))
                self._db.execute("""
                    UPDATE apoio69 SET pos=pos+?, neg=neg+? WHERE c=? AND a=? AND r=? AND b=?
                """, (delta if sinal == 1 else 0, delta if sinal == -1 else 0, c, a, r, b))
        return True

    def consultar(self, chave):
        chave = _chave_relacional(chave)
        linha = self._db.execute("""
            SELECT pos,neg FROM apoio69 WHERE c=? AND a=? AND r=? AND b=?
        """, chave).fetchone()
        return Apoio(*(linha or (0, 0)))


class Teia(Base):
    abrir_registro_continuo = staticmethod(RegistroContinuo)
