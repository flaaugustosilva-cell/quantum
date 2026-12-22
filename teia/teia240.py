"""v24: controlled assertion ingestion with explicit abstention."""
import re
from teia30 import normal
from teia230 import Teia as Base

_ATOM = r'[^\W\d_][^\W_]{0,63}'
_ART = r'(?:o |a |os |as )?'
_REL = r'(?:possui|tem|apresenta|influencia|inibe|faz parte de|vem antes de|antes de|é um tipo de|é uma|é um)'
_PATTERN = re.compile(rf'{_ART}(?P<a>{_ATOM}) (?P<neg>não )?(?P<rel>{_REL}) {_ART}(?P<b>{_ATOM})')
_EXCLUDED = frozenset('eu tu ele ela eles elas nós vocês você isso aquilo isto alguém ninguém nada tudo todos todas todo toda algum alguma alguns algumas nenhum nenhuma qualquer cada ambos ambas muitos muitas poucos poucas sempre nunca talvez pode poderia deve seria não sim que se isto quem como o a os as um uma sem ou e nem também mais menos tipo de'.split())
_MAP = {'tem':'possui','apresenta':'possui','é uma':'é um tipo de','é um':'é um tipo de','vem antes de':'antes de'}

def extrair_controlado(frase):
    q=normal(frase)
    if q.endswith('.'): q=q[:-1]
    m=_PATTERN.fullmatch(q)
    if not m: raise ValueError('Fora da gramática controlada')
    a,b,r=m['a'],m['b'],m['rel']
    if a in _EXCLUDED or b in _EXCLUDED:
        raise ValueError('Referência ou quantificação não suportada')
    return a,_MAP.get(r,r),b,-1 if m['neg'] else 1

class Teia(Base):
    def observar_natural(self,texto,fonte):
        """Only one explicit relation, elementary names, and no pronoun resolution.
        Accepted assertions are claims, not established facts.
        """
        if not isinstance(fonte,str) or not fonte.strip() or len(fonte)>256 or len(texto)>16000:
            raise ValueError('Entrada inválida')
        if self.db.in_transaction: raise ValueError('Transação aberta')
        aceitas=[]; rejeitadas=[]
        # The contract is a list of explicit independent assertions, not
        # arbitrary prose. Reject quotation boundaries for the entire batch.
        if any(c in texto for c in '"“”«»'):
            return 0,[texto] if texto.strip() else []
        for frase in re.split(r'[;\n]+|(?<=\.)\s+',texto):
            if not frase.strip():continue
            try:aceitas.append(extrair_controlado(frase))
            except ValueError:rejeitadas.append(frase)
        with self.db:
            self.db.executemany('INSERT OR IGNORE INTO alegacao VALUES (?,?,?,?,?)',
                ((*x,fonte) for x in aceitas))
        return len(aceitas),rejeitadas

    # Deliberately make new ingestion entry points share the strict contract.
    observar=observar_natural
