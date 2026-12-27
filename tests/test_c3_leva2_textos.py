"""C3 Leva 2: textos do grupo B (trechos que governam o sistema) em tom de conversa.

Só o TEXTO mudou. Estes testes guardam que cada aviso de privacidade reescrito ainda
cita todas as garantias do texto antigo (o que vai, para onde, o que fica de fora,
quando é pulado e como desligar), que o freio ainda diz o que faz e que a simulação
do modo automático diz a verdade sobre o que é enviado. Desenho:
docs/c3_conversa_natural.md (seções 2-B, 3-D5, 4 e 5).
"""
import re
import unittest
from unittest.mock import Mock, patch

import main
from main import CanalColetor, usar_canal
from caso_recente import SITUACAO_OK, Caso
from registro_casos import REGISTRO_LIMITE


def capturar(funcao, *args, **kwargs):
    canal = CanalColetor()
    with usar_canal(canal):
        funcao(*args, **kwargs)
    return canal.texto()


def sem_quebras(texto):
    return re.sub(r"\s+", " ", texto)


class AvisoDaVerificacaoCruzada(unittest.TestCase):
    def aviso(self, provedor):
        engine = Mock()
        engine.provedor_atual = provedor
        estado = main.EstadoVerificacao(ligada=True)
        return capturar(main.avisar_verificacao, engine, estado), engine, estado

    def test_cada_garantia_continua_escrita(self):
        for provedor, destino in (("ollama_nuvem", "ao Groq"), ("groq", "ao Ollama Cloud")):
            with self.subTest(provedor=provedor):
                texto = sem_quebras(self.aviso(provedor)[0])
                self.assertIn("ℹ️", texto)
                # o que vai e para onde
                self.assertIn("sua pergunta e a resposta", texto)
                self.assertIn(destino, texto)
                # o que fica de fora
                self.assertIn("O histórico da conversa não vai junto", texto)
                # quando é pulado
                self.assertIn("seu nome ou seus fatos salvos", texto)
                self.assertIn("se você disser seu nome na pergunta", texto)
                self.assertIn("ou o tiver dito há pouco nesta nuvem", texto)
                for dado in ("CPF", "e-mail", "telefone", "chave", "caminho"):
                    self.assertIn(dado, texto)
                # como desligar
                self.assertIn("'verificar desligado'", texto)

    def test_continua_uma_vez_por_provedor(self):
        _, engine, estado = self.aviso("groq")
        self.assertEqual(capturar(main.avisar_verificacao, engine, estado), "")


class AvisoDoPlanoB(unittest.TestCase):
    def test_cada_garantia_continua_escrita(self):
        estado = main.EstadoVerificacao(ligada=True)
        texto = sem_quebras(capturar(main.avisar_plano_b, estado))
        self.assertIn("Plano B", texto)
        # quando entra e o que vai
        for motivo in ("limite de uso", "créditos", "servidor fora do ar", "demora"):
            self.assertIn(motivo, texto)
        self.assertIn("mando a sua pergunta atual", texto)
        self.assertIn("para a outra nuvem", texto)
        self.assertIn("sem o histórico da nuvem atual", texto)
        self.assertIn("só reaproveita o que já tinha recebido de você antes", texto)
        # quando não entra
        self.assertIn("modo local", texto)
        self.assertIn("'verificar desligado'", texto)
        self.assertIn("seu nome, seus fatos ou um dado sensível", texto)
        self.assertIn("(CPF, e-mail, telefone, chave, caminho)", texto)
        # uma vez por sessão
        self.assertIn("só desta vez nesta sessão", texto)
        self.assertEqual(capturar(main.avisar_plano_b, estado), "")


class FreioEMotivos(unittest.TestCase):
    def test_freio_diz_o_que_faz(self):
        texto = sem_quebras(main.MSG_FREIO)
        self.assertEqual(texto.count("Freio acionado"), 1)
        self.assertIn("o portão de autorização recusa toda ação", texto)
        self.assertIn("até você reiniciar o QUANTUM", texto)
        # 02.1 (revisão do Flavio, ponto 3): com o freio, o chat não vai mais à nuvem.
        self.assertIn("As conversas continuam funcionando no modo local", texto)
        self.assertIn("nada mais vai para a nuvem", texto)
        self.assertNotIn("normalmente", texto)

    def test_pesquisa_irrelevante_mantem_motivo_palavras_e_a_promessa_de_nao_concluir(self):
        texto = sem_quebras(main.mensagem_pesquisa_irrelevante(
            {"chaves": ["polit", "brasi"], "motivo": "só 0 de 3 resultados têm relação"}
        ))
        self.assertIn("A pesquisa não trouxe material relevante", texto)
        self.assertIn("só 0 de 3 resultados têm relação", texto)
        self.assertIn("Palavras conferidas: polit, brasi.", texto)
        self.assertIn("não vou analisar nem tirar conclusão", texto)

    def test_sem_cobertura_mantem_as_palavras(self):
        texto = main.mensagem_sem_cobertura({"sem_cobertura": ["mundo"]})
        self.assertIn("Nenhuma fonte trata de: mundo", texto)

    def test_limites_dos_registros_dizem_que_nada_foi_apagado(self):
        nucleo = main.Nucleo.__new__(main.Nucleo)
        nucleo.ultimo_caso = Caso("pesquisar", "x", SITUACAO_OK)
        nucleo._avisos_registro_casos = set()
        with patch.object(main, "registrar_evento", return_value=REGISTRO_LIMITE), \
                patch.object(main, "escrever") as escrever:
            nucleo._gravar_evento_caso("consulta")
        texto = sem_quebras(escrever.call_args.args[0])
        self.assertIn("chegou ao limite de tamanho", texto)
        self.assertIn("Nada do que já estava guardado foi apagado", texto)

    def test_limites_de_rotas_e_medidas_tambem_dizem_que_nada_foi_apagado(self):
        nucleo = main.Nucleo.__new__(main.Nucleo)
        nucleo._avisos_registro_rotas = set()
        nucleo._avisos_registro_medidas = set()
        nucleo._banco_casos_c2 = None
        with patch.object(main.registro_rotas, "registrar_evento",
                          return_value=main.registro_rotas.REGISTRO_LIMITE), \
                patch.object(main.registro_medidas, "montar_medida", return_value={"x": 1}), \
                patch.object(main.registro_medidas, "registrar_medida",
                             return_value=main.registro_medidas.REGISTRO_LIMITE), \
                patch.object(main, "escrever") as escrever:
            nucleo._gravar_evento_rota({"x": 1})
            nucleo._gravar_medida(1.0, {})
        textos = [sem_quebras(chamada.args[0]) for chamada in escrever.call_args_list]
        self.assertEqual(len(textos), 2)
        for texto in textos:
            self.assertIn("chegou ao limite de tamanho", texto)
            self.assertIn("Nada do que já estava guardado foi apagado", texto)

    def test_fonte_pelo_nome_diz_como_tentar_de_novo(self):
        for fonte in ("wikipedia", "artigos"):
            with self.subTest(fonte=fonte):
                texto = capturar(main.consultar_fonte_cientifica, fonte, "")
                self.assertIn(f"'{fonte} efeito fotoelétrico'", texto)


class TextosNoCodigo(unittest.TestCase):
    """Conferências no texto do main.py e do caminho_modelo.py (5c) para trechos difíceis de exercitar sozinhos."""

    @classmethod
    def setUpClass(cls):
        cls.codigo = ""
        for nome in ("main.py", "caminho_modelo.py"):
            with open(nome, encoding="utf-8") as arquivo:
                cls.codigo += arquivo.read()

    def test_simulacao_do_modo_automatico_diz_que_o_prompt_fixo_tambem_vai(self):
        # O envio real é `montar_prompt_nuvem(pergunta)`: regras fixas + a pergunta.
        self.assertIn("dentro do prompt fixo do", self.codigo)
        self.assertIn("(as regras de sempre, sem nada seu): sem histórico, ", self.codigo)
        self.assertNotIn("Enviaria só a pergunta «{pergunta}»", self.codigo)

    def test_simulacao_padrao_do_modulo_diz_a_verdade_sobre_o_que_vai(self):
        # Mesma garantia, agora na simulação padrão de `modo_automatico.py`.
        import modo_automatico

        ferramenta = modo_automatico.criar_ferramenta_subir_modo_automatico()
        texto = sem_quebras(ferramenta.simular("a" * 64))
        self.assertIn("Enviaria a pergunta atual (SHA-256 aaaaaaaaaaaa…)", texto)
        self.assertIn("dentro do prompt fixo do QUANTUM", texto)
        self.assertIn("sem histórico, sem fatos e sem seu nome.", texto)
        self.assertNotIn("Enviaria só a pergunta", texto)

    def test_mensagem_do_nome_continua_com_vou_lembrar(self):
        self.assertIn("Vou lembrar que seu nome é {nome}.", self.codigo)

    def test_planejador_continua_citando_o_motivo(self):
        self.assertIn("({resultado.motivo})", self.codigo)

    def test_verificacao_pulada_continua_com_a_moldura_que_o_p3_confere(self):
        self.assertIn("ℹ️ Não pedi a conferência de outra nuvem: ", self.codigo)
        self.assertIn("{TEXTO_VERIFICACAO_PULADA[motivo_pulo]}. ", self.codigo)
        self.assertIn("Não mandei nada para lá.", self.codigo)


if __name__ == "__main__":
    unittest.main()
