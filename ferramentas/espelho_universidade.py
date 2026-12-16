"""Espelho verificável da Universidade Pessoal (pacote U1, 12/12/2026).

A Universidade é desenvolvida em `universidade/` (repositório privado) e publicada no
repositório público `universidade-pessoal-app`. No privado, a pasta `dados/` do app se
chama `conteudo/`, porque o QUANTUM nunca lê pastas chamadas `dados` (regra de privacidade).

Este script só lê e grava arquivos. Não usa rede, nem subprocesso, nem executa código do app.
O `index.html` e o `sw.js` são GERADOS por `fonte/build_app.py`: depois de importar ou exportar,
rode o build (o CI faz isso) e confira com `git diff`.

Comandos:
  importar <pasta_publica> <commit> [--forcar]   copia o app público para universidade/ (com o renome)
  exportar <destino> <pasta_publica>  monta em <destino> a versão pública a partir de universidade/
  conferir [<pasta_publica>]          confere se universidade/ bate com o último espelho registrado
  pendentes                           declara as mudanças feitas no privado que ainda não foram publicadas
"""

import hashlib
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA_PRIVADA = RAIZ / "universidade"
REGISTRO = "ESPELHO.json"
VERSAO = 1

# Arquivos que existem só no público. Usam subprocesso (proibido no QUANTUM) e ficam lá.
SOMENTE_PUBLICO = ("fonte/build.py", "fonte/build_caderno.py")
# Arquivos gerados pelo build: entram só como ponto de partida e são refeitos dos dois lados.
GERADOS = ("index.html", "sw.js")
# Arquivos que existem só no privado e nunca são exportados.
SOMENTE_PRIVADO = (REGISTRO, "portatil.py")
# Partes de caminho nunca copiadas.
IGNORAR_PARTES = (".git", "node_modules", "__pycache__", "test-results")
EXTENSOES_TEXTO = (
    ".js", ".py", ".md", ".html", ".json", ".yml", ".yaml", ".css", ".txt", ".svg",
    ".webmanifest", ".gitignore",
)
# Troca de texto aplicada na importação (e desfeita na exportação). A ordem importa.
TROCAS = (("dados/", "conteudo/"), ("'dados'", "'conteudo'"))


class ErroEspelho(Exception):
    """Falha que impede o espelho de continuar (nada é gravado pela metade)."""


def _hash(dados):
    """SHA-256 que vale igual no Windows e no Linux: em texto (sem byte nulo), CRLF conta como LF.

    O Git no Windows entrega os arquivos de texto com CRLF; sem isto o espelho acusaria todo o app
    como "mudado no privado" numa cópia do Windows. Binários (imagens) têm byte nulo e ficam como estão.
    """
    if b"\0" not in dados:
        dados = dados.replace(b"\r\n", b"\n")
    return hashlib.sha256(dados).hexdigest()


def _eh_texto(caminho):
    nome = caminho.rsplit("/", 1)[-1]
    return nome.endswith(EXTENSOES_TEXTO) or nome in (".gitignore", ".nojekyll")


def _relativo_seguro(relativo, base=None):
    """Recusa caminho que possa sair da pasta ou tocar pastas pessoais do QUANTUM.

    Vale para todo caminho lido do ESPELHO.json ou listado numa pasta, antes de ler ou gravar.
    """
    if not isinstance(relativo, str) or not relativo or "\\" in relativo or ":" in relativo:
        raise ErroEspelho(f"caminho recusado: {relativo!r}")
    partes = relativo.split("/")
    if relativo.startswith("/") or any(p in ("", ".", "..") for p in partes):
        raise ErroEspelho(f"caminho recusado: {relativo!r}")
    for i, parte in enumerate(partes):
        dobrada = parte.casefold()
        if dobrada.startswith(".env"):
            raise ErroEspelho(f"caminho recusado: {relativo!r}")
        # `dados/` só é aceito como a pasta de conteúdo do app no lado público (primeiro nível).
        if dobrada.startswith(("biblioteca", "notas")) or (dobrada.startswith("dados") and i > 0):
            raise ErroEspelho(f"caminho recusado: {relativo!r}")
    if base is not None:
        raiz = Path(base).resolve()
        alvo = (raiz / relativo).resolve()
        if alvo != raiz and raiz not in alvo.parents:
            raise ErroEspelho(f"caminho recusado (sai da pasta): {relativo!r}")
    return relativo


def caminho_privado(caminho_publico):
    """dados/x -> conteudo/x; o resto fica igual."""
    if caminho_publico == "dados" or caminho_publico.startswith("dados/"):
        return "conteudo" + caminho_publico[len("dados"):]
    return caminho_publico


def caminho_publico(caminho_priv):
    if caminho_priv == "conteudo" or caminho_priv.startswith("conteudo/"):
        return "dados" + caminho_priv[len("conteudo"):]
    return caminho_priv


def _trocar(texto, ida=True):
    for antes, depois in TROCAS if ida else reversed(TROCAS):
        texto = texto.replace(antes, depois) if ida else texto.replace(depois, antes)
    return texto


def conteudo_privado(caminho, dados):
    """Converte o conteúdo público em privado. Recusa se a volta não der o original."""
    if not _eh_texto(caminho):
        return dados
    try:
        texto = dados.decode("utf-8")
    except UnicodeDecodeError as erro:
        raise ErroEspelho(f"{caminho}: não é UTF-8") from erro
    novo = _trocar(texto, ida=True)
    if _trocar(novo, ida=False) != texto:
        raise ErroEspelho(f"{caminho}: a troca de nomes não é reversível (o texto já usa 'conteudo/')")
    return novo.encode("utf-8")


def conteudo_publico(caminho, dados):
    """Converte o conteúdo privado em público. Recusa se a ida não devolver o privado."""
    if not _eh_texto(caminho):
        return dados
    texto = dados.decode("utf-8")
    publico = _trocar(texto, ida=False)
    if _trocar(publico, ida=True) != texto:
        raise ErroEspelho(f"{caminho}: o texto usa 'dados/' ou 'dados' de um jeito que a volta não preserva")
    return publico.encode("utf-8")


def listar(pasta):
    """Lista os arquivos (caminhos com '/'), sem .git, node_modules e __pycache__."""
    pasta = Path(pasta)
    saida = []
    for item in sorted(pasta.rglob("*")):
        relativo = item.relative_to(pasta).as_posix()
        if any(parte in IGNORAR_PARTES for parte in relativo.split("/")):
            continue
        if item.is_symlink():
            raise ErroEspelho(f"{relativo}: link simbólico não é aceito")
        if item.is_file():
            saida.append(_relativo_seguro(relativo))
    return saida


def ler_registro(pasta=PASTA_PRIVADA):
    """Lê o ESPELHO.json e confere todo caminho dele antes de devolver (um registro adulterado para)."""
    caminho = Path(pasta) / REGISTRO
    if not caminho.exists():
        raise ErroEspelho(f"falta {REGISTRO}: rode 'importar' primeiro")
    registro = json.loads(caminho.read_text(encoding="utf-8"))
    for campo in ("publico", "privado"):
        if not isinstance(registro.get(campo), dict):
            raise ErroEspelho(f"{REGISTRO}: campo '{campo}' inválido")
    for campo in ("gerados", "somente_publico", "pendentes"):
        if not isinstance(registro.get(campo, []), list):
            raise ErroEspelho(f"{REGISTRO}: campo '{campo}' inválido")
    for relativo in registro["privado"]:
        _relativo_seguro(relativo, pasta)
        if relativo.split("/")[0].casefold().startswith("dados"):
            raise ErroEspelho(f"caminho recusado no privado: {relativo!r}")
    for relativo in list(registro["publico"]) + registro.get("gerados", []) + registro.get("somente_publico", []):
        _relativo_seguro(relativo)
    for relativo in registro.get("pendentes", []):
        _relativo_seguro(relativo, pasta)
    if set(registro.get("gerados", [])) != set(GERADOS) or set(registro.get("somente_publico", [])) != set(SOMENTE_PUBLICO):
        raise ErroEspelho(f"{REGISTRO}: listas 'gerados'/'somente_publico' diferentes das fixas do script")
    return registro


def _gravar_registro(registro, pasta):
    texto = json.dumps(registro, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    (Path(pasta) / REGISTRO).write_text(texto, encoding="utf-8")


def importar(pasta_publica, commit, pasta_privada=PASTA_PRIVADA, forcar=False):
    """Copia o app público para o privado, aplicando o renome. Devolve o registro gravado.

    Recusa se houver mudança do privado ainda não publicada (ela seria perdida), salvo com forcar=True.
    """
    pasta_publica, pasta_privada = Path(pasta_publica), Path(pasta_privada)
    if (pasta_privada / REGISTRO).exists() and not forcar:
        pendentes = diferencas(pasta_privada)
        if pendentes:
            raise ErroEspelho(f"há {len(pendentes)} mudança(s) do privado não publicadas; publique antes ou use --forcar")
    arquivos = listar(pasta_publica)
    if "index.html" not in arquivos or "app/nucleo.js" not in arquivos:
        raise ErroEspelho("a pasta pública não parece o app da Universidade")
    if any(a == "conteudo" or a.startswith("conteudo/") for a in arquivos):
        raise ErroEspelho("o público já tem uma pasta 'conteudo/': o renome deixaria de ser reversível")
    publico, privado, convertidos = {}, {}, {}
    for relativo in arquivos:
        bruto = (pasta_publica / relativo).read_bytes()
        publico[relativo] = _hash(bruto)
        if relativo in SOMENTE_PUBLICO:
            continue
        destino = _relativo_seguro(caminho_privado(relativo), pasta_privada)
        convertidos[destino] = conteudo_privado(relativo, bruto)  # pode recusar antes de gravar
        if relativo not in GERADOS:  # os gerados entram só como ponto de partida do build
            privado[destino] = _hash(convertidos[destino])
    anterior = {}
    if (pasta_privada / REGISTRO).exists():
        anterior = ler_registro(pasta_privada).get("privado", {})
    for velho in anterior:
        if velho not in privado and (pasta_privada / velho).exists():
            (pasta_privada / velho).unlink()
    for destino, bruto in convertidos.items():
        alvo = pasta_privada / destino
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_bytes(bruto)
    registro = {
        "versao": VERSAO,
        "origem": {"repositorio": "flaaugustosilva-cell/universidade-pessoal-app", "commit": commit},
        "publico": publico,
        "privado": privado,
        "gerados": list(GERADOS),
        "somente_publico": list(SOMENTE_PUBLICO),
        "pendentes": [],
    }
    _gravar_registro(registro, pasta_privada)
    return registro


def diferencas(pasta_privada=PASTA_PRIVADA):
    """Arquivos do app que mudaram, sumiram ou surgiram no privado desde o último espelho."""
    pasta_privada = Path(pasta_privada)
    registro = ler_registro(pasta_privada)
    mudou = []
    for relativo, esperado in sorted(registro["privado"].items()):
        alvo = pasta_privada / relativo
        if not alvo.exists():
            mudou.append(relativo)
        elif _hash(alvo.read_bytes()) != esperado:
            mudou.append(relativo)
    conhecidos = set(registro["privado"]) | set(GERADOS) | set(SOMENTE_PRIVADO)
    mudou.extend(r for r in listar(pasta_privada) if r not in conhecidos)
    return sorted(mudou)


def conferir(pasta_privada=PASTA_PRIVADA, pasta_publica=None):
    """Devolve a lista de problemas (vazia = tudo certo)."""
    registro = ler_registro(pasta_privada)
    problemas = []
    if registro.get("versao") != VERSAO:
        problemas.append(f"versão do {REGISTRO} desconhecida")
    declarados = set(registro.get("pendentes", []))
    for relativo in diferencas(pasta_privada):
        if relativo not in declarados:
            problemas.append(f"{relativo}: mudou no privado e não está em 'pendentes' (rode 'pendentes')")
    if pasta_publica is not None:
        atuais = {r: _hash((Path(pasta_publica) / r).read_bytes()) for r in listar(pasta_publica)}
        for relativo in sorted(set(atuais) | set(registro["publico"])):
            if atuais.get(relativo) != registro["publico"].get(relativo):
                problemas.append(f"{relativo}: o público mudou fora do espelho (reimporte ou investigue)")
    return problemas


def declarar_pendentes(pasta_privada=PASTA_PRIVADA):
    registro = ler_registro(pasta_privada)
    registro["pendentes"] = diferencas(pasta_privada)
    _gravar_registro(registro, pasta_privada)
    return registro["pendentes"]


def exportar(destino, pasta_publica, pasta_privada=PASTA_PRIVADA):
    """Monta a versão pública. Os gerados (index.html, sw.js) precisam do build depois."""
    destino, pasta_privada = Path(destino), Path(pasta_privada)
    if destino.exists() and any(destino.iterdir()):
        raise ErroEspelho("o destino precisa estar vazio")
    registro = ler_registro(pasta_privada)
    novos = set(registro.get("pendentes", [])) - set(GERADOS) - set(SOMENTE_PRIVADO)
    for relativo in sorted(set(registro["privado"]) | novos):
        origem = pasta_privada / relativo
        if not origem.exists():
            continue  # apagado no privado: a exportação também não leva
        alvo = destino / _relativo_seguro(caminho_publico(relativo), destino)
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_bytes(conteudo_publico(relativo, origem.read_bytes()))
    for relativo in list(registro["somente_publico"]) + list(registro["gerados"]):
        origem = Path(pasta_publica) / relativo
        if origem.exists():
            alvo = destino / relativo
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_bytes(origem.read_bytes())
    return listar(destino)


def main(argumentos):
    if not argumentos:
        print(__doc__)
        return 2
    comando, resto = argumentos[0], argumentos[1:]
    try:
        if comando == "importar" and len(resto) in (2, 3) and resto[2:] in ([], ["--forcar"]):
            registro = importar(resto[0], resto[1], forcar=resto[2:] == ["--forcar"])
            print(f"Importados {len(registro['privado'])} arquivos do commit {resto[1]}.")
            print("Agora rode: python universidade/fonte/build_app.py")
            return 0
        if comando == "exportar" and len(resto) == 2:
            arquivos = exportar(resto[0], resto[1])
            print(f"Exportados {len(arquivos)} arquivos. Rode o build em {resto[0]} e o verificar_vazamento.")
            return 0
        if comando == "conferir" and len(resto) <= 1:
            problemas = conferir(pasta_publica=resto[0] if resto else None)
            for problema in problemas:
                print("PROBLEMA:", problema)
            pendentes = ler_registro().get("pendentes", [])
            print(f"Espelho: {len(problemas)} problema(s); {len(pendentes)} arquivo(s) aguardando publicação.")
            return 1 if problemas else 0
        if comando == "pendentes" and not resto:
            lista = declarar_pendentes()
            print(f"{len(lista)} arquivo(s) declarados como pendentes de publicação.")
            return 0
    except ErroEspelho as erro:
        print("ERRO:", erro)
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
