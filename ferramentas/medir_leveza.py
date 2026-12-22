"""Linha de base de leveza: tempo de abertura, RAM e tamanho em disco (Plano Mestre v6, seção 6).

Ferramenta de DESENVOLVIMENTO, rodada à mão; o QUANTUM não a chama. Só mostra na tela: não grava nada.
Não usa modelo, rede nem o guardião aberto, e não lê `dados/`, `biblioteca/` nem `notas/`: o núcleo é aberto
com a memória vazia. Por isso o número é repetível e não depende de quanto o Flavio já conversou.

Cada medida precisa de um processo novo (o segundo `import` no mesmo processo já sai pronto). Como o projeto
não usa `subprocess`, quem repete é o terminal. No PC, na pasta do QUANTUM (PowerShell, uma linha só):

  1..20 | % { foreach ($c in 'vazio','nucleo','janela','guardiao') { .venv\\Scripts\\python.exe ferramentas\\medir_leveza.py $c } } | .venv\\Scripts\\python.exe ferramentas\\medir_leveza.py resumo

Tamanho em disco:  .venv\\Scripts\\python.exe ferramentas\\medir_leveza.py tamanho

Cenários: `vazio` (só o Python, para descontar), `nucleo` (o que `python main.py` carrega até poder conversar),
`janela` (o núcleo mais o Tk, com uma janela escondida) e `guardiao` (o que o guardião carrega, sem abrir o canal).

Fica de fora, porque muda com o PC: a consulta ao Ollama, a conexão com o guardião, o histórico salvo, o desenho
da janela de verdade e o pequeno processo que o `python.exe` do `.venv` deixa aberto no Windows.
"""

import contextlib
import io
import json
import math
import os
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CENARIOS = ("vazio", "nucleo", "janela", "guardiao")
META_RAM_MIB = 1024  # Plano Mestre v6, seção 6: núcleo até 1 GB no PC de 8 GB.
MINIMO_DE_RODADAS = 20  # com menos que isso, o p95 é só o pior valor.
MIB = 1024 * 1024
_EVENTOS_DE_REDE = frozenset({"socket.connect", "socket.getaddrinfo", "socket.gethostbyname", "socket.sendto"})

# Lista fechada do que o `tamanho` soma. As pastas pessoais nunca são listadas.
GRUPOS_DE_TAMANHO = (
    ("Código do QUANTUM", (("", "*.py"), ("guardiao", "*.py"))),
    ("App (universidade/)", (("universidade", None),)),
    ("Ponte (ponte/)", (("ponte", None),)),
    ("TEIA (teia/)", (("teia", None),)),
    ("Testes", (("tests", None), ("tests_externos", None))),
    ("Documentação", (("", "*.md"), ("docs", None), ("referencias", None))),
    ("Histórico do Git (.git/)", ((".git", None),)),
)
PASTAS_IGNORADAS = frozenset({"__pycache__", "node_modules"})


# --- uma rodada (um processo) ---------------------------------------------------

def _recusar_rede(evento, _argumentos):
    if evento in _EVENTOS_DE_REDE:
        raise ConnectionRefusedError("medir_leveza: a rede fica desligada durante a medição")


class _CanalMudo:
    def escrever(self, *_args, **_kwargs):
        pass

    def perguntar(self, _pergunta=""):
        raise EOFError


def abrir_nucleo_vazio():
    """Abre o `Nucleo` de verdade, sem dados pessoais, sem guardião e sem criar pasta. Devolve o núcleo."""
    import caminhos_dados
    import main
    import porta_guardiao

    # Pasta que não existe: memória e fatos abrem vazios, e nada em `dados/` é lido.
    sem_dados = str(RAIZ / "ferramentas" / "sem_dados_na_medicao")
    antes = (caminhos_dados.pasta_raiz, main.garantir_pasta, porta_guardiao.PortaGuardiao.conectar)
    caminhos_dados.pasta_raiz = lambda: sem_dados
    main.garantir_pasta = lambda _caminho: None
    # Sem conexão, a porta recusa tudo que pede aprovação: a medição não aprova nem executa nada.
    porta_guardiao.PortaGuardiao.conectar = lambda *_args, **_kwargs: False
    try:
        return main.Nucleo(_CanalMudo())
    finally:
        caminhos_dados.pasta_raiz, main.garantir_pasta, porta_guardiao.PortaGuardiao.conectar = antes


def _carregar(cenario):
    """Faz o trabalho do cenário e devolve os objetos, para continuarem na RAM até a leitura."""
    if cenario == "vazio":
        return None
    if cenario == "guardiao":
        import iniciar_guardiao
        return iniciar_guardiao.catalogo()
    if cenario == "nucleo":
        return abrir_nucleo_vazio()
    import tkinter
    import janela
    raiz = tkinter.Tk()
    raiz.withdraw()
    tkinter.Text(raiz).pack()
    raiz.update_idletasks()
    return janela, raiz, abrir_nucleo_vazio()


def _idade_do_processo(psutil, agora, agora_desde_o_boot):
    """Segundos desde que o processo nasceu (inclui o Python ligar)."""
    if agora_desde_o_boot is not None:
        # No Linux o psutil arredonda a hora do boot para 1 s; o núcleo dá o valor com 10 ms.
        with open("/proc/self/stat", encoding="utf-8") as arquivo:
            campos = arquivo.read().rpartition(")")[2].split()
        return agora_desde_o_boot - int(campos[19]) / os.sysconf("SC_CLK_TCK")
    return agora - psutil.Process().create_time()


def _pico_de_ram(memoria):
    pico = getattr(memoria, "peak_wset", None)  # Windows
    if pico is not None:
        return pico
    with open("/proc/self/status", encoding="utf-8") as arquivo:
        for linha in arquivo:
            if linha.startswith("VmHWM:"):
                return int(linha.split()[1]) * 1024
    raise OSError("sem pico de RAM neste sistema")


def medir_uma_vez(cenario):
    sys.path.insert(0, str(RAIZ))
    sys.addaudithook(_recusar_rede)
    inicio = time.perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):
        carregado = _carregar(cenario)
    trabalho = time.perf_counter() - inicio
    agora = time.time()
    desde_o_boot = time.clock_gettime(time.CLOCK_BOOTTIME) if sys.platform == "linux" else None
    modulos = len(sys.modules)
    import psutil  # só depois do cronômetro, para não entrar no tempo
    memoria = psutil.Process().memory_info()
    medida = {
        "cenario": cenario,
        "abertura_ms": round(_idade_do_processo(psutil, agora, desde_o_boot) * 1000, 1),
        "trabalho_ms": round(trabalho * 1000, 1),
        "ram_mib": round(memoria.rss / MIB, 1),
        "pico_mib": round(_pico_de_ram(memoria) / MIB, 1),
        "modulos": modulos,
    }
    del carregado
    return medida


# --- resumo das rodadas ---------------------------------------------------------

def percentil(valores, p):
    """Percentil pelo posto mais próximo: sempre um valor que foi medido de verdade."""
    ordenados = sorted(valores)
    return ordenados[max(1, math.ceil(len(ordenados) * p / 100)) - 1]


def ler_medidas(linhas):
    """Lê as linhas JSON das rodadas. Linha estranha é erro: medida perdida não passa em silêncio."""
    medidas = []
    for linha in linhas:
        linha = linha.strip().lstrip("\ufeff")
        if not linha:
            continue
        try:
            medida = json.loads(linha)
            if medida["cenario"] not in CENARIOS:
                raise ValueError(medida["cenario"])
            for campo in ("abertura_ms", "trabalho_ms", "ram_mib", "pico_mib", "modulos"):
                float(medida[campo])
        except (ValueError, KeyError, TypeError) as erro:
            raise ValueError(f"linha que não é uma medida: {linha[:80]}") from erro
        medidas.append(medida)
    return medidas


def _n(valor, casas=0):
    return f"{valor:.{casas}f}".replace(".", ",")


def resumir(medidas):
    linhas = [
        f"{'cenário':<10}{'rodadas':>8}{'abertura p50':>14}{'p95':>9}{'1ª':>9}"
        f"{'RAM p50':>10}{'pico máx.':>11}{'módulos':>9}",
    ]
    poucas = False
    for cenario in CENARIOS:
        grupo = [m for m in medidas if m["cenario"] == cenario]
        if not grupo:
            linhas.append(f"{cenario:<10}{'não medido':>8}")
            continue
        poucas = poucas or len(grupo) < MINIMO_DE_RODADAS
        tempos = [m["abertura_ms"] for m in grupo]
        linhas.append(
            f"{cenario:<10}{len(grupo):>8}{_n(percentil(tempos, 50)) + ' ms':>14}"
            f"{_n(percentil(tempos, 95)) + ' ms':>9}{_n(tempos[0]) + ' ms':>9}"
            f"{_n(percentil([m['ram_mib'] for m in grupo], 50)) + ' MiB':>10}"
            f"{_n(max(m['pico_mib'] for m in grupo)) + ' MiB':>11}{max(m['modulos'] for m in grupo):>9}"
        )
    if poucas:
        linhas.append(f"Atenção: menos de {MINIMO_DE_RODADAS} rodadas em algum cenário; o p95 é pouco confiável.")
    maiores = {c: max((m["pico_mib"] for m in medidas if m["cenario"] == c), default=None) for c in CENARIOS}
    if maiores["janela"] is not None and maiores["guardiao"] is not None:
        soma = maiores["janela"] + maiores["guardiao"]
        linhas.append(
            f"Janela + guardião: {_n(soma)} MiB de pico, {_n(100 * soma / META_RAM_MIB)}% da meta de "
            f"{META_RAM_MIB} MiB (sem o Ollama e sem o histórico salvo)."
        )
    return linhas


def descrever_maquina():
    import platform
    import psutil
    memoria = psutil.virtual_memory()
    return (f"{platform.system()} {platform.release()}, Python {platform.python_version()}, "
            f"{psutil.cpu_count()} processadores lógicos, RAM {_n(memoria.total / 1024 ** 3, 1)} GiB "
            f"({_n(memoria.available / 1024 ** 3, 1)} GiB livres agora)")


# --- tamanho em disco -----------------------------------------------------------

def somar(pasta, padrao=None):
    """(bytes, arquivos) de uma pasta. Com `padrao`, só o primeiro nível. Atalhos não são seguidos."""
    if padrao is not None:
        arquivos = [a for a in pasta.glob(padrao) if a.is_file() and not a.is_symlink()]
        return sum(a.stat().st_size for a in arquivos), len(arquivos)
    total = quantos = 0
    for atual, subpastas, nomes in os.walk(pasta):
        subpastas[:] = [s for s in subpastas if s not in PASTAS_IGNORADAS]
        for nome in nomes:
            caminho = os.path.join(atual, nome)
            if not os.path.islink(caminho):
                total += os.stat(caminho).st_size
                quantos += 1
    return total, quantos


def tamanhos(raiz=RAIZ, bibliotecas=None):
    linhas = []
    for nome, partes in GRUPOS_DE_TAMANHO:
        somas = [somar(raiz / pasta, padrao) for pasta, padrao in partes]
        linhas.append((nome, sum(s[0] for s in somas), sum(s[1] for s in somas)))
    if bibliotecas is not None:
        linhas.append(("Bibliotecas do Python", *somar(bibliotecas)))
    return linhas


def principal(argumentos):
    sys.stdout.reconfigure(errors="replace")
    if len(argumentos) != 1 or argumentos[0] not in CENARIOS + ("resumo", "tamanho"):
        print(__doc__)
        return 2
    pedido = argumentos[0]
    if pedido == "resumo":
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
        try:
            medidas = ler_medidas(sys.stdin)
        except ValueError as erro:
            print(f"Não resumi: {erro}")
            return 1
        if not medidas:
            print("Nenhuma medida chegou. Veja o comando completo com: python ferramentas/medir_leveza.py")
            return 1
        print(descrever_maquina())
        print("\n".join(resumir(medidas)))
    elif pedido == "tamanho":
        import psutil
        for nome, tamanho, quantos in tamanhos(bibliotecas=Path(psutil.__file__).resolve().parent.parent):
            print(f"{nome:<28}{_n(tamanho / MIB, 1):>8} MiB {quantos:>6} arquivos")
    else:
        # Só ASCII: o PowerShell 5.1 estraga acentos entre um programa e outro.
        print(json.dumps(medir_uma_vez(pedido)))
    return 0


if __name__ == "__main__":
    raise SystemExit(principal(sys.argv[1:]))
