"""A TEIA responde, na conversa do QUANTUM, o que as aulas explicam: copia o trecho e diz a fonte.

Regras provadas aqui:
- definição, autor e pergunta de aula recebem o trecho certo; assunto fora das aulas e conversa comum, nada;
- sem resposta, com defeito ou com a pergunta repetida, a frase segue para o modelo como sempre;
- o módulo não grava, não usa rede e não importa nada além dos dados dele;
- `teia_aulas.py` está em dia com as aulas do App.
"""

import ast
import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import main
import teia_aulas
import teia_resposta
from tests import abrir_nucleo

RAIZ = Path(__file__).resolve().parent.parent

# Pergunta: título do trecho esperado.
RESPONDE = {
    'O que é ceticismo?': 'Ceticismo',
    'o que é um paradigma?': 'Paradigma',
    'o que são hipóteses?': 'Hipótese',
    'na aula, me explica a previsão': 'Previsão',
    'o que significa doxa?': 'Doxa',
    'define epistemologia pra mim': 'Epistemologia',
    'me fala sobre empirismo': 'Empirismo',
    'quem foi Popper?': 'Karl Popper',
    'Quem foi Tales de Mileto?': 'Tales de Mileto',
    'O que Aristóteles estudou?': 'Aristóteles',
    'Qual obra Thomas Kuhn escreveu?': 'Thomas Kuhn',
    'O que causa o movimento aparente do Sol?': 'Rotação',
    'Por que vemos o Sol "se mover" no céu?': 'Por que vemos o Sol "se mover" no céu?',
}
# Palavras que só começam como um termo da aula, e sobrenomes comuns.
PARECIDAS = (
    'paradoxo', 'realismo', 'hipoteca', 'uma revista', 'rota', 'verdura', 'verde', 'um castelo', 'platina', 'uma galinha', 'crente',
    'Haddad', 'Castro', 'Nunes', 'Silveira', 'Rodrigues', 'Law', 'evidente', 'um observatório', 'cientista', 'opinar',
    'casualidade', 'vidência', 'dualidade', 'provisão', 'notação', 'cotação', 'alusão', 'conformação', 'nacionalismo', 'plantão',
)
# O teste de 100 pedidos do Flavio (26/12/2026): os dois erros, os jeitos de perguntar que ela não entendia, e outros parecidos.
JEITOS = {
    'Na aula de ciência o que significa confirmação?': 'Confirmação',
    'Foi o Kuhn que propôs a falseabilidade?': 'Karl Popper',
    'Quem propôs a falseabilidade?': 'Karl Popper',
    'Teia, o que é empirismo?': 'Empirismo',
    'Me lembra quem era Platão.': 'Platão',
    'Realidade, como a aula define isso?': 'Realidade',
    'O que é o problema de Gettier?': 'Problema de Gettier',
    'Quem foi Galileu Galilei?': 'Galileu Galilei',
    'não entendi o que é paradigma': 'Paradigma',
    'tenho dúvida sobre correlação': 'Correlação',
    'bom dia teia, me fala do empirismo por favor': 'Empirismo',
    'na unidade 2, o que é crença?': 'Crença',
    'paradigma é o quê?': 'Paradigma',
    'o que são grupos de controle?': 'Grupo de controle',
    'Quais são os livros de Platão?': 'Platão',
    'quando nasceu Karl Popper?': 'Karl Popper',
    'Quero a definição de idealismo que tá no caderno.': 'Idealismo',
    'o que seria realismo filosófico': 'Realismo filosófico',
    'Agora sim, quero saber do paradigma de Kuhn.': 'Paradigma',
    'Qual era a ideia principal do Karl Popper na nossa aula?': 'Karl Popper',
    'E o Gettier, quem era ele?': 'Edmund Gettier',
    'De quem é o livro A Estrutura das Revoluções Científicas?': 'Thomas Kuhn',
    'quem escreveu o Teeteto?': 'Platão',
    'Qual é a obra do Popper que aparece no caderno?': 'Karl Popper',
    'qual o conceito de verdade?': 'Verdade',
    'O que são previsões?': 'Previsão',
    'o que são ilusões': 'Ilusão',
    # perguntas abertas (v134)
    'Qual a diferença entre observar e interpretar?': 'Observação e Interpretação',
    'Qual a diferença entre confirmar e refutar?': 'Confirmação e Refutação',
    'Qual a diferença entre percepção e interpretação? Dê um exemplo seu.': 'Qual a diferença entre percepção e interpretação? Dê um exemplo seu.',
    'Como chama aquela que parte da experiência e da observação?': 'Empirismo',
    'Quando eu mudo a explicação por causa de um dado novo, como chama isso?': 'Revisão',
    'Qual dessas correntes dá mais importância à razão?': 'Racionalismo',
    'Qual deles separava opinião de conhecimento?': 'Platão',
    'Me mostra no caderno onde fala das razões que sustentam uma crença.': 'Justificação',
    'o que é viés?': 'Viés',
    'me explica o que é metacognição': 'Metacognição',
    'na aula, o que é modelo?': 'Modelo',
    'Qual a diferença entre dedução e indução?': 'Dedução e Indução',
    # erros de ortografia
    'oq é ceticismo': 'Ceticismo',
    'o que é cetisismo?': 'Ceticismo',
    'oque e epstemologia': 'Epistemologia',
    'me explica o q é falsiabilidade': 'Falseabilidade',
    'quem foi poper?': 'Karl Popper',
}
CALADA = (
    'Correlação prova causalidade?', 'quem propôs o empirismo?', 'qual a diferença entre ceticismo e feijoada?', 'qual é a condição do tempo em lisboa', 'que dia de sol',
    'onde nasceu Popper?',
    'quantos anos tem Platão?', 'explica a conclusão', 'resume a observação', 'me fala a verdade', 'quero saber a verdade',
    'a verdade é que estou cansado', 'quem disse a verdade?', 'e o empirismo?', 'o que é vaidade?', 'o que é votação?', 'o que é precisão?',
    'A verdade é que não entendi', 'a verdade é que eu quero aprender', 'a verdade é que esqueci', 'Quem é você de verdade?',
    'o que é bom de verdade?', 'Entendi o empirismo, obrigado!', 'Qual foi a conclusão da aula?', 'Na verdade, queria um resumo da aula',
    'Na verdade, o que significa?', 'Não quero saber em hipótese alguma', 'Não entendi a hipótese', 'Fala Tales, tudo bem?',
    'Quando o Tales vem?', 'sabe quem é o Tales?', 'quem inventou a doxa?', 'quem criou o termo paradigma?', 'quem escreveu Ilusões?',
    'quem escreveu Natureza?', 'Como morreu Semmelweis?',
    'Meu amigo disse que o Sol gira em torno da Terra. Ele está certo?',
    'o que a ciência diz sobre a verdade?',
    'para quê?', 'o que é modelo de linguagem?', 'me explica esse modelo de carta', 'você muda de ideia?', 'quero saber do meu crédito',
    'me explica a teoria da relatividade', 'o que é variável em python?', 'atenção!', 'repete a pergunta', 'o que é redução?', 'o que é rotina?',
    'preciso controlar meus gastos', 'Qual é aproximadamente a velocidade da luz no vácuo?', 'que coisas não consegues fazer',
    'quem ganhou o sorteio?', 'Para que serve o grupo de controle?',
    'que verdade é essa?', 'quais são as evidências?', 'não quero saber de empirismo', 'entendi o que é paradigma',
    'já sei o que é empirismo', 'qual a conclusão?', 'preciso revisar a unidade 2', 'quem fez a revisão?',
    'fala com o Tales', 'quem escreveu O Senhor dos Anéis?', 'quem escreveu ciência?', 'Qual era a senha do Wi-Fi do Galileu?',
    'Ainda não, deixa a revisão pra depois.', 'O que vai cair na prova da unidade 8 amanhã?', 'Ceticismo quer dizer que eu tenho que duvidar de tudo?',
    'Falseável quer dizer que a teoria já é falsa?', 'Tem essa palavra no caderno?',
    'verdade', 'Verdade?', 'é verdade', 'Bom dia!', 'O que é a verdade para Nietzsche?', 'o que é realidade virtual?',
    'o que é ciência de dados?', 'o que é evidência de crime?', 'o que é fotossíntese?', 'qual a sua opinião?',
    'pode fazer a revisão do meu texto?', 'qual a previsão do tempo para amanhã em Brasília?',
    'minha hipótese é que o computador travou, o que faço?', 'crie uma variável controlada em python', 'quanto é 2+2?',
    'Aristóteles era casado?', None, '', '   ', '?', 42, 'o que é ceticismo? ' * 40,
)


class TestAulas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.aulas = teia_resposta.Aulas()

    def test_responde_com_o_trecho_da_aula(self):
        trechos = {(u, titulo, texto) for u, _, titulo, texto in teia_aulas.TRECHOS}
        titulos = {t[1] for t in trechos}
        for pergunta, titulo in (RESPONDE | JEITOS).items():
            achado = self.aulas.responder(pergunta)
            self.assertIsNotNone(achado, pergunta)
            self.assertEqual(achado['titulo'], titulo, pergunta)
            if ' e ' in achado['titulo'] and achado['titulo'] not in titulos:      # diferença: um termo por linha
                achados = [linha.split(': ', 1) for linha in achado['texto'].split('\n')]
                self.assertEqual(len(achados), 2)
                self.assertTrue(all(any(tuple(x) == t[1:] for t in trechos) for x in achados), pergunta)
            else:
                self.assertTrue((achado['unidade'], achado['titulo'], achado['texto']) in trechos, pergunta)

    def test_fica_calada(self):
        for pergunta in CALADA:
            self.assertIsNone(self.aulas.responder(pergunta), pergunta)

    def test_todo_termo_do_glossario_tem_resposta(self):
        for _, tipo, titulo, _ in teia_aulas.TRECHOS:
            if tipo == 'glossario' and '(' not in titulo and '/' not in titulo and '×' not in titulo and ',' not in titulo:
                so_na_aula = teia_resposta._nome(titulo) in teia_resposta.SO_NA_AULA
                if so_na_aula:       # "o que é interface?" quase sempre é outra coisa
                    self.assertIsNone(self.aulas.responder(f'O que é {titulo}?'), titulo)
                achado = self.aulas.responder(f'{"Na aula, o" if so_na_aula else "O"} que é {titulo}?')
                self.assertEqual(achado and achado['titulo'], titulo)

    def test_termos_das_oito_unidades(self):
        termos = json.loads((RAIZ / 'ferramentas' / 'termos-modulo1.json').read_text(encoding='utf-8'))['unidades']
        self.assertEqual(sorted(termos), [f'M01.U0{n}' for n in range(1, 9)])
        for unidade, lista in termos.items():
            for termo in lista:
                achado = self.aulas.responder(f'Na aula, o que é {termo}?')
                self.assertEqual(achado and teia_resposta._nome(achado['titulo'].split(' (')[0]), teia_resposta._nome(termo), unidade)

    def test_copia_dos_termos_em_dia_com_os_percursos(self):
        # Os percursos das unidades 2 a 8 ainda não estão neste ramo; quando entrarem, este teste passa a valer.
        termos = json.loads((RAIZ / 'ferramentas' / 'termos-modulo1.json').read_text(encoding='utf-8'))['unidades']
        for unidade, lista in termos.items():
            percurso = RAIZ / 'universidade' / 'conteudo' / 'percursos' / f'{unidade}.js'
            if unidade != 'M01.U01' and percurso.exists():
                texto = percurso.read_text(encoding='utf-8').replace('\\"', '"')
                self.assertTrue(all(x in texto for x in lista.values()), f'{unidade}: atualize ferramentas/termos-modulo1.json')

    def test_pergunta_seguida(self):
        for pergunta, titulo in {'e o empirismo?': 'Empirismo', 'E Platão?': 'Platão', 'e sobre a verdade?': 'Verdade', 'e agora?': None}.items():
            achado = self.aulas.responder(pergunta, seguida=True)
            self.assertEqual(achado and achado['titulo'], titulo, pergunta)

    def test_palavra_parecida_nao_e_o_termo(self):
        for palavra in PARECIDAS:
            for pergunta in (f'O que é {palavra}?', f'Quem foi {palavra}?', f'me explica {palavra}'):
                self.assertIsNone(self.aulas.responder(pergunta), pergunta)

    def test_so_abre_os_dados_na_primeira_pergunta(self):
        self.assertIsNone(teia_resposta.Aulas()._biblioteca)

    def test_modulo_nao_grava_nem_usa_rede(self):
        arvore = ast.parse(Path(teia_resposta.__file__).read_text(encoding='utf-8'))
        importados = {a.name for n in ast.walk(arvore) if isinstance(n, ast.Import) for a in n.names}
        importados |= {n.module for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom)}
        self.assertEqual(importados, {'collections', 'math', 're', 'unicodedata', 'teia_aulas', 'teia_pesos'})
        chamadas = {n.func.id for n in ast.walk(arvore) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
        self.assertNotIn('open', chamadas)

    def test_trechos_em_dia_com_as_aulas(self):
        conteudo = RAIZ / 'universidade' / 'conteudo'
        nomes = sorted((conteudo / 'unidades').glob('M??.U??.js')) + [
            conteudo / n for n in ('caderno.js', 'complementos.js', 'curriculo.js')] + [
            RAIZ / 'ferramentas' / 'termos-modulo1.json']
        soma = hashlib.sha256(b''.join(n.read_bytes().replace(b'\r\n', b'\n') for n in nomes)).hexdigest()
        self.assertEqual(teia_aulas.ORIGEM, soma, 'uma aula mudou: rode node ferramentas/gerar_aulas_teia.js')


class TestNucleo(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.pasta.name)
        os.makedirs(os.path.dirname(main.FACTS_FILE), exist_ok=True)
        with open(main.FACTS_FILE, 'w', encoding='utf-8') as arquivo:
            json.dump({'usuario': {'nome': 'Zenóbio Quimera'}, 'quantum': {'nome': 'QUANTUM'}}, arquivo)
        self.canal = main.CanalColetor()
        self.nucleo = abrir_nucleo(self.canal)
        self.modelo = MagicMock(return_value={'success': True, 'tool': 'model', 'answer': 'Resposta do modelo.', 'error': None})
        troca = patch.object(self.nucleo.orquestrador, 'executar', self.modelo)
        troca.start()
        self.addCleanup(troca.stop)

    def test_responde_sem_chamar_o_modelo_e_guarda_na_conversa(self):
        with patch.object(self.nucleo.memoria, 'adicionar') as adicionar:
            self.assertTrue(self.nucleo.processar('O que é ceticismo?'))
        self.modelo.assert_not_called()
        self.assertIn('TEIA: Corrente que questiona', self.canal.texto())
        self.assertIn('(Fonte: aula M01.U01, Ceticismo)', self.canal.texto())
        self.assertEqual([c.kwargs['producer'] for c in adicionar.call_args_list], ['usuario', 'teia'])

    def test_repetir_a_pergunta_chama_o_modelo(self):
        for vezes, texto in ((0, 'O que é ceticismo?'), (1, 'o que é  ceticismo?'), (1, 'O que é ceticismo?')):
            self.nucleo.processar(texto)
            self.assertEqual(self.modelo.call_count, vezes)

    def test_pergunta_seguida_so_vale_logo_depois_da_teia(self):
        self.nucleo.processar('O que é ceticismo?')
        self.nucleo.processar('e o empirismo?')
        self.modelo.assert_not_called()
        self.assertIn('Empirismo)', self.canal.texto())
        self.nucleo.processar('versao')
        self.nucleo.processar('e o racionalismo?')
        self.assertEqual(self.modelo.call_count, 1)

    def test_fora_das_aulas_segue_para_o_modelo(self):
        self.nucleo.processar('O que é fotossíntese?')
        self.modelo.assert_called_once()
        self.assertNotIn('TEIA:', self.canal.texto())

    def test_ctrl_c_volta_para_a_conversa(self):
        with patch.object(teia_resposta.Aulas, 'responder', side_effect=KeyboardInterrupt):
            self.assertTrue(self.nucleo.processar('O que é ceticismo?'))
        self.modelo.assert_not_called()

    def test_pedido_para_revelar_a_memoria_vai_para_a_recusa(self):
        with patch.object(self.nucleo.orquestrador, 'eh_pedido_para_revelar_memoria', return_value=True):
            self.nucleo.processar('O que é ceticismo?')
        self.assertNotIn('TEIA:', self.canal.texto())

    def test_defeito_nao_impede_a_conversa(self):
        with patch.object(teia_resposta.Aulas, 'responder', side_effect=RuntimeError('x')):
            self.assertTrue(self.nucleo.processar('O que é ceticismo?'))
        self.modelo.assert_called_once()


if __name__ == '__main__':
    unittest.main()
