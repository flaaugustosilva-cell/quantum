from unittest import TestCase

from teia880 import Hipotese
from teia890 import selecionar_sonda


class SondaTest(TestCase):
    def test_ignora_desconhecida_e_considera_custo(self):
        a,b=('C','a','R','v'),('C','b','R','v')
        h1=Hipotese('um',((a,1),(b,-1)))
        h2=Hipotese('dois',((a,-1),(b,1)))
        h3=Hipotese('tres',((b,1),))
        self.assertEqual(selecionar_sonda([h1,h2,h3],[(a,4),(b,1)]).chave,b)
        self.assertIsNone(selecionar_sonda([h2,h3],[(b,1)]))
        with self.assertRaises(ValueError):
            selecionar_sonda([h1],[(a,0)])
