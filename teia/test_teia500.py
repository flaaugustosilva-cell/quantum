import unittest,tempfile,os,random,sqlite3
from pathlib import Path
from teia500 import Teia
from teia450 import contar
from teia400 import Teia as V40

class Teste50(unittest.TestCase):
    def setUp(self):self.t=Teia();self.addCleanup(self.t.close)
    def treinar(self):
        for a in ('alfa','beta','gama','delta'):
            self.t.aprender_documento(f'{a} possui pelo. {a} possui cauda. {a} não possui asa.','a')
        self.t.aprender_documento('novo possui pelo.','a')
    def test_persistencia(self):
        with tempfile.TemporaryDirectory() as d:
            p=str(Path(d)/'db')
            a=Teia(p)
            a.observar_parafrase('gato carrega pelo','gato possui pelo')
            a.observar_parafrase('cão carrega cauda','cão possui cauda')
            a.close()
            b=Teia(p)
            try:self.assertEqual(b.traduzir_parafrase('ave carrega pena?'),'ave possui pena?')
            finally:b.close()
    def test_conflito_linguistico(self):
        self.t.observar_parafrase('gato carrega pelo','gato possui pelo')
        self.t.observar_parafrase('cão carrega cauda','cão possui cauda')
        self.t.observar_parafrase('sol carrega clima','sol influencia clima')
        self.assertIsNone(self.t.traduzir_parafrase('ave carrega pena?'))
    def test_fraca(self):
        self.t.aprender('gato possui pelo; cão possui cauda')
        self.assertIn('registrado',self.t.aprender_conector('gato carrega pelo'))
        self.assertIn('registrado',self.t.aprender_conector('cão carrega cauda'))
        self.assertEqual(self.t.traduzir_parafrase('ave carrega pena?'),'ave possui pena?')
    def test_fraca_ambigua(self):
        self.t.aprender('gato possui pelo; gato influencia pelo')
        self.assertIn('ambígua',self.t.aprender_conector('gato carrega pelo'))
        self.assertIsNone(self.t.traduzir_parafrase('ave carrega pena?'))
    def test_redefinicao(self):
        with self.assertRaises(ValueError):self.t.observar_parafrase('gato tem pelo','gato influencia pelo')
    def test_hierarquia(self):
        for x in ('alfa','beta'):self.t.aprender_documento(f'{x} possui pelo.','f')
        for x in ('gama','delta'):self.t.aprender_documento(f'{x} possui pelo e cauda.','f')
        for x in ('eta','teta'):self.t.aprender_documento(f'{x} possui pelo, cauda e garra.','f')
        h=self.t.hierarquia_observada()
        p=[set(x['atributos']) for x in h['grupos']]
        self.assertEqual(len(h['arestas']),2)
        self.assertTrue(all(p[j]<p[i] for i,j in h['arestas']))
    def test_relacoes(self):
        self.t.aprender_documento('alfa influencia gama. beta não influencia gama. alfa influencia delta.','a')
        self.t.aprender_documento('alfa não influencia delta.','b')
        h=self.t.relacionar_grupos(['alfa','beta'],['gama','delta'],'influencia')
        self.assertEqual([h[k] for k in ('positivos','negativos','conflitos','ausentes')],[1,1,1,1])
    def test_inducao(self):
        self.treinar()
        self.assertEqual([h['sinal'] for h in self.t.avaliar_alternativas('novo',['cauda','asa','garra'])],[1,-1,0])
    def test_inducao_conjuncao(self):
        for i in range(4):
            self.t.aprender_documento(f'a{i} possui x. a{i} possui y. a{i} possui z. b{i} possui x. b{i} não possui z. c{i} possui y. c{i} não possui z.','a')
        self.t.aprender_documento('alvo possui x e y.','a')
        self.assertEqual(self.t.avaliar_alternativas('alvo',['z'])[0]['regras'][0]['antecedentes'],['x','y'])
    def test_inducao_conflitos(self):
        self.treinar();self.t.aprender_documento('alfa não possui cauda.','b')
        self.assertEqual(self.t.avaliar_alternativas('novo',['cauda'])[0]['sinal'],0)
    def test_limite(self):
        self.treinar();self.assertEqual(self.t.avaliar_alternativas('novo',['cauda'],max_exemplos=4)[0]['sinal'],1)
        self.t.aprender_documento('eta possui pelo.','a')
        self.assertEqual(self.t.avaliar_alternativas('novo',['cauda'],max_exemplos=4)[0]['estado'],'limite de exemplos')
    def test_plano(self):
        self.treinar();h=self.t.planejar_consulta('novo possui cauda?')
        self.assertEqual(h['mensagem']['valor'],0);self.assertEqual(h['hipotese']['sinal'],1)
    def test_previsao(self):
        self.treinar();self.t.registrar_previsoes('novo',['cauda','asa'])
        self.assertEqual(self.t.auditar_previsoes(),[])
        self.t.aprender_documento('novo não possui cauda. novo não possui asa.','b')
        r=self.t.auditar_previsoes()
        self.assertEqual({x['agora'] for x in r},{'compatível','contraexemplo'})
        self.assertEqual(self.t.db.execute('SELECT count(*) FROM fato').fetchone()[0],0)
        self.assertEqual(self.t.auditar_previsoes(),[])
        self.t.aprender_documento('novo possui cauda.','c')
        self.assertEqual(self.t.auditar_previsoes()[0]['agora'],'conflitante')
    def test_logica(self):
        self.t.aprender('gato possui pelo; gato não possui asa')
        for q,v in [('gato possui pelo ou gato possui asa?',1),('gato possui pelo e gato possui asa?',-1),
                    ('gato possui asa ou gato possui pata?',0),('gato possui pelo ou gato possui asa e gato possui pata?',1)]:
            self.assertEqual(self.t.ciclo(q)['semantica']['valor'],v)
    def test_parafrase_condicional(self):
        self.t.aprender('gato possui pelo; cão possui cauda')
        self.t.aprender_conector('gato carrega pelo');self.t.aprender_conector('cão carrega cauda')
        r=self.t.ciclo('gato carrega pelo?')
        self.assertTrue(r['semantica']['hipotetica']);self.assertIn('condicional',r['resposta'])
    def test_entrada_invalida(self):
        for q in (':documento ausente','gato possui pelo ou?', 'gato possui pelo e asa?', 'gato talvez possui pelo?'):
            self.assertIn('Não interpretado',self.t.ciclo(q)['resposta'])
    def test_cache(self):
        self.t.aprender('chuva influencia rio; rio influencia lago; chuva possui água')
        q='chuva possui água e chuva influencia rio?'
        self.t.ciclo(q);g=self.t._snapshot
        self.t.ciclo(q);self.assertIs(g,self.t._snapshot)
        self.t.aprender('lago influencia mar');self.t.ciclo(q);self.assertIsNot(g,self.t._snapshot)
    def test_cache_externo(self):
        with tempfile.TemporaryDirectory() as d:
            p=str(Path(d)/'db');a=Teia(p);b=Teia(p)
            try:
                a.aprender('chuva influencia rio');a.ciclo('chuva influencia rio?');g=a._snapshot
                b.aprender('rio influencia lago')
                a.ciclo('chuva influencia rio?');self.assertIsNot(g,a._snapshot)
            finally:a.close();b.close()
    def test_permutacao_conjuncao(self):
        self.t.aprender('chuva influencia rio; rio influencia lago; chuva possui água')
        a=self.t.ciclo('chuva possui água e chuva influencia rio?')
        self.t.limpar_contexto()
        b=self.t.ciclo('chuva influencia rio e chuva possui água?')
        self.assertEqual(a['contexto'],b['contexto']);self.assertEqual(a['semantica']['valor'],b['semantica']['valor'])
    def test_mascara_invalida(self):
        for p,o,n in [([4],[(0,0,0)],1),([1],[(1,1,0)],1),([1],[(0,0)],1)]:
            with self.assertRaises(ValueError):contar(p,o,n)
    @unittest.skipUnless(os.environ.get('TEIA_NATIVE45'),'nativo não configurado')
    def test_paridade_nativa(self):
        rnd=random.Random(450);lib=os.environ['TEIA_NATIVE45']
        for n in (1,7,64,65,4096):
            p=[rnd.getrandbits(n) for _ in range(12)]
            o=[]
            for _ in range(8):
                a=rnd.getrandbits(n);b=rnd.getrandbits(n)&~a;c=rnd.getrandbits(n)&~(a|b);o.append((a,b,c))
            ref=contar(p,o,n)
            for th in (1,2,4):self.assertEqual(contar(p,o,n,biblioteca=lib,trabalhadores=th),ref)
    @unittest.skipUnless(os.environ.get('TEIA_NATIVE45'),'nativo não configurado')
    def test_inducao_nativa(self):
        self.treinar();q=['cauda','asa','garra']
        self.assertEqual(self.t.avaliar_alternativas('novo',q),self.t.avaliar_alternativas('novo',q,biblioteca=os.environ['TEIA_NATIVE45'],trabalhadores=4))
    @unittest.skipUnless(os.environ.get('TEIA_NATIVE27'),'nativo não configurado')
    def test_integrado_nativo(self):
        self.t.aprender('chuva influencia rio; rio influencia lago; chuva possui água')
        q='chuva possui água e chuva influencia rio?'
        a=self.t.ciclo(q);self.t.limpar_contexto()
        b=self.t.ciclo(q,biblioteca=os.environ['TEIA_NATIVE27'],trabalhadores=4)
        self.assertEqual(a,b)
    def test_negacao_coordenada_recusada(self):
        self.assertEqual(self.t.aprender_documento('gato não possui pelo e cauda.','a')[0],0)
        self.assertEqual(self.t.aprender_documento('gato não possui pelo. gato não possui cauda.','a')[0],2)
    def test_ciclo_hipoteses(self):
        self.treinar();r=self.t.ciclo(':hipoteses novo cauda asa')
        self.assertEqual([h['sinal'] for h in r['hipoteses']],[1,-1])
        self.assertEqual(self.t.db.execute('SELECT count(*) FROM previsao470').fetchone()[0],0)
        self.t.ciclo(':prever novo cauda')
        self.assertEqual(self.t.db.execute('SELECT count(*) FROM previsao470').fetchone()[0],1)
    def test_escrita_durante_snapshot(self):
        with tempfile.TemporaryDirectory() as d:
            p=str(Path(d)/'db');a=Teia(p);a.db.execute('PRAGMA journal_mode=WAL');b=Teia(p)
            try:
                a.aprender('chuva influencia rio');orig=a._compacta_snapshot
                def escrever():
                    g=orig();b.aprender('rio influencia lago');return g
                a._compacta_snapshot=escrever
                r=a.ciclo('chuva influencia rio?')
                self.assertIn('Base modificada',r['resposta']);self.assertIsNone(a._snapshot)
            finally:a.close();b.close()
