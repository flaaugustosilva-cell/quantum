"""Fichas do QUANTUM. Só dados e consultas locais, sem executar ferramentas."""
import difflib
import re
import unicodedata
from types import MappingProxyType

from botoes_janela import FICHAS, SECOES, Ferramenta, Ficha


COMANDOS = tuple((f.comando, f.ajuda) for f in FICHAS if f.comando)
ENTRADAS_PLANO = tuple(f.plano for f in sorted(FICHAS, key=lambda f: f.ordem_plano) if f.plano)


def riscos_das_fichas(fichas):
    riscos = {}
    for ficha in fichas:
        for nome, risco in ficha.acoes:
            if nome in riscos:
                raise ValueError(f"Ação repetida nas fichas: {nome}")
            riscos[nome] = risco
    for ficha in fichas:
        for nome in ficha.compartilhadas:
            if nome not in riscos:
                raise ValueError(f"Ação sem ficha: {nome}")
    return MappingProxyType(riscos)


def conferir_registro(registro, riscos):
    """Falha fechada. Nunca completar, substituir ou rebaixar o registro do portão."""
    if registro.keys() != riscos.keys():
        raise ValueError("As ferramentas do portão não correspondem às fichas.")
    for nome, ferramenta in registro.items():
        if ferramenta.nome != nome or ferramenta.risco != riscos[nome]:
            raise ValueError(f"Nome ou risco diferente da ficha de {nome}.")


_SEM_SUGESTAO = frozenset({"corrigir", "ensaio"})


def sem_acentos(texto: str) -> str:
    decomposto = unicodedata.normalize("NFD", texto.casefold())
    return "".join(
        caractere
        for caractere in decomposto
        if unicodedata.category(caractere) != "Mn"
    )


def sugerir_comando(entrada: str) -> str | None:
    texto = entrada.strip()
    if not texto or texto.endswith("?"):
        return None

    palavras = texto.split()
    if len(palavras) > 2:
        return None

    primeira = sem_acentos(palavras[0]).strip(".,!;:")
    opcoes: dict[str, str] = {}
    for comando, _ in COMANDOS:
        primeira_do_comando = comando.split()[0]
        if primeira_do_comando in _SEM_SUGESTAO:
            continue
        opcoes.setdefault(sem_acentos(primeira_do_comando), primeira_do_comando)

    if primeira in opcoes:
        return None

    correspondencias = difflib.get_close_matches(
        primeira,
        tuple(opcoes),
        n=1,
        cutoff=0.85,
    )
    if not correspondencias:
        return None
    return opcoes[correspondencias[0]]


# Tarefa 17: contas não são comandos; a pessoa digita a expressão direto.
_AJUDA_CONTAS = (
    "  Contas, sem comando: raiz(144), log(1000), log(8, base=2), ln(10), sen(30 graus), "
    "cos(pi rad), const(m_e) * const(c)**2."
)


def _secoes_ajuda():
    secoes = {secao: [] for secao in SECOES}
    for ficha in FICHAS:
        if not ficha.comando:
            continue
        secao = ficha.secao or "Outros comandos"
        onde = ficha.fora or " / ".join(item.nome for item in ficha.itens[ficha.inicio_legendas:])
        secoes.setdefault(secao, []).append((ficha.comando, ficha.ajuda, onde))
    return secoes


def _palavras(texto):
    return re.findall(r"[a-z0-9]+", sem_acentos(texto))


def texto_ajuda(busca: str = "") -> str:
    """Ajuda local por assunto. Só mostra textos fixos, mesmo se a busca for um comando."""
    if len(busca) > 120:
        return "Procure com até 120 caracteres. Exemplo: ajuda buscar som"
    termos = set(_palavras(busca))
    if busca and not termos:
        return "Escreva o que procura. Exemplo: ajuda buscar nota"

    def combina(texto):
        palavras = _palavras(texto)
        return all(any(p.startswith(t) for p in palavras) for t in termos)

    blocos = []
    for secao, itens in _secoes_ajuda().items():
        linhas = []
        for nome, descricao, onde in itens:
            if not termos or combina(f"{nome} {descricao} {onde} {secao}"):
                linhas.append(f"  {nome}: {descricao}")
                if termos:
                    linhas.append(f"    {onde}" if secao == "Outros comandos" else f"    Menu: {secao} → {onde}")
        if linhas:
            blocos.append("\n".join([secao.upper(), *linhas]))
    if not termos or combina("calculadora matemática " + _AJUDA_CONTAS):
        blocos.append("CALCULADORA\n" + _AJUDA_CONTAS)
    if not blocos:
        return "Não encontrei esse assunto. Tente uma palavra, como som ou nota, ou digite ajuda."
    inicio = ("Só estou mostrando a ajuda. Nenhum comando foi executado." if termos else
              "Para filtrar, digite ajuda buscar e uma palavra. Exemplo: ajuda buscar som")
    return "\n\n".join([inicio, *blocos])
