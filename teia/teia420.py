"""v42: weak supervision from unambiguous registered relational examples."""
from teia410 import Teia as Base,frase_nova
class Teia(Base):
    def aprender_conector(self,frase):
        a,v,b=frase_nova(frase)
        i,j=self.id(a),self.id(b)
        if i is None or j is None:return 'sem referência'
        rows=self.db.execute('SELECT r,sinal FROM fato WHERE a=? AND b=? ORDER BY r LIMIT 2',(i,j)).fetchall()
        if len(rows)!=1 or rows[0][1]!=1:return 'referência ambígua ou ausente'
        r=rows[0][0]
        self.observar_parafrase(frase,f'{a} {r} {b}')
        return 'exemplo contextual registrado'
