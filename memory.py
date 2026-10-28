# -*- coding: utf-8 -*-
import os
import json

from caminhos_dados import caminho_dados, garantir_pasta, resolver_caminho

# T24b: a memória fica em dados/. Se só existir o arquivo antigo na raiz,
# `Memory()` usa o antigo (o main.py avisa); nada é movido nem apagado.
MEMORY_FILE = caminho_dados("quantum_memory.jsonl")
MAX_MENSAGENS_RECENTES = 8

# Estados possíveis da verificação de uma resposta do QUANTUM.
# A verificação indica o grau de confiança, não se a mensagem
# continua pertencendo à conversa.
ESTADOS_VERIFICACAO = {
    "ok",
    "problemas",
    "inconclusivo",
    "indisponivel",
    "resposta_invalida",
    "nao_verificada",
}
ROLES_CONVERSACIONAIS = {"user", "quantum", "system"}


def estado_verificacao(registro):
    """Retorna o estado de verificação do registro, ou None se não houver."""
    estado = registro.get("verificacao")
    if isinstance(estado, str) and estado in ESTADOS_VERIFICACAO:
        return estado
    return None


def eh_conhecimento_verificado(registro):
    """Só respostas com verificação positiva contam como conhecimento confiável."""
    return (
        registro.get("role") == "quantum"
        and estado_verificacao(registro) == "ok"
    )


def eh_mensagem_conversacional(registro):
    """Registros internos (ex.: diagnósticos de verificação) não são conversa."""
    return (
        isinstance(registro, dict)
        and registro.get("role") in ROLES_CONVERSACIONAIS
        and isinstance(registro.get("content"), str)
    )


def selecionar_historico(mensagens, limite=MAX_MENSAGENS_RECENTES):
    """Filtra primeiro e só depois aplica a janela das mensagens recentes."""
    conversa = [
        mensagem for mensagem in mensagens
        if eh_mensagem_conversacional(mensagem)
    ]
    return conversa[-limite:]


class Memory:
    def __init__(self, arquivo=None):
        # Sem `arquivo`: o padrão (dados/, ou o antigo da raiz se for só ele).
        # Com `arquivo` explícito (testes, scripts): usado exatamente como veio.
        self.arquivo = resolver_caminho(MEMORY_FILE) if arquivo is None else arquivo
        self.mensagens = []

    def __len__(self):
        return len(self.mensagens)

    def carregar(self):
        memoria = []
        aviso_emitido = False

        def avisar():
            nonlocal aviso_emitido
            if not aviso_emitido:
                print(
                    "Aviso: nao foi possivel carregar completamente a memoria; "
                    "alguns registros foram ignorados."
                )
                aviso_emitido = True

        try:
            with open(self.arquivo, "rb") as arquivo:
                for numero_linha, linha_bytes in enumerate(arquivo, start=1):
                    if not linha_bytes.strip():
                        continue
                    try:
                        linha = linha_bytes.decode("utf-8")
                        if numero_linha == 1:
                            linha = linha.removeprefix("\ufeff")
                        registro = json.loads(linha)
                        if (
                            not isinstance(registro, dict)
                            or "role" not in registro
                            or "content" not in registro
                        ):
                            raise ValueError("invalid record shape")
                    except Exception:
                        avisar()
                        continue
                    memoria.append(registro)
        except FileNotFoundError:
            pass
        except Exception:
            avisar()
        self.mensagens = memoria
        return self.mensagens

    def adicionar(
        self,
        role,
        content,
        source=None,
        verificacao=None,
        provider=None,
        producer=None,
        rota=None,
        caso_id=None,
    ):
        registro = {"role": role, "content": content}
        if source is not None:
            registro["source"] = source
        if verificacao is not None:
            registro["verificacao"] = verificacao
        if provider is not None:
            registro["provider"] = provider
        if producer is not None:
            registro["producer"] = producer
        if rota is not None:
            registro["rota"] = rota
        if caso_id is not None:
            registro["caso_id"] = caso_id

        try:
            garantir_pasta(self.arquivo)  # só cria dados/ para o caminho padrão
            with open(self.arquivo, "a+b") as arquivo:
                arquivo.seek(0, os.SEEK_END)
                tamanho = arquivo.tell()
                if tamanho:
                    arquivo.seek(-1, os.SEEK_END)
                    if arquivo.read(1) not in (b"\n", b"\r"):
                        arquivo.seek(0, os.SEEK_END)
                        arquivo.write(b"\n")
                arquivo.seek(0, os.SEEK_END)
                linha = json.dumps(registro, ensure_ascii=False).encode("utf-8")
                arquivo.write(linha + b"\n")
        except Exception:
            print("Aviso: nao foi possivel salvar o registro de memoria.")

        self.mensagens.append(registro)

    def recentes(self):
        return selecionar_historico(self.mensagens)
