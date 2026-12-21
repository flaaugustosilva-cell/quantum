"""T31, Leva 1: tabela golden da triagem de link (docs/t31_seguranca_malware.md, §8.1).

A tabela foi escrita ANTES do código e não muda para o código passar: se uma linha falhar,
quem muda é a regra em `triagem_link.py`, não a tabela.
"""

import unittest

import triagem_link

# 30 links com os códigos esperados, em ordem fixa (L1 a L11).
LINKS_PERIGOSOS = (
    # L1: sem cadeado
    ("http://www.example.com/pagina", ("L1",)),
    ("http://noticias.exemplo.org.br/artigo", ("L1",)),
    # L2: o servidor é um número
    ("https://192.168.0.10/login", ("L2",)),
    ("https://[2001:db8::1]/a", ("L2",)),
    ("https://0x7f000001/x", ("L2",)),
    ("https://3232235777/x", ("L2",)),
    # L3: letras especiais no nome do site
    ("https://exemplo.xn--80ak6aa92e.com/a", ("L3",)),
    ("https://bаnco.com.br/", ("L3",)),
    # L4: encurtador
    ("https://bit.ly/3abcXYZ", ("L4",)),
    ("https://tinyurl.com/yabc", ("L4",)),
    ("https://t.co/AbCdEf", ("L4",)),
    # L5: o nome imita outro domínio
    ("https://gov.br.atendimento.xyz/entrar", ("L5",)),
    ("https://www.google.com.seguro-login.net/", ("L5",)),
    # L6: porta fora do comum
    ("https://exemplo.com:8443/painel", ("L6",)),
    ("https://www.exemplo.org:81/", ("L6",)),
    # L7: programa ou script
    ("https://exemplo.com/setup.exe", ("L7",)),
    ("https://exemplo.com/docs/fatura.pdf.exe", ("L7",)),
    ("https://exemplo.org/script.ps1", ("L7",)),
    ("https://exemplo.org/a/atalho.lnk?dl=1", ("L7",)),
    # L8: compactado ou imagem de disco
    ("https://exemplo.com/pacote.zip", ("L8",)),
    ("https://exemplo.com/imagem.iso", ("L8",)),
    # L9: domínio que parece nome de arquivo
    ("https://arquivos.zip/", ("L9",)),
    ("https://fotos-ferias.mov/video", ("L9",)),
    # L10: outro link dentro de um parâmetro
    ("https://exemplo.com/sair?url=https://outro.example.net/x", ("L10",)),
    ("https://exemplo.com/r?next=http%3A%2F%2Fmal.example.net", ("L10",)),
    # L11: códigos %xx que escondem o texto
    ("https://exemplo.com/a%20b%20c%20d%20e%20f%20g%20h%20i%20j%20k", ("L11",)),
    ("https://exemplo.com/a%252Fb", ("L11",)),
    # combinações
    ("http://bit.ly/setup.exe", ("L1", "L4", "L7")),
    ("http://192.168.1.5:8080/update.exe", ("L1", "L2", "L6", "L7")),
    ("http://gov.br.vagas.top/baixar/curriculo.pdf.exe", ("L1", "L5", "L7")),
)

# 15 links legítimos, sem nenhum alerta.
LINKS_LEGITIMOS = (
    "https://www.gov.br/saude/pt-br",
    "https://pt.wikipedia.org/wiki/Ci%C3%AAncia",
    "https://www.scielo.br/j/abc/a/XyZ/?lang=pt",
    "https://api.openalex.org/works?search=quantum",
    "https://nvd.nist.gov/vuln/detail/CVE-2024-1234",
    "https://www.usp.br/",
    "https://portal.fiocruz.br/noticia/abc",
    "https://www.ibge.gov.br/estatisticas/economicas.html",
    "https://www.nature.com/articles/s41586-020-2649-2",
    "https://arxiv.org/abs/2101.00001",
    "https://github.com/python/cpython",
    "https://www.python.org/downloads/",
    "https://servicos.receita.fazenda.gov.br/servicos/cpf",
    "https://exemplo.com/lista?page=2&ordem=data",
    "https://www.who.int/docs/relatorio.pdf",
)


class TestTabelaGolden(unittest.TestCase):
    def test_tabela_tem_o_tamanho_do_desenho(self):
        self.assertEqual(len(LINKS_PERIGOSOS), 30)
        self.assertEqual(len(LINKS_LEGITIMOS), 15)
        cobertos = {codigo for _, codigos in LINKS_PERIGOSOS for codigo in codigos}
        self.assertEqual(cobertos, {f"L{n}" for n in range(1, 12)})

    def test_links_perigosos_dao_os_codigos_esperados(self):
        for url, esperado in LINKS_PERIGOSOS:
            with self.subTest(url=url):
                self.assertEqual(triagem_link.triar(url), esperado)

    def test_links_legitimos_nao_dao_alerta(self):
        for url in LINKS_LEGITIMOS:
            with self.subTest(url=url):
                self.assertEqual(triagem_link.triar(url), ())


if __name__ == "__main__":
    unittest.main()
