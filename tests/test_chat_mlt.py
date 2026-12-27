"""Testes isolados, com consultas simuladas, sem serviço ou dados pessoais."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch, Mock
import unittest
from tests import test_t30_janela as t30
from mlt.chat import consultar, registro
from mlt.catalogo import ARQUIVOS, recurso
from mlt.memoria_mlt import Classificador, Diario
from mlt.laboratorio import Laboratorio

RAIZ = Path(__file__).resolve().parents[1]


def turno(q='O que é o Sol?'):
    leitor = Mock()
    leitor.responder.return_value = []
    return consultar(leitor,q)


class Testes(TestCase):
    def setUp(self):
        pasta = TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.destino = Path(pasta.name)/'teste.sqlite3'
        self.d = Diario(self.destino)
        self.addCleanup(self.d.db.close)
        self.lab = object.__new__(Laboratorio)
        self.lab.diario = self.d
        self.lab.ids = {}
        self.lab.coleta = self.lab.aviso = self.lab.chat = Mock()
        self.lab.parar()

    def test_desligada_e_sem_retroatividade(self):
        r = turno()
        self.lab.registrar(r)
        self.lab.gravando = True
        self.lab.registrar(r,True)
        self.assertEqual(self.d.listar(),[])

    def test_exportacoes_em_pasta_privada(self):
        from mlt.memoria_mlt import exportar
        with patch.object(Path,'home',return_value=self.destino.parent):
            a = exportar('a')
            b = exportar('b',treino=True)
            self.assertEqual(a.parent,self.destino.parent/'.quantum-mlt')
            self.assertEqual(a.parent,b.parent)
            self.assertEqual((a.suffix,b.suffix),('.json','.jsonl'))
            self.assertEqual(a.read_text(),'a')

    def test_sessao(self):
        r = turno()
        self.lab.gravando = True
        self.lab.registrar(r)
        r.update(avaliacao='Incorreta',correcao='É uma estrela')
        self.lab.registrar(r,True)
        self.lab.parar()
        self.lab.registrar(turno())
        outra = Diario(self.destino)
        self.addCleanup(outra.db.close)
        self.assertEqual([x[2] for x in outra.listar()],[r])
        self.assertFalse(outra.exemplos('treino'))
        outra.excluir(outra.listar()[0][0])
        self.assertFalse(self.d.listar())

    def test_recusa(self):
        for texto in ('minha senha','000 000 000','teste@exemplo','se\u200bnha'):
            r=turno(texto)
            r['avaliacao']='Parcial'
            with self.assertRaises(ValueError):
                self.d.guardar(r)
            with self.assertRaises(ValueError):
                registro([r])
            with self.assertRaises(ValueError):
                self.d.aprovar(texto,20,'treino',[20])

    def test_separacao(self):
        self.d.guardar(turno())
        with self.assertRaises(ValueError):
            self.d.aprovar('O que e o sol!',20,'prova',[20])
        self.d.aprovar('Uma pergunta inédita',20,'prova',[20])
        with self.assertRaises(ValueError):
            self.d.aprovar('uma pergunta inedita?',20,'treino',[20])
        self.d.aprovar('Outro caso',21,'treino',[21])
        self.assertEqual(json.loads(self.d.exportar_treino()),
                         dict(pergunta='Outro caso',linha=21,unidade='M01.U01'))

    def test_retirada_outra_janela(self):
        self.d.aprovar('A Terra gira',20,'treino',[20])
        self.lab.extra = Classificador(self.d.exemplos('treino'))
        outra = Diario(self.destino)
        outra.retirar('A Terra gira')
        outra.db.close()
        self.lab.sugerir('A Terra gira')
        self.assertIsNone(self.lab.extra)

    def test_empate(self):
        c = Classificador([('Sol aparente',1),('Sol real',2)])
        self.assertIsNone(c.prever('Sol'))
        self.assertIsNone(c.prever('Lua'))
        self.assertEqual(c.prever('Sol aparente aqui'),1)

    def test_catalogo(self):
        for nome in ARQUIVOS:
            self.assertTrue(recurso(nome))
        with patch.object(Path,'read_bytes',return_value=b'alterado'),self.assertRaises(ValueError):
            recurso('aula.json')
        with self.assertRaises(ValueError):
            recurso('../fora.json')

    def test_copias_somente_leitura(self):
        for v in range(131,135):
            original=(RAIZ/f'teia/teia{v}0.py').read_text(encoding='utf-8')
            if v==131:
                original=original[:original.index('    # --- guardar e abrir ---')]+original[original.index('    @classmethod\n    def abrir'):]
            self.assertEqual((RAIZ/f'mlt/leitor{v}0.py').read_text(encoding='utf-8'),
                             original.replace('from teia13','from .leitor13'))

    def test_auditoria_mlt(self):
        import auditoria_codigo as a
        self.assertTrue(a._no_escopo_r4('mlt/novo.py'))
        self.assertTrue(a._achados_r4_do_arquivo('mlt/memoria_mlt.py',
                                                 'import sqlite3\nsqlite3.connect("fora")'))
        self.assertTrue(a._achados_r4_do_arquivo('mlt/novo.py',"open('arquivo', 'w')"))
        self.assertTrue(a._achados_r4_do_arquivo('mlt/memoria_mlt.py',"open('arquivo', 'w')"))

    def test_caderno(self):
        linhas=(RAIZ/'universidade/fonte/caderno/m01.md').read_text(encoding='utf-8').splitlines()
        itens=json.loads(recurso('aula.json'))
        self.assertEqual(len(itens),30)
        for _,texto,n in itens:
            self.assertIn(texto,linhas[n-1].replace('**','').replace(' | ','. '))

    def test_versao_da_distribuicao(self):
        from mlt.catalogo import cabecalho, VERSAO_MLT
        r = turno()
        r['avaliacao'] = 'Parcial'
        self.assertIn('MLT '+VERSAO_MLT, cabecalho(133))
        self.assertIn('motor v134', cabecalho(134))
        self.assertEqual(json.loads(registro([r]))['registros'][0]['versao_mlt'], VERSAO_MLT)

    def test_dois_motores(self):
        motor=Mock()
        motor.b.textos=[(20,'Uma frase.')]
        motor.b.titulos=['Teste']
        motor.responder.return_value=None
        motor.b.responder.return_value=(0,0,20,.9)
        self.assertFalse(consultar(motor,'Teste')['trechos'])
        self.assertEqual(consultar(motor,'Teste',True)['modelo'],'MLT v133')


@unittest.skipUnless(t30.tela_disponivel(), 'sem tela ou sem Tk utilizável')
class Janela(TestCase):
    def test_mesmo_campo_sem_comandos(self):
        def roteiro(w,esperar,registro):
            def iniciar():
                enter = w.campo.bind('<Return>')
                w.campo.insert(0,'rascunho')
                w.mlt.invoke()
                self.assertIsNone(w.estudo())
                w.campo.delete(0,'end')
                w.mlt.invoke()
                estudo=w.estudo()
                self.assertIs(estudo.campo,w.campo)
                self.assertEqual(enter,w.campo.bind('<Return>'))
                self.assertFalse(estudo.lab.gravando)
                self.assertTrue(all(str(m['state'])=='disabled' for m in w.menus))
                self.assertEqual(str(w.ver_tela['state']),'disabled')
                w.campo.insert(0,'criar nota teste')
                w.enviar.invoke()
                self.assertEqual(estudo.itens[0]['pergunta'],'criar nota teste')
                self.assertNotIn('criar nota teste',w.tela.get('1.0','end'))
                with patch.object(estudo,'confirmar',return_value=True):
                    w.mlt.invoke()
                self.assertIsNone(w.estudo())
                self.assertFalse(w.campo.get())
                self.assertEqual(enter,w.campo.bind('<Return>'))
                w.campo.insert(0,'oi')
                w.enviar.invoke()
                esperar(lambda:'eco: oi' in w.tela.get('1.0','end'),w.pedir_fechar)
            esperar(lambda:str(w.mlt['state'])=='normal', iniciar)
        with patch('mlt.interface.montar') as montar:
            montar.return_value.b.titulos=['Terra']
            montar.return_value.b.textos=[(20,'A Terra gira.')]
            montar.return_value.responder.return_value=None
            t30.TestJanelaTkDeVerdade().rodar(roteiro)
            montar.return_value.responder.assert_called_once_with('criar nota teste')

    def test_enter_e_inatividade(self):
        from types import SimpleNamespace
        def roteiro(w,esperar,registro):
            def iniciar():
                w.mlt.invoke()
                w.campo.focus_force()
                w.raiz.update()
                w.campo.insert(0,'sair')
                w.campo.event_generate('<Return>')
                self.assertEqual(w.estudo().itens[-1]['pergunta'],'sair')
                w.estudo().ler()
                base=w.estudo().base
                w.estado.update(sempre=True,atividade_mlt=-3601)
                with patch('janela.Controlador.parado_ha_muito',return_value=True):
                    w.ao_voltar(SimpleNamespace(widget=w.raiz))
                self.assertFalse(base.winfo_exists())
                self.assertIsNone(w.estudo())
                w.estado['sempre']=False
                w.pedir_fechar()
            esperar(lambda:str(w.mlt['state'])=='normal',iniciar)
        with patch('mlt.interface.montar') as m:
            m.return_value.responder.return_value=None
            t30.TestJanelaTkDeVerdade().rodar(roteiro)

    def test_bloqueio_durante_aprovacao_ou_captura(self):
        def roteiro(w,esperar,registro):
            def iniciar():
                w.estado['aprovacao']=object()
                w.mlt.invoke()
                self.assertIsNone(w.estudo())
                w.estado['aprovacao']=None
                w.ver_tela.config(state='disabled')
                w.mlt.invoke()
                self.assertIsNone(w.estudo())
                w.pedir_fechar()
            esperar(lambda:str(w.mlt['state'])=='normal',iniciar)
        with patch('mlt.interface.montar') as m:
            t30.TestJanelaTkDeVerdade().rodar(roteiro)
            m.assert_not_called()

    def test_falha_de_carga_sem_envio(self):
        def roteiro(w,esperar,registro):
            def iniciar():
                w.mlt.invoke()
                self.assertIsNone(w.estudo())
                self.assertIn('indisponível',w.rotulo['text'])
                self.assertEqual(w.campo.get(),'')
                w.pedir_fechar()
            esperar(lambda:str(w.mlt['state'])=='normal',iniciar)
        with patch('mlt.interface.montar',side_effect=ValueError()):
            t30.TestJanelaTkDeVerdade().rodar(roteiro)


if __name__=='__main__':
    main()
