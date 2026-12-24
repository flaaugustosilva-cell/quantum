"""Explicit document ingestion, conservative coordinated property lists."""
import re
from teia300 import Teia as Base
from teia240 import extrair_controlado
from teia30 import normal
class Teia(Base):
    def aprender_documento(self,texto,fonte):
        if len(texto)>16000 or not fonte.strip() or len(fonte)>256: raise ValueError('Entrada inválida')
        if any(c in texto for c in '"“”«»'): return 0,[texto]
        aceitas=[]; recusadas=[]
        for trecho in re.split(r'[;\n]+|(?<=\.)\s+',texto):
            q=normal(trecho).rstrip('.')
            if not q: continue
            try: aceitas.append(extrair_controlado(q)); continue
            except ValueError: pass
            m=re.fullmatch(r'(.+? (?:possui|tem|apresenta) )([^,]+(?:, [^,]+)* e [^,]+)',q)
            try:
                if not m: raise ValueError()
                itens=re.split(r', | e ',m[2]); props=[extrair_controlado(m[1]+i) for i in itens]
                if len(props)>16: raise ValueError()
                aceitas.extend(props)
            except ValueError: recusadas.append(trecho)
        if self.db.in_transaction: raise ValueError('Transação aberta')
        with self.db: self.db.executemany('INSERT OR IGNORE INTO alegacao VALUES (?,?,?,?,?)',((*p,fonte) for p in aceitas))
        return len(aceitas),recusadas
