"""22i (24/12/2026): busca na ponte as chaves PÚBLICAS que o celular acabou de mandar e as escreve na saída, em JSON.

Quem grava é `cadastrar-celular-guardiao.ps1`, como administrador, depois de o Flavio digitar o código que está no celular.
Este arquivo não grava nada, não mostra segredo (não há nenhum) e não autoriza nada.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import celular_guardiao  # noqa: E402
from guardiao import assinatura, celular  # noqa: E402


def buscar(ponte):
    """Devolve o conteúdo de `celular.json`, ou levanta ErroCelular."""
    chaves = ponte.chamar({"acao": "cadastro"}).get("chaves")
    if not isinstance(chaves, dict):
        raise celular_guardiao.ErroCelular("o celular ainda não mandou as chaves; no app, toque em Ajustes, "
                                           "Autorizar pelo celular")
    crua = celular._de_b64url(chaves.get("assina"), 65)
    if crua is None or assinatura.ler_publica(crua) is None:
        raise celular_guardiao.ErroCelular("a chave que chegou não é válida")
    try:
        celular_guardiao.cifrar("teste", chaves.get("cifra"))
    except Exception:
        raise celular_guardiao.ErroCelular("a chave que chegou não é válida") from None
    return {"v": celular.VERSAO, "assina": chaves["assina"], "cifra": chaves["cifra"]}


def main(ponte=None, mostrar=print):
    try:
        mostrar(json.dumps(buscar(ponte or celular_guardiao.Ponte()), separators=(",", ":")))
        return 0
    except celular_guardiao.ErroCelular as erro:
        mostrar(str(erro))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
