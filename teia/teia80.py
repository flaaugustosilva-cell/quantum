"""Aprendizagem supervisionada de conectores proposicionais por exemplos rotulados."""
import re
from teia70 import Teia as Base
from teia30 import normal

class Teia( Base):
    def __init__(self, arquivo=':memory:'):
        super().__init__(arquivo)
        self.db.execute('CREATE TABLE IF NOT EXISTS conector_logico (expressao TEXT, a INTEGER, b INTEGER, resultado INTEGER, PRIMARY KEY(expressao,a,b,resultado)) WITHOUT ROWID')
        self.db.commit()

    def observar_logico(self, expressao, a, b, resultado):
        e=normal(expressao)
        if not re.fullmatch(r'[^\W\d_]+(?: [^\W\d_]+){0,3}',e) or len(e)>64 or e in ('e também','ou então','negação de'):
            raise ValueError('Conector inválido ou reservado.')
        if any(type(x) is not int or x not in (-1,0,1) for x in (a,b,resultado)):
            raise ValueError('Valores devem ser -1, 0 ou 1.')
        with self.db:
            if not self.db.execute('SELECT 1 FROM conector_logico WHERE expressao=?',(e,)).fetchone() and self.db.execute('SELECT count(DISTINCT expressao) FROM conector_logico').fetchone()[0]>=256:
                raise ValueError('Limite de conectores.')
            self.db.execute('INSERT OR IGNORE INTO conector_logico VALUES (?,?,?,?)',(e,a,b,resultado))
        return self.significado_logico(e)

    def significado_logico(self,e):
        dados=self.db.execute('SELECT a,b,resultado FROM conector_logico WHERE expressao=?',(normal(e),)).fetchall()
        if len({(a,b) for a,b,_ in dados})<2:return None
        candidatos=[nome for nome,fn in [('e também',min),('ou então',max)] if all(fn(a,b)==r for a,b,r in dados)]
        return candidatos[0] if len(candidatos)==1 else None

    def compor_aprendido(self,texto):
        # Delimitadores explícitos impedem confundir conectores com nomes.
        texto=normal(texto)
        if len(texto)>2048:raise ValueError('Expressão longa demais.')
        cache={}
        def trocar(m):
            e=m.group(1).strip()
            if e not in cache:cache[e]=self.significado_logico(e)
            if cache[e] is None:raise ValueError('Conector sem significado determinado: '+e)
            return ' '+cache[e]+' '
        if self.db.in_transaction:raise ValueError('Transação em andamento.')
        # Uma única visão de memória, inclusive para a resolução de conectores.
        self.db.execute('BEGIN')
        try:
            convertido=re.sub(r'\[([^\[\]]+)\]',trocar,texto)
            if '[' in convertido or ']' in convertido:raise ValueError('Delimitador inválido.')
            return self.compor(convertido)
        finally:self.db.rollback()

    def responder(self,texto):
        q=normal(texto)
        if q.startswith('avaliar ') and ('[' in q or ']' in q):
            self.ultima_semantica=None;self.ultima=None
            try:
                v,folhas=self.compor_aprendido(q[8:]); rot={1:'Confirmado',0:'Indeterminado',-1:'Refutado'}
                self.ultima=rot[v]+'. '+' | '.join(f'{x}: {rot[y]}' for x,y in folhas)+'.'
                return self.ultima
            except ValueError as e:return str(e)
        return super().responder(texto)
