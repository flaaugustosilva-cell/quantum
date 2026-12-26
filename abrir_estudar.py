"""O botão "Estudar" da janela: abre a Universidade e os Idiomas no navegador do Flavio, e mais nada.

Exceção pedida e aprovada pelo Flavio em 26/12/2026 (cartão "Sim, pôr o botão Estudar"): o QUANTUM não abre programas nem
endereços, menos ESTE, e só com o clique dele. O endereço é fixo e a função não recebe nada, então modelo, comando ou
texto não têm como trocá-lo. Só a `janela.py` usa este módulo. A `auditoria_codigo.py` só aceita `os.startfile` aqui e
só com este código exato: qualquer mudança abaixo volta a ser achado da R1.
"""

import os


def abrir():
    """True se o Windows aceitou abrir o endereço."""
    try:
        os.startfile("https://flaaugustosilva-cell.github.io/universidade-pessoal-app/")
        return True
    except (AttributeError, OSError):  # fora do Windows, ou sem navegador
        return False
