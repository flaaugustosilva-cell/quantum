"""Substituição explicitamente autorizada de uma observação ativa."""
from teia690 import _validar_textos
from teia840 import RegistroAdaptativo, Teia as Base


class RegistroComSubstituicao(RegistroAdaptativo):
    def __init__(self, caminho=':memory:'):
        super().__init__(caminho)
        try:
            self._db.execute("""
                CREATE TABLE IF NOT EXISTS substituicao86 (
                    id TEXT PRIMARY KEY, anterior TEXT NOT NULL, nova TEXT NOT NULL,
                    sinal INTEGER NOT NULL, autor TEXT NOT NULL, motivo TEXT NOT NULL
                ) WITHOUT ROWID
            """)
        except BaseException:
            self.close()
            raise

    def substituir(self, identificador, anterior, nova, sinal, *, autor, motivo):
        """Desativa uma aquisição e insere outra com a mesma chave e fonte."""
        _validar_textos(identificador, anterior, nova, autor, motivo)
        if type(sinal) is not int or sinal not in (-1, 1):
            raise ValueError('Sinal inválido')
        dados = (anterior, nova, sinal, autor, motivo)
        with self._db:
            self._db.execute('BEGIN IMMEDIATE')
            existente = self._db.execute("""
                SELECT anterior,nova,sinal,autor,motivo FROM substituicao86 WHERE id=?
            """, (identificador,)).fetchone()
            if existente is not None:
                if existente != dados:
                    raise ValueError('ID de substituição reutilizado')
                return False
            atual = self._db.execute("""
                SELECT c,a,r,b,fonte,sinal FROM observacao69 WHERE id=? AND ativa=1
            """, (anterior,)).fetchone()
            if atual is None:
                raise ValueError('Antecessora ausente ou inativa')
            if (self._db.execute('SELECT 1 FROM observacao69 WHERE id=?', (nova,)).fetchone()
                    or self._db.execute('SELECT 1 FROM revisao69 WHERE id=?', (identificador,)).fetchone()):
                raise ValueError('ID de aquisição ou revisão reutilizado')
            *chave, fonte, anterior_sinal = atual
            self._db.execute('INSERT INTO substituicao86 VALUES (?,?,?,?,?,?)', (identificador, *dados))
            self._db.execute('INSERT INTO revisao69 VALUES (?,?,0,?,?)',
                             (identificador, anterior, autor, motivo))
            self._db.execute('UPDATE observacao69 SET ativa=0 WHERE id=?', (anterior,))
            self._db.execute('INSERT INTO observacao69 VALUES (?,?,?,?,?,?,?,1)',
                             (nova, *chave, fonte, sinal))
            delta = int(sinal == 1) - int(anterior_sinal == 1)
            self._db.execute('UPDATE apoio69 SET pos=pos+?,neg=neg-? WHERE c=? AND a=? AND r=? AND b=?',
                             (delta, delta, *chave))
        return True


class Teia(Base):
    abrir_registro_com_substituicao = staticmethod(RegistroComSubstituicao)
