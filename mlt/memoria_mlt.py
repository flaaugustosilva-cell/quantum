"""Diário privado do laboratório. Abertura explícita, sem conexão externa."""
import json
from pathlib import Path
import re
import sqlite3
import os
import stat
import unicodedata
from collections import Counter

LIMITE = 2000
SENSIVEL = re.compile(
    r'@|://|www\.|[\\/]|(?:\d[\s().+-]*){6}|[a-z0-9_-]{28}|'
    r'\b(?:senha|password|token|chave|secret|cpf|rg|pix|cartao|telefone|email|'
    r'endereco|diagnostico|saude|banco|cep|passaporte|meu nome|moro em)\b', re.I)


def normal(texto):
    texto = unicodedata.normalize('NFKD', texto.casefold())
    return ''.join(c for c in texto if unicodedata.category(c) not in ('Mn', 'Cf'))


def chave(texto):
    return ' '.join(re.findall(r'\w+', normal(texto)))


def validar(texto):
    if not chave(texto) or len(texto) > 500 or SENSIVEL.search(normal(texto)):
        raise ValueError('Registro recusado. Use uma frase curta sem dados pessoais ou segredos.')


def _pasta_privada():
    pasta = Path.home() / '.quantum-mlt'
    if pasta.is_symlink() or getattr(pasta, 'is_junction', lambda: False)():
        raise ValueError('A pasta não pode ser um atalho.')
    pasta.mkdir(mode=0o700, exist_ok=True)
    info = pasta.lstat()
    if getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError('Pasta redirecionada. Escolha um perfil local.')
    if os.name=='posix' and (info.st_uid!=os.getuid() or info.st_mode & 0o077):
        raise ValueError('A pasta do diário deve ser privada e pertencer ao seu usuário.')
    return pasta


def exportar(texto, treino=False):
    from uuid import uuid4
    tipo, extensao = ('treino', 'jsonl') if treino else ('avaliacoes', 'json')
    caminho = _pasta_privada() / f'{tipo}-{uuid4().hex}.{extensao}'
    with caminho.open('x', encoding='utf-8') as arquivo:
        arquivo.write(texto)
    return caminho


def abrir():
    destino = _pasta_privada() / 'estudo.sqlite3'
    if destino.is_symlink():
        raise ValueError('O arquivo não pode ser um atalho.')
    if destino.exists():
        arquivo = destino.lstat()
        if (not stat.S_ISREG(arquivo.st_mode) or arquivo.st_nlink!=1 or
                getattr(arquivo,'st_file_attributes',0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise ValueError('O diário deve ser um arquivo regular sem vínculos.')
    return Diario(destino)


def _conectar(destino):
    return sqlite3.connect(destino, timeout=2)


class Diario:
    def __init__(self, destino):
        self.db = _conectar(destino)
        self.db.execute('PRAGMA trusted_schema=OFF')
        self.db.execute('PRAGMA secure_delete=ON')
        with self.db:
            self.db.execute("""CREATE TABLE IF NOT EXISTS historico(
                id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT DEFAULT CURRENT_TIMESTAMP,
                pergunta TEXT, turno TEXT)""")
            self.db.execute("""CREATE TABLE IF NOT EXISTS exemplos(
                chave TEXT PRIMARY KEY, pergunta TEXT, linha INTEGER,
                uso TEXT CHECK(uso IN ('treino','prova')))""")

    def guardar(self, r):
        validar(r['pergunta'])
        if r['correcao']:
            validar(r['correcao'])
        texto = json.dumps(r, ensure_ascii=False)
        with self.db:
            cursor = self.db.execute(
                'INSERT INTO historico(pergunta,turno) SELECT ?,? WHERE (SELECT count(*) FROM historico) < ?',
                (chave(r['pergunta']), texto, LIMITE))
            if not cursor.rowcount:
                raise ValueError('Histórico cheio. A coleta foi interrompida.')
            return cursor.lastrowid

    def anotar(self, numero, nota, correcao):
        if correcao:
            validar(correcao)
        with self.db:
            linha = self.db.execute('SELECT turno FROM historico WHERE id=?', (numero,)).fetchone()
            if not linha:
                raise ValueError('Registro indisponível.')
            r = json.loads(linha[0])
            r.update(avaliacao=nota, correcao=correcao)
            self.db.execute('UPDATE historico SET turno=? WHERE id=?', (json.dumps(r), numero))

    def listar(self):
        return [(i, data, json.loads(turno)) for i, data, turno in self.db.execute(
            'SELECT id,data,turno FROM historico ORDER BY id DESC')]

    def aprovar(self, pergunta, linha, uso, linhas):
        validar(pergunta)
        if linha not in linhas or uso not in ('treino','prova'):
            raise ValueError('Selecione um trecho da aula e a finalidade.')
        with self.db:
            if uso=='prova' and self.db.execute('SELECT 1 FROM historico WHERE pergunta=?',
                                                 (chave(pergunta),)).fetchone():
                raise ValueError('Reserve uma pergunta inédita, fora do histórico.')
            if self.db.execute('SELECT count(*) FROM exemplos').fetchone()[0] >= LIMITE:
                raise ValueError('Limite de exemplos atingido.')
            try:
                self.db.execute('INSERT INTO exemplos VALUES(?,?,?,?)',
                                (chave(pergunta), pergunta, linha, uso))
            except sqlite3.IntegrityError as erro:
                raise ValueError('Pergunta já reservada. Confira os exemplos existentes.') from erro

    def exemplos(self, uso):
        return self.db.execute('SELECT pergunta,linha FROM exemplos WHERE uso=? ORDER BY chave',
                               (uso,)).fetchall()

    def retirar(self, pergunta):
        with self.db:
            self.db.execute('DELETE FROM exemplos WHERE chave=?', (chave(pergunta),))

    def excluir(self, numero):
        with self.db:
            self.db.execute('DELETE FROM historico WHERE id=?', (numero,))

    def exportar_treino(self):
        itens = self.exemplos('treino')
        if not itens:
            raise ValueError('Nenhum exemplo aprovado para treino.')
        return ''.join(json.dumps(dict(pergunta=q, linha=n, unidade='M01.U01'),
                                  ensure_ascii=False)+'\n' for q,n in itens)


class Classificador:
    """Vizinho mais próximo por palavras. Sem acesso à prova ou ao histórico."""
    def __init__(self, treino):
        self.origem = tuple(treino)
        self.amostras = [(set(chave(q).split()), n) for q,n in treino]

    def prever(self, pergunta):
        termos = set(chave(pergunta).split())
        pontos = Counter()
        for exemplo, linha in self.amostras:
            comuns = termos & exemplo
            if comuns:
                pontos[linha] = max(pontos[linha], len(comuns)/len(termos | exemplo))
        melhores = pontos.most_common(2)
        if not melhores or melhores[0][1] < .5:
            return None
        if len(melhores)==2 and melhores[0][1]==melhores[1][1]:
            return None
        return melhores[0][0]
