"""Testes isolados, com consultas simuladas, sem serviço ou dados pessoais."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch, Mock
from zipfile import ZipFile
from io import BytesIO
from types import SimpleNamespace

TEIA = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TEIA))
from chat import consultar, registro
from catalogo import verificar, recurso
from memoria_mlt import Classificador, Diario
from laboratorio import Laboratorio
from pacote_mlt import montar_pacote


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
        verificar()
        with patch('catalogo.recurso',return_value=b'alterado'),self.assertRaises(ValueError):
            verificar()
        with ZipFile(BytesIO(montar_pacote())) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()),14)

    def test_caderno(self):
        linhas=(TEIA.parent/'universidade/fonte/caderno/m01.md').read_text(encoding='utf-8').splitlines()
        itens=json.loads(recurso('chat_mlt/aula.json'))
        self.assertEqual(len(itens),30)
        for _,texto,n in itens:
            self.assertIn(texto,linhas[n-1].replace('**','').replace(' | ','. '))

    def test_versao_da_distribuicao(self):
        from catalogo import cabecalho, VERSAO_MLT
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


if __name__=='__main__':
    main()
