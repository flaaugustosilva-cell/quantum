# Ambiente e regras de colaboração (versão completa)

Texto originário do `PROJETO.md` (tarefa 3 da Ordem única, 15/11/2026): é a versão completa de "O que é", "Ambiente" e "Regras de colaboração". O `PROJETO.md` guarda o resumo. Documento que governa o sistema: só muda por tarefa pedida pelo Flavio e revisada.

## O que é

O QUANTUM é um assistente científico pessoal em Python, de linha de comando,
feito pelo Flavio (estudante de Licenciatura em Ciências da Natureza e
programador iniciante). Responde em português do Brasil, com rigor científico.

Objetivo de longo prazo: um assistente com memória e ferramentas, que pesquise,
calcule e, no futuro, automatize tarefas. **Por enquanto, nada de autonomia:**
o QUANTUM não executa código, comandos nem altera arquivos do usuário.
Única exceção, aprovada pelo Flavio em 30/10/2026 (T29, v1.46.0): `criar nota <nome>` cria um arquivo
novo em `notas/`, com o texto que ele digita e só depois do `sim` digitado (ver "Criar nota").

A visão de longo prazo (degraus de evolução, travas de segurança e princípios
de conhecimento amplo, como decolonialidade dos saberes, ética e diversidade
de fontes) está no `BACKLOG-REFERENCIA.md`, seções "Roteiro de longo prazo" e "Princípios
de conhecimento amplo". Ela orienta, mas não antecipa etapas.

## Ambiente

- Windows 11, PowerShell, VS Code, ambiente virtual em `.venv`
- **Python 3.14.8**
- Notebook com Intel i5-1135G7 e 8 GB de RAM
- Modelo local via Ollama: `gemma4:e2b` (padrão e modelo inteligente desde 16/10: 43/52 no roteiro, sem falha crítica, 20,1 s por resposta com pensamento desligado) e `gemma3:1b` (modelo rápido: 31/52, 7,9 s, sem pensamento). No modo local (sem `usar automatico` e sem `usar modelo <nome>` fixo), o QUANTUM escolhe automaticamente `gemma3:1b` apenas para saudação curta e definição curta ("o que é X?", até 8 palavras) e `gemma4:e2b` para todo o resto, mostrando na tela qual modelo respondeu. Todos os outros modelos locais (`qwen3:4b`, `phi4-mini`, `qwen3:0.6b`, `qwen3:1.7b`, `llama3.2:3b`, `gemma4:e4b`, `minicpm5:2b` e `qwen3.5:2b`) foram descartados.
- Nuvem principal: Ollama Cloud (mesma biblioteca `ollama`, endereço `https://ollama.com`), chave em `OLLAMA_API_KEY`, modelo `gemma4:31b` (trocável pela variável `OLLAMA_NUVEM_MODELO`). Plano grátis: 1 pedido por vez, créditos que renovam todo mês; a Ollama declara que não registra nem treina com os dados
- Segunda nuvem: Groq `openai/gpt-oss-120b` (formato OpenAI, via `httpx`), chave em `GROQ_API_KEY`, modelo trocável por `GROQ_MODELO`. Plano grátis: 30 pedidos/min, 1.000/dia, 8 mil tokens/min
- Gemini e Mistral foram removidos na T18b (planos grátis podem treinar com os dados). Se ainda houver `GEMINI_API_KEY` ou `MISTRAL_API_KEY` no Windows, o QUANTUM as ignora: apague-as
- As chaves ficam em variáveis de ambiente, nunca no código
- Dependências em `requirements.txt` (`ollama`, `httpx`, `psutil`); instalar com `pip install -r requirements.txt` (ou, para fixar também as indiretas, `requirements-lock.txt`, T31 Leva 3)
- Pesquisa web: Tavily, com a chave em `TAVILY_API_KEY` (sem ela, a pesquisa avisa que não há serviço e nada é enviado)

## Regras de colaboração (obrigatórias)

1. **Explique de forma simples.** O Flavio está aprendendo.
2. **Uma grande atualização por rodada.** Codex e Claude se alternam. Audite somente as atualizações e agrupe tarefas relacionadas do `BACKLOG.md` em passos testáveis. Siga `docs/regras/rodadas.md`.
3. **Toda tarefa vem com testes** (`unittest`) que falham se a mudança for
   desfeita.
4. **Nunca use `eval`, `exec`, `subprocess`, `os.system`** ou qualquer
   execução dinâmica de código no QUANTUM.
5. **Nunca coloque chaves, tokens ou senhas no código**, em testes ou em logs.
   Nunca imprima o valor de `TAVILY_API_KEY`, `OLLAMA_API_KEY`
   nem `GROQ_API_KEY`.
6. **Compatível com Windows e Python 3.14.8.** Use `encoding="utf-8"` ao abrir
   arquivos de texto.
7. **Aponte problemas diretamente.** Se a tarefa pedir algo arriscado ou
   mal pensado, diga antes de implementar.
8. **Não altere** `quantum_memory.jsonl`, `quantum_facts.json` nem os backups
   deles, nem nada dentro da pasta `dados/` (onde eles ficam desde a T24b). São
   dados pessoais do Flavio e estão fora do Git. **Também não leia nem liste a pasta `biblioteca/`**
   (arquivos pessoais lidos só pelo comando `biblioteca`; agentes de código não a abrem; v1.32.0).

## Como testar

```powershell
python -m unittest discover -s tests -t . -v
```

Todos os testes precisam passar. Os testes **não** usam rede nem Ollama
(tudo é simulado). `tests.abrir_nucleo` simula a consulta de estado do provedor
local, e `tests.sentinela_rede` bloqueia e verifica qualquer `socket.connect`.
Para avaliar a qualidade das respostas, use o
`roteiro_avaliacao.md` rodando `python main.py` de verdade.
