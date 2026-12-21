"""Registro local e explícito de experiências do QUANTUM."""

import datetime
import json
import os
import re
import unicodedata

from caminhos_dados import caminho_dados, garantir_pasta, resolver_caminho
from limpeza_texto import limpar_linha


# T24b: fica em dados/. Se só existir o arquivo antigo na raiz, é ele que é
# usado (o main.py avisa); nada é movido nem apagado.
ARQUIVO_EXPERIENCIAS = caminho_dados("quantum_experiencias.jsonl")
MAX_TAMANHO_CAMPO = 2000
MAX_RESULTADOS_BUSCA = 10
ORIGENS = frozenset({
    "flavio", "sistema", "modelo_local", "modelo_nuvem", "externo",
})
EFICACIAS = frozenset({
    "resolveu", "parcial", "nao_resolveu", "nao_verificado",
})
VARIAVEIS_SEGREDAS = (
    "OLLAMA_API_KEY", "GROQ_API_KEY", "TAVILY_API_KEY",
)
_ATRIBUICAO_SEGREDO = re.compile(
    r"(?P<nome>[\w.-]*(?:key|token|senha|password|secret|chave)[\w.-]*)"
    r"(?P<separador>\s*[=:]\s*)(?P<valor>"
    r'"[^"]*"|\'[^\']*\'|[^\s,;]+)',
    re.IGNORECASE,
)
_PADROES_CHAVE = (
    re.compile(r"\bgsk_[A-Za-z0-9_-]+\b"),
    re.compile(r"\btvly-[A-Za-z0-9_-]+\b"),
    re.compile(r"\bsk-[A-Za-z0-9_-]+\b"),
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/-]+=*", re.IGNORECASE),
)


def mascarar_texto(texto):
    """Oculta segredos conhecidos e padrões comuns encontrados no texto."""
    seguro = str(texto)
    valores = sorted(
        (
            valor for nome in VARIAVEIS_SEGREDAS
            if (valor := os.environ.get(nome)) and len(valor) >= 8
        ),
        key=len,
        reverse=True,
    )
    for valor in valores:
        seguro = seguro.replace(valor, "***")
    for padrao in _PADROES_CHAVE:
        seguro = padrao.sub("***", seguro)
    return _ATRIBUICAO_SEGREDO.sub(
        lambda m: f"{m['nome']}{m['separador']}***", seguro
    )


def _normalizar(texto):
    texto = unicodedata.normalize("NFD", str(texto).casefold())
    return "".join(
        caractere for caractere in texto
        if unicodedata.category(caractere) != "Mn"
    )


def _normalizar_opcao(texto):
    texto = _normalizar(texto).strip()
    return re.sub(r"[\s-]+", "_", texto)


def _normalizar_verificador(texto):
    texto = texto.strip()
    return texto if "/" in texto else _normalizar_opcao(texto)


def _texto_seguro(texto, limite=MAX_TAMANHO_CAMPO):
    return limpar_linha(texto, limite, reticencias=True)


def _validar_texto(nome, valor):
    if not isinstance(valor, str):
        raise ValueError(f"O campo {nome} precisa ser texto.")
    if len(valor) > MAX_TAMANHO_CAMPO:
        raise ValueError(
            f"O campo {nome} ultrapassa {MAX_TAMANHO_CAMPO} caracteres."
        )


def _partes_identidade(identidade):
    if not isinstance(identidade, str) or "/" not in identidade:
        return None
    provedor, modelo = identidade.split("/", 1)
    provedor = "".join(provedor.casefold().split())
    modelo = "".join(modelo.casefold().split())
    if not provedor or not modelo:
        return None
    return provedor, modelo


def validar_experiencia(registro):
    """Valida os campos e as regras de verificação de um registro."""
    campos_texto = (
        "problema", "sintomas", "hipoteses", "testes", "resultado",
        "solucao", "eficacia", "efeitos_colaterais", "origem", "gerador",
        "verificador",
    )
    for campo in campos_texto:
        _validar_texto(campo, registro.get(campo, ""))

    origem = registro.get("origem")
    if origem not in ORIGENS:
        raise ValueError("Origem obrigatória ou inválida.")
    eficacia = registro.get("eficacia")
    if eficacia not in EFICACIAS:
        raise ValueError("Eficácia obrigatória ou inválida.")

    gerador = registro.get("gerador", "")
    if origem in {"modelo_local", "modelo_nuvem"}:
        if _partes_identidade(gerador) is None:
            raise ValueError(
                "Gerador obrigatório no formato provedor/modelo."
            )
    elif gerador:
        raise ValueError("Gerador deve ficar vazio para esta origem.")

    verificada = registro.get("verificada")
    if not isinstance(verificada, bool):
        raise ValueError("O campo verificada precisa ser verdadeiro ou falso.")
    verificador = registro.get("verificador", "")
    if verificador and verificador not in {"flavio", "teste_automatico"}:
        if _partes_identidade(verificador) is None:
            raise ValueError(
                "Verificador deve ser flavio, teste_automatico ou provedor/modelo."
            )
    if verificada:
        if not verificador:
            raise ValueError("Registro verificado precisa de verificador.")
        if eficacia == "nao_verificado":
            raise ValueError(
                "Eficácia nao_verificado não pode ser marcada como verificada."
            )
        partes_gerador = _partes_identidade(gerador)
        partes_verificador = _partes_identidade(verificador)
        if (
            partes_gerador and partes_verificador
            and (
                partes_gerador[0] == partes_verificador[0]
                or partes_gerador[1] == partes_verificador[1]
            )
        ):
            raise ValueError(
                "O gerador não pode verificar a própria experiência."
            )
    return registro


def _arquivo_padrao(arquivo):
    """Sem `arquivo`: dados/ (ou o antigo da raiz). Com `arquivo`: como veio."""
    return resolver_caminho(ARQUIVO_EXPERIENCIAS) if arquivo is None else arquivo


def gravar_experiencia(registro, arquivo=None):
    """Valida e acrescenta um registro, sem truncar o arquivo."""
    arquivo = _arquivo_padrao(arquivo)
    validar_experiencia(registro)
    salvo = {
        campo: mascarar_texto(registro.get(campo, ""))
        for campo in (
            "problema", "sintomas", "hipoteses", "testes", "resultado",
            "solucao", "efeitos_colaterais", "gerador", "verificador",
        )
    }
    salvo["eficacia"] = registro["eficacia"]
    salvo["origem"] = registro["origem"]
    salvo["verificada"] = registro["verificada"]
    salvo["data"] = datetime.datetime.now(
        datetime.timezone.utc
    ).isoformat(timespec="seconds")
    garantir_pasta(arquivo)  # só cria dados/ para o caminho padrão
    with open(arquivo, "a", encoding="utf-8") as destino:
        destino.write(json.dumps(salvo, ensure_ascii=False) + "\n")
    return salvo


def buscar_experiencias(termo, arquivo=None):
    """Busca por todas as palavras, ignora linhas corrompidas e limita a 10."""
    arquivo = _arquivo_padrao(arquivo)
    palavras = _normalizar(termo).split()
    if not palavras:
        return []
    encontrados = []
    try:
        with open(arquivo, "r", encoding="utf-8") as origem:
            for linha in origem:
                try:
                    registro = json.loads(linha)
                except (json.JSONDecodeError, TypeError):
                    continue
                if (
                    not isinstance(registro, dict)
                    or registro.get("origem") not in ORIGENS
                ):
                    continue
                conteudo = _normalizar(" ".join(
                    str(registro.get(campo, ""))
                    for campo in (
                        "problema", "sintomas", "hipoteses", "testes",
                        "resultado", "solucao", "efeitos_colaterais",
                    )
                ))
                if all(palavra in conteudo for palavra in palavras):
                    copia = dict(registro)
                    copia["aviso"] = (
                        "Conteúdo externo/de modelo não verificado; "
                        "não usar como regra."
                        if registro.get("origem") in {
                            "externo", "modelo_local", "modelo_nuvem",
                        } and not registro.get("verificada")
                        else ""
                    )
                    encontrados.append(copia)
                    if len(encontrados) >= MAX_RESULTADOS_BUSCA:
                        break
    except FileNotFoundError:
        return []
    return encontrados


def formatar_experiencia(registro):
    """Prepara um resultado para a tela, removendo controles e limitando texto."""
    valor = lambda item: _texto_seguro(mascarar_texto(item))
    linhas = [
        f"Data: {valor(registro.get('data', ''))}",
        f"Origem: {valor(registro.get('origem', ''))}",
    ]
    gerador = registro.get("gerador", "")
    if gerador:
        linhas.append(f"Gerador: {valor(gerador)}")
    for campo in (
        "problema", "sintomas", "hipoteses", "testes", "resultado",
        "solucao", "eficacia", "efeitos_colaterais",
    ):
        linhas.append(
            f"{campo.replace('_', ' ').capitalize()}: "
            f"{valor(registro.get(campo, ''))}"
        )
    if registro.get("verificada"):
        linhas.append(
            "Verificada: sim (por "
            f"{valor(registro.get('verificador', ''))})"
        )
    else:
        linhas.append("Verificada: não")
    if registro.get("aviso"):
        linhas.append(f"⚠️ {valor(registro['aviso'])}")
    return "\n".join(linhas)


_PERGUNTAS = (
    ("problema", "Problema: "),
    ("sintomas", "Sintomas: "),
    ("hipoteses", "Hipóteses: "),
    ("testes", "Testes realizados: "),
    ("resultado", "Resultado: "),
    ("solucao", "Solução: "),
    ("eficacia", "Eficácia (resolveu/parcial/nao_resolveu/nao_verificado): "),
    ("efeitos_colaterais", "Efeitos colaterais: "),
    ("origem", "Origem (flavio/sistema/modelo_local/modelo_nuvem/externo): "),
)


def registrar_experiencia(ler_terminal=None, escrever=None,
                          arquivo=None):
    """Pergunta os dados, mostra resumo mascarado e só grava após confirmação."""
    ler_terminal = input if ler_terminal is None else ler_terminal
    escrever = print if escrever is None else escrever
    arquivo = _arquivo_padrao(arquivo)
    registro = {}
    try:
        for campo, pergunta in _PERGUNTAS:
            while True:
                valor = ler_terminal(pergunta).strip()
                if _normalizar(valor) == "cancelar":
                    escrever("Registro cancelado; nada foi gravado.")
                    return None
                if len(valor) > MAX_TAMANHO_CAMPO:
                    escrever(
                        f"Esse campo pode ter no máximo "
                        f"{MAX_TAMANHO_CAMPO} caracteres."
                    )
                    continue
                if campo == "origem":
                    valor = _normalizar_opcao(valor)
                    if valor not in ORIGENS:
                        escrever(
                            "Opções válidas: "
                            + ", ".join(sorted(ORIGENS)) + "."
                        )
                        continue
                elif campo == "eficacia":
                    valor = _normalizar_opcao(valor)
                    if valor not in EFICACIAS:
                        escrever(
                            "Opções válidas: "
                            + ", ".join(sorted(EFICACIAS)) + "."
                        )
                        continue
                valor = mascarar_texto(valor)
                registro[campo] = valor
                break

        if registro["origem"] in {"modelo_local", "modelo_nuvem"}:
            while True:
                gerador = ler_terminal(
                    "Gerador (provedor/modelo): "
                ).strip()
                if _normalizar(gerador) == "cancelar":
                    escrever("Registro cancelado; nada foi gravado.")
                    return None
                if len(gerador) > MAX_TAMANHO_CAMPO:
                    escrever(
                        f"Esse campo pode ter no máximo "
                        f"{MAX_TAMANHO_CAMPO} caracteres."
                    )
                    continue
                gerador = mascarar_texto(gerador)
                if _partes_identidade(gerador) is None:
                    escrever("Formato válido: provedor/modelo.")
                    continue
                registro["gerador"] = gerador
                break
        else:
            registro["gerador"] = ""

        while True:
            verificada = ler_terminal("Verificada? (sim/não): ").strip()
            if _normalizar(verificada) == "cancelar":
                escrever("Registro cancelado; nada foi gravado.")
                return None
            if _normalizar_opcao(verificada) in {"sim", "nao"}:
                registro["verificada"] = (
                    _normalizar_opcao(verificada) == "sim"
                )
                break
            escrever("Responda sim ou não, ou digite cancelar.")
        registro["verificador"] = ""
        if registro["verificada"]:
            while True:
                verificador = ler_terminal(
                    "Verificador (flavio/teste_automatico/provedor/modelo): "
                ).strip()
                if _normalizar(verificador) == "cancelar":
                    escrever("Registro cancelado; nada foi gravado.")
                    return None
                if len(verificador) > MAX_TAMANHO_CAMPO:
                    escrever(
                        f"Esse campo pode ter no máximo "
                        f"{MAX_TAMANHO_CAMPO} caracteres."
                    )
                    continue
                verificador = _normalizar_verificador(
                    mascarar_texto(verificador)
                )
                if (
                    verificador not in {"flavio", "teste_automatico"}
                    and _partes_identidade(verificador) is None
                ):
                    escrever(
                        "Opções válidas: flavio, teste_automatico ou "
                        "provedor/modelo."
                    )
                    continue
                registro["verificador"] = verificador
                break

        try:
            validar_experiencia(registro)
        except ValueError as erro:
            escrever(f"Não foi possível registrar: {erro}")
            return None
        escrever("Resumo da experiência:")
        for campo in (
            "problema", "sintomas", "hipoteses", "testes", "resultado",
            "solucao", "eficacia", "efeitos_colaterais", "origem",
            "gerador", "verificada", "verificador",
        ):
            escrever(
                f"{campo}: {_texto_seguro(mascarar_texto(registro[campo]))}"
            )
        confirmar = ler_terminal("Gravar? (sim/não): ").strip()
        if _normalizar(confirmar) != "sim":
            escrever("Registro cancelado; nada foi gravado.")
            return None
        salvo = gravar_experiencia(registro, arquivo=arquivo)
        escrever("Experiência registrada localmente.")
        return salvo
    except (KeyboardInterrupt, EOFError):
        escrever("\nRegistro cancelado; nada foi gravado.")
        return None
