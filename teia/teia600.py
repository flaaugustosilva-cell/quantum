"""Interface integrada v60. A API e o ciclo da v50 são herdados."""
import argparse
import json
import sys

from teia590 import Teia as Base


class Teia(Base):
    def pesquisar(self, pergunta, *, formato='detalhado'):
        """Consulta sob uma fotografia SQLite, com ativação esparsa sem estado."""
        if self.db.in_transaction:
            raise ValueError('Transação aberta')
        self.db.execute('BEGIN')
        try:
            grupos = self.interpretar_pergunta(pergunta)
            sementes = set()
            for grupo in grupos:
                for item in grupo:
                    msg = self._consultar_snapshot(item['pergunta'])
                    item['mensagem'] = msg
                    if msg['estado'] != 'ambíguo':
                        a, _, b, _ = msg['proposicao']
                        sementes.update((a, b))
            semantica = {
                'valor': max(min(i['mensagem']['valor'] for i in g) for g in grupos),
                'grupos': grupos,
                'hipotetica': any(i['interpretacao'] for g in grupos for i in g),
            }
            selecao = self._selecionar_snapshot(
                sorted(sementes), self._rodadas_experimentais, 1024, 8)
        finally:
            self.db.rollback()
        avaliacao = {'semantica': semantica}
        return {**avaliacao, 'resposta': self.comunicar(avaliacao, formato=formato),
                'diagnostico': self.autoavaliar(avaliacao), 'selecao': selecao}


def main():
    parser = argparse.ArgumentParser(description='QUANTUM Teia Cognitiva v60 experimental')
    parser.add_argument('banco', nargs='?', default=':memory:')
    parser.add_argument('--formato', choices=('breve', 'detalhado', 'estruturado'),
                        default='detalhado')
    args = parser.parse_args()
    t = Teia(args.banco)
    try:
        for linha in sys.stdin:
            texto = linha.strip()
            if texto == ':sair':
                break
            if not texto:
                continue
            try:
                if texto.startswith(':contextual '):
                    fonte, documento = texto[len(':contextual '):].split('|', 1)
                    r = t.aprender_texto_contextual(documento, fonte)
                elif texto.startswith(':pesquisa '):
                    r = t.pesquisar(texto[len(':pesquisa '):], formato=args.formato)
                else:
                    r = t.ciclo(texto)['resposta']
                print(r if isinstance(r, str) else json.dumps(r, ensure_ascii=False))
            except ValueError as exc:
                print(f'Não interpretado: {exc}')
    finally:
        t.close()


if __name__ == '__main__':
    main()
