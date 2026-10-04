# -*- coding: utf-8 -*-
import os
import json

MEMORY_FILE = "quantum_memory.jsonl"
MAX_MENSAGENS_RECENTES = 8


class Memory:
    def __init__(self, arquivo=MEMORY_FILE):
        self.arquivo = arquivo
        self.mensagens = []

    def __len__(self):
        return len(self.mensagens)

    def carregar(self):
        if not os.path.exists(self.arquivo):
            self.mensagens = []
            return self.mensagens

        memoria = []
        with open(self.arquivo, "rb") as arquivo:
            for numero_linha, linha_bytes in enumerate(arquivo, start=1):
                if not linha_bytes.strip():
                    continue
                try:
                    linha = linha_bytes.decode("utf-8")
                except UnicodeDecodeError:
                    print(
                        f"⚠️ Linha {numero_linha} do histórico inválida; "
                        "ignorada."
                    )
                    continue

                if numero_linha == 1:
                    linha = linha.removeprefix("\ufeff")
                try:
                    registro = json.loads(linha)
                except json.JSONDecodeError:
                    print(
                        f"⚠️ Linha {numero_linha} do histórico inválida; "
                        "ignorada."
                    )
                    continue

                if (
                    not isinstance(registro, dict)
                    or "role" not in registro
                    or "content" not in registro
                ):
                    print(
                        f"⚠️ Linha {numero_linha} do histórico inválida; "
                        "ignorada."
                    )
                    continue
                memoria.append(registro)

        self.mensagens = memoria
        return self.mensagens

    def adicionar(self, role, content):
        try:
            with open(self.arquivo, "a", encoding="utf-8") as arquivo:
                # Salva como {"role": "...", "content": "..."} na mesma linha
                registro = {"role": role, "content": content}
                json.dump(registro, arquivo, ensure_ascii=False)
                arquivo.write("\n")
        except Exception as erro:
            print(f"⚠️ Erro ao salvar histórico: {erro}")

        self.mensagens.append({"role": role, "content": content})

    def recentes(self):
        return self.mensagens[-MAX_MENSAGENS_RECENTES:]
