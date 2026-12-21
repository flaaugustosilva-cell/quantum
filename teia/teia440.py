"""v44: observed relational patterns between groups, including unknown pairs."""
from teia430 import Teia as Base
from teia30 import REL,normal
class Teia(Base):
    def relacionar_grupos(self,origem,destino,relacao):
        if relacao not in REL:raise ValueError('Relação inválida')
        def nomes(xs):
            xs=list(dict.fromkeys(normal(x) for x in xs))
            if not 1<=len(xs)<=64 or any(not x or len(x)>128 for x in xs):raise ValueError('Limite de grupo')
            return xs
        a,b=nomes(origem),nomes(destino)
        qa=','.join('?' for _ in a);qb=','.join('?' for _ in b)
        # Group by pair first, then distinguish conflicts and missing values.
        conta={(lo,hi):n for lo,hi,n in self.db.execute(f"""SELECT lo,hi,count(*) FROM
          (SELECT min(s) lo,max(s) hi FROM alegacao WHERE r=? AND a IN ({qa}) AND b IN ({qb}) GROUP BY a,b)
          GROUP BY lo,hi""",(relacao,*a,*b))}
        p=conta.get((1,1),0);n=conta.get((-1,-1),0);c=conta.get((-1,1),0)
        return {'estado':'padrão alegado','positivos':p,'negativos':n,'conflitos':c,'ausentes':len(a)*len(b)-p-n-c}
