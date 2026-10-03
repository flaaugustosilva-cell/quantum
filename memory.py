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
        try:
            with open(self.arquivo, "r", encoding="utf-8") as arquivo:
                for linha in arquivo:
                    if linha.strip():
                        # Converte a linha de texto de volta para um Dicionário Python
                        memoria.append(json.loads(linha))
            self.mensagens = memoria
            return self.mensagens
        except Exception as erro:
            print(f"⚠️ Erro ao carregar histórico: {erro}")
            self.mensagens = []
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
