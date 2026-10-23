import web_search
from tests import sentinela_dados

# Foto de dados/ tirada antes de qualquer teste rodar (só metadados).
FOTO_DADOS_INICIAL = sentinela_dados.fotografar()

# A suíte nunca grava o retorno bruto da Tavily em dados/ (o teste do próprio
# registro usa uma pasta temporária).
web_search.ARQUIVO_RETORNO_BRUTO = None
