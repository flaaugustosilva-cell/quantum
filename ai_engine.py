import os
import ollama

# Nova classe de Exceção personalizada
class ErroProvedor(Exception):
    pass

class AIProvider:
    nome = "Provedor"
    modelo = "Nenhum"

    def status(self):
        return {
            "ativo": False,
            "provedor": self.nome,
            "modelo": self.modelo,
            "motivo": "Provedor não configurado."
        }

    def gerar_resposta(self, contexto):
        raise NotImplementedError("Este provedor ainda não possui geração.")


class OllamaProvider(AIProvider):
    nome = "Ollama"
    modelo = "qwen3:0.6b"

    def status(self):
        try:
            modelos = ollama.list()
            nomes = [getattr(m, "model", None) for m in modelos.models if getattr(m, "model", None)]

            if self.modelo in nomes:
                return {"ativo": True, "provedor": self.nome, "modelo": self.modelo, "motivo": "Modelo local disponível."}
            return {"ativo": False, "provedor": self.nome, "modelo": self.modelo, "motivo": "Modelo não encontrado no Ollama."}
        except Exception as erro:
            return {"ativo": False, "provedor": self.nome, "modelo": self.modelo, "motivo": f"Ollama não respondeu: {erro}"}

    def gerar_resposta(self, contexto):
        try:
            resposta = ollama.chat(
                model=self.modelo,
                messages=[{"role": "user", "content": contexto}],
                options={"temperature": 0.3, "num_ctx": 2048}
            )
            return resposta["message"]["content"].strip()
        except Exception as erro:
            # Agora levantamos um erro real em vez de retornar texto
            raise ErroProvedor(f"Falha no provedor local (Ollama): {erro}")


class GeminiProvider(AIProvider):
    nome = "Gemini"
    modelo = "gemini-1.5-flash"

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.client = None
        if not self.api_key:
            return
        try:
            from google import genai
            self.client = genai.Client(api_key=self.api_key)
        except Exception as erro:
            print(f"⚠️️ Gemini não pôde ser inicializado: {erro}")

    def status(self):
        if not self.api_key:
            return {"ativo": False, "provedor": self.nome, "modelo": self.modelo, "motivo": "GEMINI_API_KEY não encontrada."}
        if not self.client:
            return {"ativo": False, "provedor": self.nome, "modelo": self.modelo, "motivo": "Cliente Gemini não disponível."}
        return {"ativo": True, "provedor": self.nome, "modelo": self.modelo, "motivo": "Cliente Gemini configurado."}

    def gerar_resposta(self, contexto):
        if not self.client:
            raise ErroProvedor("Gemini não está disponível (sem chave ou cliente).")
        try:
            response = self.client.models.generate_content(
                model=self.modelo,
                contents=contexto
            )
            if response.text:
                return response.text.strip()
            raise ErroProvedor("O Gemini não retornou texto.")
        except Exception as erro:
            mensagem = str(erro)
            if "429" in mensagem or "Too Many Requests" in mensagem:
                raise ErroProvedor("Gemini retornou HTTP 429 (Limite de requisições).")
            if any(codigo in mensagem for codigo in ["500", "502", "503", "504"]):
                raise ErroProvedor("O servidor Gemini está temporariamente indisponível.")
            raise ErroProvedor(f"Erro no Gemini: {mensagem}")


class AIEngine:
    def __init__(self):
        self.provedores = {"local": OllamaProvider(), "gemini": GeminiProvider()}
        self.provedor_atual = "local"

    def listar_provedores(self):
        return list(self.provedores.keys())

    def selecionar_provedor(self, nome):
        nome = nome.lower()
        if nome not in self.provedores:
            return False
        self.provedor_atual = nome
        return True

    def obter_provedor(self):
        return self.provedores[self.provedor_atual]

    def status(self):
        return self.obter_provedor().status()

    def status_todos(self):
        return {nome: prov.status() for nome, prov in self.provedores.items()}

    def gerar_resposta(self, contexto):
        return self.obter_provedor().gerar_resposta(contexto)