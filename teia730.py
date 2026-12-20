"""Aquisições relacionais em uma transação durável por lote explícito."""
from collections import defaultdict
from itertools import islice

from teia690 import RegistroContinuo, _chave_relacional, _validar_textos
from teia720 import Teia as Base


class RegistroEmLotes(RegistroContinuo):
    def observar_lote(self, observacoes):
        """Recebe tuplas (id, chave, sinal, fonte) e indica as inserções em ordem."""
        lote = tuple(islice(observacoes, 129))
        if len(lote) > 128:
            raise ValueError('Limite de observações por lote')
        if not lote:
            return ()
        normalizadas = []
        for identificador, chave, sinal, fonte in lote:
            chave = _chave_relacional(chave)
            _validar_textos(identificador, fonte)
            if type(sinal) is not int or sinal not in (-1, 1):
                raise ValueError('Observação inválida')
            normalizadas.append((identificador, chave, fonte, sinal))

        inseridas = []
        deltas = defaultdict(lambda: [0, 0])
        with self._db:
            self._db.execute('BEGIN IMMEDIATE')
            for identificador, chave, fonte, sinal in normalizadas:
                dados = (*chave, fonte, sinal)
                escrita = self._db.execute("""
                    INSERT INTO observacao69 VALUES (?,?,?,?,?,?,?,1)
                    ON CONFLICT(id) DO NOTHING
                """, (identificador, *dados))
                nova = escrita.rowcount == 1
                inseridas.append(nova)
                if nova:
                    deltas[chave][int(sinal == -1)] += 1
                else:
                    anterior = self._db.execute("""
                        SELECT c,a,r,b,fonte,sinal FROM observacao69 WHERE id=?
                    """, (identificador,)).fetchone()
                    if anterior != dados:
                        raise ValueError('ID de aquisição reutilizado com conteúdo diferente')
            self._db.executemany("""
                INSERT INTO apoio69 VALUES (?,?,?,?,?,?)
                ON CONFLICT(c,a,r,b) DO UPDATE SET pos=pos+excluded.pos, neg=neg+excluded.neg
            """, ((*chave, *contagem) for chave, contagem in deltas.items()))
        return tuple(inseridas)


class Teia(Base):
    abrir_registro_em_lotes = staticmethod(RegistroEmLotes)
