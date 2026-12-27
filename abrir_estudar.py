"""O botão "Estudar" da janela: abre a Universidade e os Idiomas no Chrome do Flavio, e mais nada.

Exceção pedida e aprovada pelo Flavio em 26/12/2026 (cartão "Sim, pôr o botão Estudar"): o QUANTUM não abre programas nem
endereços, menos ESTE, e só com o clique dele. O endereço é fixo e a função não recebe nada, então modelo, comando ou
texto não têm como trocá-lo. Só a `janela.py` usa este módulo. A `auditoria_codigo.py` só aceita `os.startfile` aqui e
só com este código exato: qualquer mudança abaixo volta a ser achado da R1.

Sempre o Chrome, nunca o navegador padrão: os estudos ficam guardados no navegador onde o App foi instalado, e em outro
pareceriam perdidos. O programa vem da pasta Arquivos de Programas, que só um administrador altera. O atalho do App
(app.lnk) não serve: ele fica numa pasta que qualquer programa do Flavio pode trocar.
"""

import os


def abrir():
    """True se o Windows aceitou abrir. Sem o Chrome, nada abre."""
    try:
        os.startfile(r"C:\Program Files\Google\Chrome\Application\chrome.exe", "open",
                     "--profile-directory=Default --app=https://flaaugustosilva-cell.github.io/universidade-pessoal-app/")
        return True
    except (AttributeError, OSError):  # fora do Windows, ou sem o Chrome
        return False
