import atexit
import os
import shutil
import tempfile

import caminhos_dados
import web_search
from tests import sentinela_dados

# Foto de dados/ tirada antes de qualquer teste rodar (só metadados).
FOTO_DADOS_INICIAL = sentinela_dados.fotografar()

# A suíte nunca grava o retorno bruto da Tavily em dados/ (o teste do próprio
# registro usa uma pasta temporária).
web_search.ARQUIVO_RETORNO_BRUTO = None

# Item 11b2 (A5): no programa de verdade, `dados/` fica na pasta do programa. Na suíte,
# cada teste usa a sua pasta temporária (troca a pasta atual), então a âncora aqui é a
# pasta atual. Se o teste roda na pasta do projeto (sem trocar de pasta), a âncora vai
# para uma pasta temporária da suíte: nenhum teste chega à pasta `dados/` de verdade. O
# teste da âncora de verdade (tests/test_item11b2_ligacao.py) devolve
# `caminhos_dados.pasta_do_programa` por um instante.
PASTA_RAIZ_DE_VERDADE = caminhos_dados.pasta_raiz  # guardada antes da troca (um teste a confere)
_PASTA_DO_PROJETO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PASTA_SEGURA = tempfile.mkdtemp(prefix="quantum_testes_")
atexit.register(shutil.rmtree, _PASTA_SEGURA, ignore_errors=True)


def _raiz_dos_testes():
    atual = os.getcwd()
    if os.path.normcase(os.path.realpath(atual)) == os.path.normcase(
        os.path.realpath(_PASTA_DO_PROJETO)
    ):
        return _PASTA_SEGURA
    return atual


caminhos_dados.pasta_raiz = _raiz_dos_testes
