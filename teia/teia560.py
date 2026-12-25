"""Resolução contextual conservadora para prosa portuguesa restrita."""
import re

from teia30 import normal
from teia240 import extrair_controlado
from teia550 import Teia as Base

_ARTIGOS = {'o': 'ele', 'a': 'ela', 'os': 'eles', 'as': 'elas',
            'um': 'ele', 'uma': 'ela', 'uns': 'eles', 'umas': 'elas'}
_PRONOME = re.compile(r'^(ele|ela|eles|elas) (.+)$')


class Teia(Base):
    def interpretar_texto(self, texto):
        if len(texto) > 16000:
            raise ValueError('Texto longo')
        if any(c in texto for c in '"“”«»'):
            return {'proposicoes': [], 'recusadas': [texto]}
        proposicoes, recusadas = [], []
        contexto = {}
        for trecho in re.split(r'[;\n]+|(?<=\.)\s+', texto):
            frase = normal(trecho).removesuffix('.')
            if not frase:
                continue
            frase = re.sub(r'^(?:porém|contudo|além disso), ', '', frase, count=1)
            referencia = None
            pronome = _PRONOME.fullmatch(frase)
            try:
                if pronome:
                    candidatos = [nome for nome, marcas in contexto.items()
                                  if not marcas or pronome[1] in marcas]
                    if len(candidatos) != 1 or not contexto[candidatos[0]]:
                        raise ValueError('Pronome sem referente inequívoco')
                    referencia = candidatos[0]
                    frase = f'{referencia} {pronome[2]}'
                p = extrair_controlado(frase)
            except ValueError:
                recusadas.append(trecho)
                contexto = {}
                continue
            a, _, b, _ = p
            mencoes = {a: set(), b: set()}
            if referencia is not None:
                mencoes[a].add(pronome[1])
            for artigo, nome in re.findall(r'\b(o|a|os|as|um|uma|uns|umas) ([^\W_]+)\b', frase):
                if nome in mencoes:
                    mencoes[nome].add(_ARTIGOS[artigo])
            contexto = mencoes
            proposicoes.append({'proposicao': p, 'trecho': trecho, 'referente': referencia})
        return {'proposicoes': proposicoes, 'recusadas': recusadas}

    def aprender_texto_contextual(self, texto, fonte):
        if not isinstance(fonte, str) or not fonte.strip() or len(fonte) > 256:
            raise ValueError('Fonte inválida')
        if self.db.in_transaction:
            raise ValueError('Transação aberta')
        r = self.interpretar_texto(texto)
        with self.db:
            self.db.executemany('INSERT OR IGNORE INTO alegacao VALUES (?,?,?,?,?)',
                                ((*item['proposicao'], fonte) for item in r['proposicoes']))
        return r
