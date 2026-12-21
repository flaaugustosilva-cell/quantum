import atexit
import os
import shutil
import sys
import tempfile

# Etapa 02, pacote 02.0: antes de importar qualquer módulo do QUANTUM, a suíte tira do
# ambiente deste processo as chaves de API, as configurações de serviço e o proxy. O
# resultado não depende mais do PC (ver tests/sentinela_ambiente.py).
from tests import sentinela_ambiente

sentinela_ambiente.instalar()

# P9 (02.3): no PC com o guardião isolado instalado (C:\QuantumExec), a suíte não usa a pasta dele (a conta do
# Flavio só lê ali): os testes continuam com a pasta do programa, como em qualquer outro PC.
os.environ["QUANTUM_SUITE_DE_TESTES"] = "1"

import caminhos_dados
import web_search
from tests import sentinela_dados
from tests import sentinela_rede

sentinela_rede.instalar()

# A10: com a saída redirecionada no PowerShell 5.1 (cp1252), os emojis que o programa
# imprime derrubavam centenas de testes com UnicodeEncodeError. Só nos testes, a saída
# passa a trocar o caractere que não cabe em vez de falhar. O programa não muda.
for _fluxo in (sys.stdout, sys.stderr):
    try:
        _fluxo.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass

# A rede local também fica bloqueada: status() do Ollama fazia uma sondagem ao
# abrir o Nucleo em muitos testes, mesmo quando as respostas estavam simuladas.
sentinela_rede.instalar()

# 02.2f (D8): o programa usa sempre a porta do guardião. Só aqui, na suíte, o núcleo volta a usar a
# PortaLocal (as respostas s/n vêm do canal falso de cada teste). Os testes da 02.2f desligam esta troca
# para provar que o main monta a PortaGuardiao. Nenhum arquivo fora de tests/ pode atribuir este nome.
import porta_acao as _porta_acao
import porta_guardiao as _porta_guardiao

_porta_guardiao.PORTA_DOS_TESTES = _porta_acao.PortaLocal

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


def abrir_nucleo(canal):
    """Abre o Nucleo com status simulado; os testes nunca consultam o Ollama."""
    from types import MethodType
    from unittest.mock import patch

    import ai_engine
    import main

    status_original = ai_engine.AIEngine.status

    def status_simulado(engine):
        if not engine.provedor_atual_eh_local():
            # Status de nuvem só consulta configuração/chaves; não abre rede.
            return status_original(engine)
        provedor = engine.obter_provedor()
        cliente_status = getattr(provedor, "cliente_status", None)
        if (
            type(cliente_status).__module__.startswith("tests.")
            or type(cliente_status).__module__ == "unittest.mock"
        ):
            # Falsos dos testes já implementam seu próprio status determinístico.
            return status_original(engine)
        modelo = getattr(provedor, "modelo", "gemma4:e2b")
        return {
            "ativo": False,
            "provedor": getattr(provedor, "nome", "Ollama local"),
            "modelo": modelo,
            "motivo": "Status local simulado nos testes; Ollama não consultado.",
            "pensamento": getattr(provedor, "pensar", False),
        }

    with patch.object(ai_engine.AIEngine, "status", new=status_simulado):
        nucleo = main.Nucleo(canal)
    if isinstance(nucleo.engine, ai_engine.AIEngine):
        nucleo.engine.status = MethodType(status_simulado, nucleo.engine)
    return nucleo


PERGUNTA_SN_DO_PORTAO = "Executar? (s/n): "


def entradas_aprovando_envios(entradas):
    """`side_effect` de `input` para testes do chat em modo nuvem (Etapa 02, 02.1).

    Desde o 02.1 o plano B e a verificação cruzada passam pelo portão e pedem `s/n` a
    cada envio. Nestes testes o Flavio aprova (`s`) SÓ esses envios (o `Executar?` de
    um plano B ou de uma verificação cruzada); toda outra pergunta, inclusive o s/n de
    pesquisa, wikipedia, cve etc., recebe as `entradas`, na ordem.
    """
    import envios_reserva

    restantes = iter(entradas)

    def responder(prompt=""):
        if prompt == PERGUNTA_SN_DO_PORTAO and envios_reserva.envio_em_proposta():
            return "s"
        return next(restantes)

    return responder


def porta_de_envios(engine, resposta="s", arquivo_auditoria=None):
    """Porta de ação de teste (02.1) só com o plano B e a verificação cruzada.

    Para chamar `main.verificar_resposta` / `main.responder_pelo_plano_b` direto: o
    portão pergunta e recebe `resposta` ("s" aprova). A auditoria vai para
    `arquivo_auditoria` (ou um arquivo temporário apagado no fim da suíte).
    Devolve (porta, envios).
    """
    import envios_reserva
    import porta_acao

    if arquivo_auditoria is None:
        arquivo_auditoria = os.path.join(tempfile.mkdtemp(dir=_PASTA_SEGURA), "auditoria.jsonl")
    envios = envios_reserva.EnviosReserva(engine)
    porta = porta_acao.PortaLocal(
        registro=envios.registro(),
        ler_terminal=lambda _prompt="": resposta,
        escrever=lambda *_a, **_k: None,
        arquivo_auditoria=arquivo_auditoria,
    )
    return porta, envios


class dentro_da_porta:
    """Context manager de teste (02.1): simula a execução APROVADA da ferramenta `nome`.

    Só para testes que chamam direto um executor do Núcleo (por exemplo
    `_executar_fonte_cientifica`), que fora da porta recusa com AcaoNaoAutorizada.
    """

    def __init__(self, nome):
        self.nome = nome
        self._marca = None

    def __enter__(self):
        import porta_acao
        self._marca = porta_acao._acao_em_curso.set(self.nome)
        return self

    def __exit__(self, *_):
        import porta_acao
        porta_acao._acao_em_curso.reset(self._marca)
        return False
