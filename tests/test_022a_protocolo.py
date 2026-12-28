"""Etapa 02.2, pacote 02.2a: protocolo do guardião (só formato e validação; sem rede, sem execução)."""

import ast
import json
import unittest
from pathlib import Path

from guardiao import protocolo as P

RAIZ = Path(__file__).resolve().parent.parent
SESSAO = "0" * 31 + "1"
ID = "a" * 32


def propor(**troca):
    m = {"v": P.VERSAO, "tipo": "propor", "sessao": SESSAO, "contador": 1, "id": ID,
         "ferramenta": "criar_nota", "argumentos": {"titulo": "Lógica", "tamanho": 3, "ok": True, "x": None},
         "motivo": "pedido do Flavio", "efeitos": {"le": False, "processa": "nenhum", "transmite": None},
         "risco": None}
    m.update(troca)
    return m


def resultado(**troca):
    d = {"executada": True, "decisao": "executada", "estado_execucao": "concluida", "erro": None,
         "resultado": "Nota criada.", "hash": "b" * 64, "verificacao": "ok"}
    d.update(troca)
    return {"v": P.VERSAO, "tipo": "resultado", "sessao": SESSAO, "contador": 2, "id": ID, "dados": d}


class TestFormato(unittest.TestCase):
    def test_ida_e_volta_de_cada_tipo(self):
        mensagens = [
            P.montar("ola", SESSAO, 1, origem="agente"),
            propor(),
            P.montar("desfazer", SESSAO, 3, id=ID, codigo="0a1b2c3d4e5f"),
            P.montar("consultar", SESSAO, 4, id=ID),
            P.montar("recibos", SESSAO, 5),
            P.montar("freio", SESSAO, 6),
            P.montar("pronto", SESSAO, 1, guardiao="v0"),
            resultado(),
            P.montar("lista_recibos", SESSAO, 3, recibos=[{"codigo": "0a1b2c3d4e5f", "ferramenta": "criar_nota"}]),
            P.montar("erro", SESSAO, 4, id=None, erro="fora_de_ordem"),
        ]
        for m in mensagens:
            with self.subTest(tipo=m["tipo"]):
                self.assertEqual(P.decodificar(P.codificar(m)), m)

    def test_bytes_sao_json_utf8_em_ordem_fixa(self):
        dados = P.codificar(propor())
        self.assertIsInstance(dados, bytes)
        self.assertIn("Lógica".encode("utf-8"), dados)
        self.assertEqual(dados, P.codificar(dict(reversed(list(propor().items())))))

    def test_recusa_bytes_que_nao_sao_protocolo(self):
        ruins = [
            "texto em vez de bytes",
            b"\xff\xfe",                                   # não é UTF-8
            b"{",                                          # JSON quebrado
            b"[1,2]",                                      # não é objeto
            json.dumps(propor()).encode()[:-1] + b',"contador":2}',  # chave repetida
            json.dumps(propor()).replace('"contador": 1', '"contador": NaN').encode(),
            json.dumps(propor()).replace('"contador": 1', '"contador": Infinity').encode(),
            b"[" * 100000 + b"]" * 100000,                 # profundo demais
            b" " * (P.MAX_MENSAGEM + 1),                   # grande demais
        ]
        for dados in ruins:
            with self.subTest(inicio=repr(dados[:20])):
                with self.assertRaises(P.MensagemInvalida):
                    P.decodificar(dados)

    def test_erro_nunca_repete_o_conteudo_recebido(self):
        segredo = "SEGREDO-QUE-NAO-PODE-APARECER"
        for m in (propor(ferramenta=segredo), propor(extra=segredo), propor(sessao=segredo)):
            with self.assertRaises(P.MensagemInvalida) as erro:
                P.validar(m)
            self.assertNotIn(segredo, str(erro.exception))


class TestCamposFechados(unittest.TestCase):
    def invalida(self, m):
        with self.assertRaises(P.MensagemInvalida):
            P.validar(m)

    def test_campo_a_mais_ou_faltando(self):
        self.invalida(propor(extra=1))
        m = propor(); del m["motivo"]; self.invalida(m)
        self.invalida(dict(propor(), efeitos={"le": False, "processa": "nenhum"}))
        self.invalida(dict(propor(), efeitos={"le": False, "processa": "nenhum", "transmite": None, "x": 1}))
        self.invalida(resultado(extra=1))

    def test_tipos_errados(self):
        self.invalida(propor(contador=True))          # bool não é inteiro aqui
        self.invalida(propor(contador=0))
        self.invalida(propor(contador=1.0))
        self.invalida(propor(contador=2 ** 53))
        self.invalida(propor(argumentos=[]))
        self.invalida(propor(argumentos={"lista": [1]}))   # sem listas dentro dos argumentos
        self.invalida(propor(argumentos={"obj": {}}))
        self.invalida(propor(argumentos={"Maiuscula": 1}))
        self.invalida(propor(argumentos={"k%d" % i: i for i in range(P.MAX_ARGUMENTOS + 1)}))
        self.invalida(propor(motivo="x" * (P.MAX_TEXTO + 1)))
        self.invalida(propor(motivo="com\x00nulo"))
        self.invalida(propor(efeitos={"le": 1, "processa": "nenhum", "transmite": None}))

    def test_valores_fora_das_listas(self):
        self.invalida(propor(v="qg/1"))
        self.invalida(propor(tipo="executar_comando"))
        self.invalida(propor(ferramenta="../criar"))
        self.invalida(propor(ferramenta="Criar"))
        self.invalida(propor(sessao="xyz"))
        self.invalida(propor(id="A" * 32))
        self.invalida(propor(efeitos={"le": False, "processa": "remoto", "transmite": None}))
        self.invalida(propor(efeitos={"le": False, "processa": "nuvem", "transmite": "linha\nquebrada"}))
        self.invalida(dict(P.montar("erro", SESSAO, 1, id=None, erro="fora_de_ordem"), erro="qualquer"))
        self.invalida(resultado(estado_execucao="talvez"))
        self.invalida(resultado(executada=True, estado_execucao="nao_iniciada"))
        self.invalida(resultado(hash="curto"))

    def test_recibo_pendente_so_tem_codigo_e_ferramenta(self):
        # Contrato 2 (recibos_pendentes): o recibo inteiro (caminho, tamanho, SHA-256 da D9) nunca volta ao agente.
        recibo = {"codigo": "0a1b2c3d4e5f", "ferramenta": "criar_nota"}
        P.validar(P.montar("lista_recibos", SESSAO, 1, recibos=[recibo]))
        for campo in ("caminho", "tamanho", "sha256", "conteudo"):
            with self.subTest(campo=campo):
                self.invalida({"v": P.VERSAO, "tipo": "lista_recibos", "sessao": SESSAO, "contador": 1,
                               "recibos": [dict(recibo, **{campo: "x"})]})


    def test_caracteres_invisiveis_e_de_controle(self):
        for ruim in ("\x1b[2K", "a\rb", "\u202eLIGAR", "\ud800", "\x85", "\u2028", "\x00"):
            with self.subTest(ruim=repr(ruim)):
                self.invalida(propor(motivo="ok " + ruim))
                self.invalida(propor(argumentos={"titulo": ruim}))
                self.invalida(propor(efeitos={"le": False, "processa": "nuvem", "transmite": ruim}))
        P.validar(propor(motivo="linha 1\nlinha 2\tcom tab"))

    def test_surrogate_vindo_do_json_e_recusado(self):
        dados = json.dumps(propor()).replace('"pedido do Flavio"', '"\\ud800"').encode()
        with self.assertRaises(P.MensagemInvalida):
            P.decodificar(dados)

    def test_tipo_que_nao_e_texto(self):
        for tipo in ([1], {"a": 1}, None, 3):
            with self.subTest(tipo=tipo):
                with self.assertRaises(P.MensagemInvalida):
                    P.decodificar(json.dumps({"tipo": tipo}).encode())

    def test_codigo_de_desfazer_em_hexadecimal(self):
        for codigo in ("0a1b2c3d4e5f", "9" * 12, "f" * 64):
            P.validar(P.montar("desfazer", SESSAO, 1, id=ID, codigo=codigo))
        for codigo in ("nota_1", "0A1B2C3D4E5F", "abc", "g" * 12, "a" * 65):
            with self.subTest(codigo=codigo):
                self.invalida(dict(P.montar("desfazer", SESSAO, 1, id=ID, codigo="a" * 12), codigo=codigo))

    def test_risco_declarado(self):
        P.validar(propor(risco="alteracao_reversivel"))
        self.invalida(propor(risco="qualquer"))


class TestCompatibilidadeComAPorta(unittest.TestCase):
    """O formato de "resultado" é o mesmo do contrato 2 (porta_acao.PortaLocal / autorizacao)."""

    def test_campos_iguais_aos_do_portao(self):
        import autorizacao
        import porta_acao
        resposta = porta_acao._com_estado(autorizacao.PortaoAutorizacao._resultado(
            True, "executada", {"caminho": "notas/x.md",
                                "recibo": {"caminho": "notas/x.md", "sha256": "c" * 64, "tamanho": 10}},
            None, "d" * 64, "ok"), {"iniciou": True})
        self.assertEqual(set(resposta), set(resultado()["dados"]))
        m = dict(resultado(), dados=resposta)
        self.assertEqual(P.decodificar(P.codificar(m))["dados"], resposta)

    def test_resultado_recusado_da_porta(self):
        import porta_acao
        resposta = porta_acao._resultado_recusado(porta_acao.DECISAO_FALHA_PORTA, "falhou")
        resposta.setdefault("verificacao", None)
        P.validar(dict(resultado(), dados=resposta))

    def test_decisoes_do_portao_estao_na_lista(self):
        fontes = (RAIZ / "autorizacao.py").read_text(encoding="utf-8") + (RAIZ / "porta_acao.py").read_text(encoding="utf-8")
        import re
        achadas = set(re.findall(r'"((?:recusada|reversao)_[a-z_]+)"', fontes))
        achadas |= set(re.findall(r'_resultado\((?:True|False), "([a-z_]+)"', fontes))
        self.assertLessEqual(achadas, set(P.DECISOES))

    def test_resultado_estruturado_limitado(self):
        P.validar(resultado(resultado={"a": {"b": [1, "x", None]}}))
        for ruim in ({"a": {"b": {"c": {"d": 1}}}}, list(range(P.MAX_ELEMENTOS + 1)), {"Chave": 1}, 1.5,
                     {"a": "\x1b[2K"}):
            with self.subTest(ruim=str(ruim)[:30]):
                with self.assertRaises(P.MensagemInvalida):
                    P.validar(resultado(resultado=ruim))
        with self.assertRaises(P.MensagemInvalida):
            P.validar(resultado(verificacao="talvez"))
        with self.assertRaises(P.MensagemInvalida):
            P.validar(resultado(decisao="aprovada_pelo_agente"))


class TestSequencia(unittest.TestCase):
    def test_contador_crescente_e_sessao_presa(self):
        s = P.Sequencia(SESSAO)
        self.assertIsNone(s.conferir(propor(contador=1)))
        self.assertEqual(s.conferir(propor(contador=1)), "fora_de_ordem")   # repetição
        self.assertIsNone(s.conferir(propor(contador=5)))
        self.assertEqual(s.conferir(propor(contador=4)), "fora_de_ordem")   # fora de ordem
        self.assertEqual(s.conferir(propor(contador=6, sessao="f" * 32)), "sessao_errada")
        self.assertIsNone(s.conferir(propor(contador=6)))

    def test_contador_e_ids_novos(self):
        c = P.Contador()
        self.assertEqual([c.proximo(), c.proximo()], [1, 2])
        self.assertNotEqual(P.nova_sessao(), P.nova_sessao())
        self.assertRegex(P.novo_id(), r"^[0-9a-f]{32}$")


class TestSemPickleNemExecucao(unittest.TestCase):
    """Regra 3.4: nos módulos do guardião, nada de pickle, marshal, Connection.recv/send, eval/exec,
    subprocess, rede ou ctypes (teste por AST)."""

    PROIBIDOS_IMPORT = {"pickle", "marshal", "shelve", "subprocess", "socket", "ctypes", "multiprocessing",
                        "httpx", "requests", "urllib", "http", "os"}
    PROIBIDOS_CHAMADA = {"eval", "exec", "compile", "__import__", "open", "recv", "send", "loads_pickle",
                         "system", "popen", "getattr", "setattr", "globals", "vars"}
    PROIBIDOS_IMPORT_SEMPRE = {"pickle", "marshal", "shelve", "subprocess", "ctypes", "importlib", "builtins",
                               "httpx", "requests", "urllib", "http", "socket"}
    # Importações permitidas por módulo (o servidor, 02.2c, vai acrescentar a sua lista aqui).
    PERMITIDOS = {
        "__init__.py": set(),
        "protocolo.py": {"hashlib", "json", "re", "secrets", "unicodedata"},
        "terminal.py": {"threading", "time"},
        "auditoria.py": {"datetime", "hashlib", "json", "os", "re", "threading"},
        "servidor.py": {"guardiao", "hashlib", "json", "multiprocessing", "os", "re", "secrets", "threading", "time"},
        "delegacao.py": {"datetime", "json", "os", "re", "threading"},
        "botoes.py": {"collections", "guardiao", "threading", "unicodedata"},
        "janela_windows.py": {"ctypes", "guardiao", "os"},    # botões (24/12/2026): só a própria janela
        "hello.py": {"hashlib", "json", "secrets", "threading", "cryptography"},
        "assinatura.py": {"hashlib"},       # 22i: só confere a assinatura do celular
        "celular.py": {"base64", "binascii", "guardiao", "json", "os", "secrets", "threading", "time"},
        "dacl.py": {"ctypes", "os"},       # P9/02.3: ctypes com lista fechada (lista fechada na auditoria_codigo)
    }
    CTYPES_SO_EM = {"dacl.py", "janela_windows.py"}

    def test_cada_modulo_do_guardiao_tem_lista_de_importacoes(self):
        for caminho in sorted((RAIZ / "guardiao").glob("*.py")):
            with self.subTest(modulo=caminho.name):
                self.assertIn(caminho.name, self.PERMITIDOS, "módulo novo no guardião precisa de lista própria")
                arvore = ast.parse(caminho.read_text(encoding="utf-8"))
                importados = set()
                for no in ast.walk(arvore):
                    if isinstance(no, ast.Import):
                        importados |= {a.name.split(".")[0] for a in no.names}
                    elif isinstance(no, ast.ImportFrom):
                        importados.add((no.module or "").split(".")[0])
                proibidos = self.PROIBIDOS_IMPORT_SEMPRE - ({"ctypes"} if caminho.name in self.CTYPES_SO_EM else set())
                self.assertEqual(importados & proibidos, set())
                self.assertLessEqual(importados, self.PERMITIDOS[caminho.name])
                nomes = {n.id for n in ast.walk(arvore) if isinstance(n, ast.Name)}
                self.assertNotIn("__builtins__", nomes)

    def test_guardiao_protocolo(self):
        caminho = RAIZ / "guardiao" / "protocolo.py"
        arvore = ast.parse(caminho.read_text(encoding="utf-8"))
        importados = set()
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                importados |= {a.name.split(".")[0] for a in no.names}
            elif isinstance(no, ast.ImportFrom):
                importados.add((no.module or "").split(".")[0])
        self.assertEqual(importados & self.PROIBIDOS_IMPORT, set())
        self.assertLessEqual(importados, {"hashlib", "json", "re", "secrets", "unicodedata"})
        diretas = {n.func.id for n in ast.walk(arvore) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
        metodos = {n.func.attr for n in ast.walk(arvore) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                   and not (isinstance(n.func.value, ast.Name) and n.func.value.id == "re")}
        self.assertEqual((diretas | metodos) & self.PROIBIDOS_CHAMADA, set())


if __name__ == "__main__":
    unittest.main()
