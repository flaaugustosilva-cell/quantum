"""T24b: os dados pessoais passam para a pasta dados/, sem abrir vazio.

Todos os testes rodam numa pasta temporária (o diretório de trabalho é trocado
e restaurado): nenhum arquivo real do Flavio é lido nem gravado.

O que estes testes protegem:
- o código usa dados/ por padrão;
- se só existe o arquivo antigo na raiz, ele é usado (e o programa avisa),
  nunca "abre vazio";
- nada é movido, copiado nem apagado sozinho;
- um caminho explícito (testes, scripts de avaliação) não é alterado;
- a auditoria real do portão grava em dados/ e não falha por falta da pasta.
"""

import contextlib
import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import caminhos_dados
import experiencias
import main
import porta_acao
from caminhos_dados import (
    EM_DADOS,
    NA_RAIZ,
    NOVO,
    PERSONALIZADO,
    aviso_arquivos_antigos,
    caminho_dados,
    garantir_pasta,
    linhas_de_localizacao,
    resolver_caminho,
    situacao,
)
from memory import MEMORY_FILE, Memory

SEGREDO = "CONTEUDO-PESSOAL-NAO-PODE-APARECER"
NOME_MEMORIA = "quantum_memory.jsonl"
NOME_FATOS = "quantum_facts.json"
NOME_AUDITORIA = "quantum_auditoria.jsonl"
NOME_EXPERIENCIAS = "quantum_experiencias.jsonl"


def registro_experiencia(problema="falha na rede local"):
    return {
        "problema": problema,
        "sintomas": "conexão interrompida",
        "hipoteses": "roteador",
        "testes": "reiniciar o roteador",
        "resultado": "conexão restaurada",
        "solucao": "reiniciar o roteador",
        "eficacia": "resolveu",
        "efeitos_colaterais": "",
        "origem": "flavio",
        "gerador": "",
        "verificada": False,
        "verificador": "",
    }


class BaseTemporaria(unittest.TestCase):
    """Cada teste roda dentro de uma pasta temporária vazia."""

    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        antes = os.getcwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(pasta.name)
        self.pasta = pasta.name

    def escrever(self, caminho, conteudo):
        pasta = os.path.dirname(caminho)
        if pasta:
            os.makedirs(pasta, exist_ok=True)
        with open(caminho, "wb") as arquivo:
            arquivo.write(conteudo)

    def bytes_de(self, caminho):
        with open(caminho, "rb") as arquivo:
            return arquivo.read()

    def linhas_json(self, caminho):
        with open(caminho, encoding="utf-8") as arquivo:
            return [json.loads(linha) for linha in arquivo if linha.strip()]


def jsonl(*registros):
    return "".join(
        json.dumps(r, ensure_ascii=False) + "\n" for r in registros
    ).encode("utf-8")


# ------------------------------------------------------------
# A regra de escolha do caminho
# ------------------------------------------------------------

class TestRegraDeEscolha(BaseTemporaria):
    def test_os_quatro_caminhos_padrao_ficam_em_dados(self):
        self.assertEqual(MEMORY_FILE, os.path.join("dados", NOME_MEMORIA))
        self.assertEqual(main.FACTS_FILE, os.path.join("dados", NOME_FATOS))
        self.assertEqual(
            main.ARQUIVO_AUDITORIA_DADOS, os.path.join("dados", NOME_AUDITORIA))
        self.assertEqual(
            experiencias.ARQUIVO_EXPERIENCIAS,
            os.path.join("dados", NOME_EXPERIENCIAS),
        )
        self.assertEqual(caminho_dados("x.json"), os.path.join("dados", "x.json"))

    def test_usa_dados_quando_o_arquivo_existe_la(self):
        self.escrever(MEMORY_FILE, b"novo")
        self.assertEqual(resolver_caminho(MEMORY_FILE), os.path.abspath(MEMORY_FILE))

    def test_usa_o_antigo_quando_so_ele_existe(self):
        self.escrever(NOME_MEMORIA, b"antigo")
        self.assertEqual(resolver_caminho(MEMORY_FILE), os.path.abspath(NOME_MEMORIA))

    def test_dados_vence_quando_os_dois_existem(self):
        self.escrever(NOME_MEMORIA, b"antigo")
        self.escrever(MEMORY_FILE, b"novo")
        self.assertEqual(resolver_caminho(MEMORY_FILE), os.path.abspath(MEMORY_FILE))

    def test_usa_dados_quando_nao_existe_em_lugar_nenhum(self):
        self.assertEqual(resolver_caminho(MEMORY_FILE), os.path.abspath(MEMORY_FILE))

    def test_pasta_dados_vazia_nao_esconde_o_antigo(self):
        os.makedirs("dados")
        self.escrever(NOME_MEMORIA, b"antigo")
        self.assertEqual(resolver_caminho(MEMORY_FILE), os.path.abspath(NOME_MEMORIA))

    def test_caminho_explicito_passa_sem_alteracao(self):
        # Mesmo que exista um arquivo com o mesmo nome na raiz.
        self.escrever(NOME_MEMORIA, b"antigo")
        explicito = os.path.join(self.pasta, "outra", NOME_MEMORIA)
        self.assertEqual(resolver_caminho(explicito), explicito)
        self.assertEqual(resolver_caminho("memoria.jsonl"), "memoria.jsonl")

    def test_situacao_de_cada_caso(self):
        self.assertEqual(situacao(MEMORY_FILE), (NOVO, False))
        self.escrever(NOME_MEMORIA, b"antigo")
        self.assertEqual(situacao(MEMORY_FILE), (NA_RAIZ, False))
        self.escrever(MEMORY_FILE, b"novo")
        self.assertEqual(situacao(MEMORY_FILE), (EM_DADOS, True))
        os.remove(NOME_MEMORIA)
        self.assertEqual(situacao(MEMORY_FILE), (EM_DADOS, False))
        self.assertEqual(situacao("fora/memoria.jsonl"), (PERSONALIZADO, False))

    def test_garantir_pasta_so_age_no_caminho_padrao(self):
        garantir_pasta(NOME_MEMORIA)  # raiz: nada a criar
        garantir_pasta(os.path.join(self.pasta, "sub", "x.jsonl"))
        garantir_pasta(os.path.join("fora", "x.jsonl"))
        self.assertEqual(os.listdir(self.pasta), [])
        garantir_pasta(MEMORY_FILE)
        self.assertEqual(os.listdir(self.pasta), ["dados"])
        garantir_pasta(MEMORY_FILE)  # repetir não dá erro

    def test_o_modulo_so_olha_se_o_arquivo_existe(self):
        # O aviso e o status falam de nomes de arquivo, nunca de conteúdo.
        self.escrever(NOME_MEMORIA, SEGREDO.encode())
        itens = [("memória", MEMORY_FILE)]
        texto = "\n".join(aviso_arquivos_antigos(itens)
                          + linhas_de_localizacao(itens))
        self.assertNotIn(SEGREDO, texto)
        self.assertIn(NOME_MEMORIA, texto)

    def test_o_modulo_importa_so_a_biblioteca_padrao(self):
        with open(caminhos_dados.__file__, encoding="utf-8") as arquivo:
            linhas = [
                linha.strip() for linha in arquivo
                if linha.startswith(("import ", "from "))
            ]
        self.assertEqual(linhas, ["import os"])


# ------------------------------------------------------------
# Memória de conversa
# ------------------------------------------------------------

class TestMemoria(BaseTemporaria):
    def registros(self, n):
        return [{"role": "user", "content": f"msg {i}"} for i in range(n)]

    def test_usa_o_antigo_da_raiz_sem_abrir_vazio_nem_mexer(self):
        original = jsonl(*self.registros(2))
        self.escrever(NOME_MEMORIA, original)
        memoria = Memory()
        memoria.carregar()
        self.assertEqual(len(memoria), 2)
        self.assertEqual(self.bytes_de(NOME_MEMORIA), original)
        self.assertFalse(os.path.exists("dados"))

    def test_mensagens_novas_vao_para_o_antigo_enquanto_for_o_unico(self):
        self.escrever(NOME_MEMORIA, jsonl(*self.registros(2)))
        memoria = Memory()
        memoria.carregar()
        memoria.adicionar("user", "terceira")
        self.assertEqual(len(self.linhas_json(NOME_MEMORIA)), 3)
        self.assertFalse(os.path.exists("dados"))

    def test_dados_vence_e_o_antigo_nao_e_tocado(self):
        antigo = jsonl(*self.registros(5))
        self.escrever(NOME_MEMORIA, antigo)
        self.escrever(MEMORY_FILE, jsonl(*self.registros(1)))
        memoria = Memory()
        memoria.carregar()
        self.assertEqual(len(memoria), 1)
        memoria.adicionar("user", "nova")
        self.assertEqual(len(self.linhas_json(MEMORY_FILE)), 2)
        self.assertEqual(self.bytes_de(NOME_MEMORIA), antigo)

    def test_sem_nenhum_arquivo_cria_dados_ao_gravar(self):
        memoria = Memory()
        memoria.carregar()
        self.assertFalse(os.path.exists("dados"))  # só carregar não cria nada
        memoria.adicionar("user", "primeira")
        self.assertEqual(len(self.linhas_json(MEMORY_FILE)), 1)
        self.assertFalse(os.path.exists(NOME_MEMORIA))

    def test_caminho_explicito_continua_igual_e_nao_cria_pasta(self):
        explicito = os.path.join(self.pasta, "inexistente", "memoria.jsonl")
        memoria = Memory(explicito)
        self.assertEqual(memoria.arquivo, explicito)
        with patch("builtins.print") as imprimir:
            memoria.adicionar("user", "oi")
        self.assertFalse(os.path.exists(os.path.dirname(explicito)))
        self.assertIn("nao foi possivel salvar", imprimir.call_args.args[0])


# ------------------------------------------------------------
# Fatos do usuário
# ------------------------------------------------------------

class TestFatos(BaseTemporaria):
    def fatos(self, valor):
        return {"usuario": {"cor": valor}, "quantum": {"nome": "QUANTUM"}}

    def escrever_fatos(self, caminho, valor):
        self.escrever(caminho, json.dumps(self.fatos(valor)).encode("utf-8"))

    def test_carrega_do_antigo_quando_so_ele_existe(self):
        self.escrever_fatos(NOME_FATOS, "azul")
        self.assertEqual(main.carregar_fatos()["usuario"]["cor"], "azul")
        self.assertFalse(os.path.exists("dados"))

    def test_carrega_de_dados_quando_existe(self):
        self.escrever_fatos(NOME_FATOS, "azul")
        self.escrever_fatos(main.FACTS_FILE, "verde")
        self.assertEqual(main.carregar_fatos()["usuario"]["cor"], "verde")

    def test_salvar_com_so_o_antigo_grava_nele_e_o_backup_fica_ao_lado(self):
        self.escrever_fatos(NOME_FATOS, "azul")
        antigo = self.bytes_de(NOME_FATOS)
        main.salvar_fatos(self.fatos("rosa"))
        self.assertEqual(self.bytes_de(NOME_FATOS + ".bak"), antigo)
        with open(NOME_FATOS, encoding="utf-8") as arquivo:
            self.assertEqual(json.load(arquivo)["usuario"]["cor"], "rosa")
        self.assertFalse(os.path.exists("dados"))

    def test_salvar_com_dados_grava_la_e_nao_toca_o_antigo(self):
        self.escrever_fatos(NOME_FATOS, "azul")
        antigo = self.bytes_de(NOME_FATOS)
        self.escrever_fatos(main.FACTS_FILE, "verde")
        main.salvar_fatos(self.fatos("rosa"))
        with open(main.FACTS_FILE, encoding="utf-8") as arquivo:
            self.assertEqual(json.load(arquivo)["usuario"]["cor"], "rosa")
        self.assertTrue(os.path.exists(main.FACTS_FILE + ".bak"))
        self.assertEqual(self.bytes_de(NOME_FATOS), antigo)
        self.assertFalse(os.path.exists(NOME_FATOS + ".bak"))

    def test_salvar_sem_nenhum_arquivo_cria_dados(self):
        main.salvar_fatos(self.fatos("rosa"))
        self.assertTrue(os.path.exists(main.FACTS_FILE))
        self.assertFalse(os.path.exists(NOME_FATOS))
        self.assertFalse(os.path.exists(main.FACTS_FILE + ".bak"))


# ------------------------------------------------------------
# Experiências
# ------------------------------------------------------------

class TestExperiencias(BaseTemporaria):
    def test_busca_no_antigo_quando_so_ele_existe(self):
        experiencias.gravar_experiencia(
            registro_experiencia("problema antigo"), NOME_EXPERIENCIAS)
        achados = experiencias.buscar_experiencias("antigo")
        self.assertEqual(len(achados), 1)
        self.assertFalse(os.path.exists("dados"))

    def test_grava_no_antigo_quando_so_ele_existe(self):
        self.escrever(NOME_EXPERIENCIAS, b"")
        experiencias.gravar_experiencia(registro_experiencia())
        self.assertEqual(len(self.linhas_json(NOME_EXPERIENCIAS)), 1)
        self.assertFalse(os.path.exists("dados"))

    def test_grava_em_dados_e_cria_a_pasta_quando_nao_existe_nenhum(self):
        experiencias.gravar_experiencia(registro_experiencia())
        self.assertEqual(
            len(self.linhas_json(experiencias.ARQUIVO_EXPERIENCIAS)), 1)
        self.assertFalse(os.path.exists(NOME_EXPERIENCIAS))

    def test_dados_vence_e_o_antigo_nao_e_tocado(self):
        experiencias.gravar_experiencia(
            registro_experiencia("problema antigo"), NOME_EXPERIENCIAS)
        antigo = self.bytes_de(NOME_EXPERIENCIAS)
        experiencias.gravar_experiencia(
            registro_experiencia("problema novo"),
            experiencias.ARQUIVO_EXPERIENCIAS,
        )
        self.assertEqual(len(experiencias.buscar_experiencias("novo")), 1)
        self.assertEqual(experiencias.buscar_experiencias("antigo"), [])
        self.assertEqual(self.bytes_de(NOME_EXPERIENCIAS), antigo)

    def test_caminho_explicito_nao_cria_pasta(self):
        explicito = os.path.join(self.pasta, "inexistente", "e.jsonl")
        with self.assertRaises(OSError):
            experiencias.gravar_experiencia(registro_experiencia(), explicito)
        self.assertFalse(os.path.exists(os.path.dirname(explicito)))


# ------------------------------------------------------------
# main(): aviso na abertura, auditoria e status
# ------------------------------------------------------------

class TestMain(BaseTemporaria):
    def rodar_main(self, entradas, portao=None):
        """Roda main.main() de verdade, com modelo falso, e devolve a saída."""
        engine = MagicMock()
        engine.status.return_value = {
            "provedor": "Ollama", "modelo": "qwen3:1.7b",
            "ativo": True, "motivo": "Ok",
        }
        saidas = []
        with contextlib.ExitStack() as pilha:
            pilha.enter_context(
                patch.object(main, "AIEngine", return_value=engine))
            pilha.enter_context(patch(
                "builtins.input", side_effect=list(entradas) + ["sair"]))
            pilha.enter_context(patch(
                "builtins.print",
                side_effect=lambda *a, **k: saidas.append(
                    " ".join(str(parte) for parte in a)),
            ))
            if portao is not None:
                pilha.enter_context(
                    patch.object(porta_acao, "PortaoAutorizacao", portao))
            main.main()
        return "\n".join(saidas)

    def preparar_antigos(self):
        self.escrever(NOME_MEMORIA, jsonl(
            {"role": "user", "content": SEGREDO}))
        self.escrever(NOME_FATOS, json.dumps({
            "usuario": {"segredo": SEGREDO}, "quantum": {"nome": "QUANTUM"},
        }).encode("utf-8"))

    def test_aviso_na_abertura_lista_so_os_nomes_dos_arquivos_antigos(self):
        self.preparar_antigos()
        saida = self.rodar_main([])
        self.assertIn("pasta antiga", saida)
        self.assertIn(NOME_MEMORIA, saida)
        self.assertIn(NOME_FATOS, saida)
        self.assertIn("copie (não mova)", saida)
        linha_do_aviso = next(
            linha for linha in saida.splitlines() if "pasta antiga" in linha)
        self.assertNotIn(NOME_AUDITORIA, linha_do_aviso)  # não existe na raiz
        self.assertNotIn(SEGREDO, saida)
        # E o QUANTUM abriu com os dados antigos, não vazio.
        self.assertIn("Histórico JSONL carregado: 1 registros", saida)
        self.assertIn("Memória estruturada carregada: 2 fatos", saida)

    def test_sem_aviso_quando_tudo_esta_em_dados(self):
        self.escrever(MEMORY_FILE, jsonl({"role": "user", "content": "oi"}))
        self.escrever(main.FACTS_FILE, json.dumps({
            "usuario": {}, "quantum": {"nome": "QUANTUM"}}).encode("utf-8"))
        saida = self.rodar_main([])
        self.assertNotIn("pasta antiga", saida)
        self.assertIn("Histórico JSONL carregado: 1 registros", saida)

    def test_abrir_o_programa_nao_move_copia_nem_apaga_nada(self):
        self.preparar_antigos()
        memoria = self.bytes_de(NOME_MEMORIA)
        fatos = self.bytes_de(NOME_FATOS)
        self.rodar_main([])
        self.assertEqual(self.bytes_de(NOME_MEMORIA), memoria)
        self.assertEqual(self.bytes_de(NOME_FATOS), fatos)
        # A pasta dados/ é criada vazia (para a auditoria); nenhum dado foi copiado.
        self.assertEqual(os.listdir("dados"), [])
        self.assertEqual(
            sorted(os.listdir(".")),
            sorted([NOME_MEMORIA, NOME_FATOS, "dados"]),
        )

    def test_portao_recebe_a_auditoria_em_dados_e_a_pasta_existe(self):
        criar = MagicMock()
        self.rodar_main([], portao=criar)
        self.assertEqual(
            criar.call_args.kwargs["arquivo_auditoria"],
            os.path.abspath(os.path.join("dados", NOME_AUDITORIA)),
        )
        self.assertTrue(os.path.isdir("dados"))

    def test_portao_recebe_a_auditoria_antiga_se_so_ela_existe(self):
        self.escrever(NOME_AUDITORIA, b'{"evento":"antigo"}\n')
        criar = MagicMock()
        saida = self.rodar_main([], portao=criar)
        self.assertEqual(
            criar.call_args.kwargs["arquivo_auditoria"],
            os.path.abspath(NOME_AUDITORIA))
        self.assertFalse(os.path.exists("dados"))
        self.assertIn(NOME_AUDITORIA, saida)  # o aviso cita o arquivo antigo

    def test_auditoria_real_grava_em_dados_sem_falhar_por_falta_da_pasta(self):
        # 'parar' aciona o freio do portão de verdade e ele audita o evento.
        self.rodar_main(["parar"])
        eventos = self.linhas_json(os.path.join("dados", NOME_AUDITORIA))
        self.assertEqual([e["evento"] for e in eventos], ["freio"])
        self.assertFalse(os.path.exists(NOME_AUDITORIA))

    def test_auditoria_real_acrescenta_no_antigo_sem_recriar_nem_apagar(self):
        self.escrever(NOME_AUDITORIA, b'{"evento":"antigo"}\n')
        self.rodar_main(["parar"])
        eventos = self.linhas_json(NOME_AUDITORIA)
        self.assertEqual([e["evento"] for e in eventos], ["antigo", "freio"])
        self.assertFalse(os.path.exists("dados"))

    def test_pasta_dados_impossivel_de_criar_avisa_em_vez_de_quebrar(self):
        self.escrever("dados", b"sou um arquivo, nao uma pasta")
        saida = self.rodar_main([])
        self.assertIn("Não consegui criar a pasta dados/", saida)

    def test_status_mostra_onde_esta_cada_arquivo_sem_mostrar_conteudo(self):
        self.escrever(MEMORY_FILE, SEGREDO.encode())
        self.escrever(NOME_FATOS, SEGREDO.encode())
        saida = self.rodar_main(["status"])
        self.assertIn("Dados:", saida)
        self.assertIn("memória: dados/", saida)
        self.assertIn("fatos: raiz (arquivo antigo", saida)
        # A auditoria só passa a existir quando o portão registra um evento.
        self.assertIn("auditoria: ainda não existe", saida)
        self.assertNotIn(SEGREDO, saida)

    def test_status_de_arquivo_que_ainda_nao_existe(self):
        saida = self.rodar_main(["status"])
        self.assertIn("memória: ainda não existe (será criado em dados/)", saida)
        self.assertIn("experiências: ainda não existe", saida)

    def test_status_avisa_da_copia_antiga_que_nao_e_usada(self):
        self.escrever(MEMORY_FILE, b"novo")
        self.escrever(NOME_MEMORIA, b"antigo")
        saida = self.rodar_main(["status"])
        self.assertIn(
            "memória: dados/ (ainda há uma cópia antiga na raiz, que não é usada)",
            saida,
        )


class TestGitignore(unittest.TestCase):
    def test_dados_fica_fora_do_git_e_os_padroes_antigos_continuam(self):
        raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(raiz, ".gitignore"), encoding="utf-8") as arquivo:
            linhas = arquivo.read().split()
        self.assertIn("dados/", linhas)
        # Durante a migração os arquivos antigos da raiz seguem protegidos.
        for padrao in (
            "quantum_memory*.jsonl", "quantum_facts*.json*",
            "quantum_auditoria*.jsonl", "quantum_experiencias*.jsonl",
        ):
            self.assertIn(padrao, linhas)


if __name__ == "__main__":
    unittest.main()
