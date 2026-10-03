import os
import json
import unicodedata
import re
import shutil

from ai_engine import AIEngine, ErroProvedor

# Mudamos para .jsonl
MEMORY_FILE = "quantum_memory.jsonl"
FACTS_FILE = "quantum_facts.json"
MAX_MENSAGENS_RECENTES = 8

SYSTEM_PROMPT = """
Você é o QUANTUM, um assistente científico pessoal.

Regras importantes:
1. Responda em português do Brasil.
2. Seja claro, didático e cientificamente rigoroso.
3. Não invente informações.
4. Quando não souber algo, diga claramente que não sabe.
5. Não trate uma hipótese como fato.
6. Diferencie modelos simplificados de explicações modernas.
7. Evite respostas excessivamente longas quando uma resposta curta for suficiente.
8. Use boa gramática e ortografia.
9. Não invente informações sobre o usuário.
10. Quando informações da memória forem fornecidas pelo sistema, use-as como fatos conhecidos.
"""

# ============================================================
# MEMÓRIA DE TEXTO (Agora em formato JSONL)
# ============================================================

def carregar_memoria():
    if not os.path.exists(MEMORY_FILE):
        return []
    
    memoria = []
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as arquivo:
            for linha in arquivo:
                if linha.strip():
                    # Converte a linha de texto de volta para um Dicionário Python
                    memoria.append(json.loads(linha))
        return memoria
    except Exception as erro:
        print(f"⚠️ Erro ao carregar histórico: {erro}")
        return []

def salvar_memoria(role, content):
    try:
        with open(MEMORY_FILE, "a", encoding="utf-8") as arquivo:
            # Salva como {"role": "...", "content": "..."} na mesma linha
            registro = {"role": role, "content": content}
            json.dump(registro, arquivo, ensure_ascii=False)
            arquivo.write("\n")
    except Exception as erro:
        print(f"⚠️ Erro ao salvar histórico: {erro}")

def obter_mensagens_recentes(memoria):
    return memoria[-MAX_MENSAGENS_RECENTES:]

# ============================================================
# MEMÓRIA ESTRUTURADA
# ============================================================

def carregar_fatos():
    if not os.path.exists(FACTS_FILE):
        return {"usuario": {}, "quantum": {"nome": "QUANTUM"}}
    try:
        with open(FACTS_FILE, "r", encoding="utf-8") as arquivo:
            fatos = json.load(arquivo)
            
        if "usuario" not in fatos: fatos["usuario"] = {}
        if "quantum" not in fatos: fatos["quantum"] = {"nome": "QUANTUM"}
        return fatos
    except Exception as erro:
        print(f"⚠️ Erro ao carregar fatos: {erro}")
        return {"usuario": {}, "quantum": {"nome": "QUANTUM"}}

def salvar_fatos(fatos):
    try:
        # Cria um backup seguro antes de sobrescrever
        if os.path.exists(FACTS_FILE):
            shutil.copy(FACTS_FILE, FACTS_FILE + ".bak")
            
        with open(FACTS_FILE, "w", encoding="utf-8") as arquivo:
            json.dump(fatos, arquivo, ensure_ascii=False, indent=4)
    except Exception as erro:
        print(f"⚠️ Erro ao salvar fatos: {erro}")

# ============================================================
# EXTRAÇÃO DE FATOS
# ============================================================

def atualizar_fatos(texto, fatos):
    texto_limpo = texto.strip()
    texto_normalizado = normalizar_texto(texto_limpo)

    # Removido "sou ", pois quebrava a lógica de nomes.
    prefixos = ["meu nome e ", "me chamo ", "eu me chamo "]

    for prefixo in prefixos:
        if texto_normalizado.startswith(prefixo):
            inicio = len(prefixo)
            nome = texto_limpo[inicio:].strip()
            if nome:
                nome = nome.rstrip(".!?").strip()
                if nome:
                    fatos["usuario"]["nome"] = nome
                    salvar_fatos(fatos)
                    return True
    return False

# ============================================================
# NORMALIZAÇÃO E REGEX
# ============================================================

def normalizar_texto(texto):
    texto = texto.lower().strip()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    for c in "?!.,;:": texto = texto.replace(c, "")
    return " ".join(texto.split())

def identificar_intencao(texto):
    texto_normalizado = normalizar_texto(texto)
    
    # Uso de REGEX: \b garante que é a palavra inteira. 
    # O operador | significa "OU". Isso captura centenas de variações de forma limpa.
    padrao_nome = r'\b(meu nome|me chamo|quem sou eu|quem eu sou|sabe meu nome|fala meu nome|diz meu nome|me chama)\b'
    
    if re.search(padrao_nome, texto_normalizado):
        return "perguntar_nome"

    return None

def responder_com_memoria(intencao, fatos):
    if intencao == "perguntar_nome":
        nome = fatos.get("usuario", {}).get("nome")
        if nome: return f"Seu nome é {nome}."
        return "Ainda não sei seu nome."
    return None

# ============================================================
# CONTEXTO PARA O MODELO
# ============================================================

def preparar_contexto(texto_usuario, fatos, memoria):
    nome_usuario = fatos.get("usuario", {}).get("nome", "desconhecido")
    nome_quantum = fatos.get("quantum", {}).get("nome", "QUANTUM")

    contexto = SYSTEM_PROMPT + "\n\n"
    contexto += "MEMÓRIA ESTRUTURADA:\n"
    contexto += f"- Nome do usuário: {nome_usuario}\n"
    contexto += f"- Nome do assistente: {nome_quantum}\n\n"

    contexto += "HISTÓRICO RECENTE:\n"
    mensagens_recentes = obter_mensagens_recentes(memoria)
    
    if mensagens_recentes:
        for msg in mensagens_recentes:
            # Transformamos role "user" em "Usuário" para o Qwen entender melhor
            papel = "Usuário" if msg["role"] == "user" else "QUANTUM" if msg["role"] == "quantum" else "Sistema"
            contexto += f"- {papel}: {msg['content']}\n"
    else:
        contexto += "- Nenhuma mensagem anterior.\n"

    contexto += "\nAGORA RESPONDA A MENSAGEM ATUAL DO USUÁRIO:\n"
    contexto += f"Usuário: {texto_usuario}\n"
    contexto += "QUANTUM: "

    return contexto

# ============================================================
# STATUS E COMANDOS (Mantidos iguais)
# ============================================================

def mostrar_status(engine):
    status = engine.status()
    print("\n--- STATUS ---")
    print(f"Provedor: {status['provedor']}\nModelo: {status['modelo']}\nAtivo: {status['ativo']}\nMotivo: {status['motivo']}")
    print("--------------\n")

def mostrar_provedores(engine):
    print("\n--- PROVEDORES ---")
    for nome, status in engine.status_todos().items():
        estado = "ATIVO" if status["ativo"] else "INATIVO"
        print(f"{nome}: {estado}\n  Modelo: {status['modelo']}\n  Motivo: {status['motivo']}")
    print("------------------\n")

def mostrar_fatos(fatos):
    print("\n--- MEMÓRIA ESTRUTURADA ---")
    print("Usuário:")
    for c, v in fatos.get("usuario", {}).items(): print(f"  {c}: {v}")
    if not fatos.get("usuario"): print("  Nenhum fato.")
    print("\nQUANTUM:")
    for c, v in fatos.get("quantum", {}).items(): print(f"  {c}: {v}")
    print("---------------------------\n")

def trocar_provedor(engine, nome):
    if engine.selecionar_provedor(nome):
        status = engine.status()
        print(f"\n✓ Provedor alterado para: {status['provedor']}\n✓ Modelo: {status['modelo']}\n")
    else:
        print(f"\n⚠️ Provedor '{nome}' não encontrado.\n")

# ============================================================
# INÍCIO
# ============================================================

def main():
    print("=" * 50)
    print("QUANTUM v1.1.6 - Stable Memory")
    print("=" * 50)

    memoria = carregar_memoria()
    fatos = carregar_fatos()

    print(f"✓ Histórico JSONL carregado: {len(memoria)} registros")
    total_fatos = sum(len(valor) for valor in fatos.values() if isinstance(valor, dict))
    print(f"✓ Memória estruturada carregada: {total_fatos} fatos")

    engine = AIEngine()
    status = engine.status()
    print(f"✓ Provedor inicial: {status['provedor']} ({status['modelo']})")
    print("✓ AI Engine carregado.\n")

    print("Digite 'sair' para encerrar.")
    print("Comandos: status, provedores, fatos, usar local, usar gemini\n")

    while True:
        try:
            entrada = input("Você: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nQUANTUM encerrado.")
            break

        if not entrada: continue
        if entrada.lower() == "sair":
            print("\nQUANTUM encerrado.")
            break

        # Comandos do sistema
        cmd = entrada.lower()
        if cmd == "status": mostrar_status(engine); continue
        if cmd == "provedores": mostrar_provedores(engine); continue
        if cmd == "fatos": mostrar_fatos(fatos); continue
        if cmd == "usar local": trocar_provedor(engine, "local"); continue
        if cmd == "usar gemini": trocar_provedor(engine, "gemini"); continue

        # Atualizar memória estruturada
        if atualizar_fatos(entrada, fatos):
            nome = fatos["usuario"]["nome"]
            msg = f"Entendido. Vou lembrar que seu nome é {nome}."
            print(f"QUANTUM: {msg}")
            # Salva ação de sistema na memória
            salvar_memoria("system", f"Usuário definiu o nome como {nome}.")
            memoria.append({"role": "system", "content": f"Usuário definiu o nome como {nome}."})
            continue

        # Intenção Determinística (Sem chamar o modelo)
        intencao = identificar_intencao(entrada)
        if intencao:
            resposta = responder_com_memoria(intencao, fatos)
            print(f"QUANTUM: {resposta}")
            salvar_memoria("user", entrada)
            salvar_memoria("quantum", resposta)
            memoria.append({"role": "user", "content": entrada})
            memoria.append({"role": "quantum", "content": resposta})
            continue

        # Geração com Modelo de IA
        contexto = preparar_contexto(entrada, fatos, memoria)
        
        try:
            resposta = engine.gerar_resposta(contexto)
        except ErroProvedor as erro:
            # Captura a exceção personalizada, mostra e reinicia o loop
            # NÃO salva a mensagem no histórico.
            print(f"\n⚠️ {erro}\n")
            continue

        print(f"\nQUANTUM: {resposta}\n")

        # Salva histórico apenas se houve sucesso
        salvar_memoria("user", entrada)
        salvar_memoria("quantum", resposta)
        memoria.append({"role": "user", "content": entrada})
        memoria.append({"role": "quantum", "content": resposta})

if __name__ == "__main__":
    main()