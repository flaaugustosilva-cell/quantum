# Medição da troca entre modelos locais (Item 4a da Ordem Única)

- **Data:** 13/10/2026
- **Ambiente:** Windows 11, Python 3.14.8, 8 GB de RAM, Ollama em CPU
- **Executor:** Flavio (medição no terminal PowerShell via `Measure-Command` e `ollama ps`)
- **Versão:** v1.16.2

## 1. Critério de pronto (pré-fixado)

Troca do modelo na memória RAM/VRAM para responder a uma saudação curta:
- **Limite:** ~15 segundos na máquina com 8 GB de RAM.
- **Regra de decisão:**
  - Se a troca entre `gemma3:1b` (rápido) e `qwen3:1.7b` (padrão) passar de ~15 s: a escolha automática local é **cancelada** (ficando apenas plano B de nuvem e subida local→nuvem).
  - Se a troca for <= 15 s: a escolha automática local é **mantida** para o par viável e avança para o desenho (item 4b).

## 2. Resultados medidos

| Modelo de destino | Partindo de | Tamanho | Tempo de carga + resposta | Status contra o limite (<= 15 s) |
|---|---|---|---|---|
| `gemma3:1b` | `qwen3:1.7b` | 806 MB | **6,56 s** | **Aprovado** (bem abaixo de 15 s) |
| `qwen3:1.7b` | `gemma3:1b` | 1,4 GB | **11,06 s** | **Aprovado** (abaixo de 15 s) |
| `llama3.2:3b` | `qwen3:1.7b` | 2,0 GB | **18,99 s** | Reprovado (> 15 s) |
| `MiniCPM5-2B` (`hf.co/openbmb/MiniCPM5-2B-GGUF:Q4_K_M`) | `llama3.2:3b` | 1,6 GB | **28,99 s** | Reprovado (> 15 s) |
| `gemma4:e2b` | `MiniCPM5-2B` | 4,6 GB | **56,46 s** | Reprovado (> 15 s) |
| `gemma4:e4b` | `gemma4:e2b` | 6,6 GB | **105,76 s** (~1 min 45 s) | Reprovado (> 15 s) |
| `qwen3.5:2b` | `llama3.2:3b` | 2,7 GB | **209,10 s** (~3 min 29 s) | Reprovado (> 15 s) |

## 3. Veredito e conclusões

1. **Escolha automática local FICA aprovada:** O par `gemma3:1b` (rápido) × `qwen3:1.7b` (padrão) atendeu com folga ao critério de corte de 15 s (6,56 s e 11,06 s).
2. **Escopo restrito ao par viável:** Todos os modelos a partir de 2B testados (`llama3.2:3b`, `MiniCPM5-2B`, `gemma4:e2b`, `gemma4:e4b`, `qwen3.5:2b`) ultrapassaram 15 segundos em CPU/8 GB de RAM (chegando a até 3,5 minutos no `qwen3.5:2b`). Portanto, ficam **descartados para troca dinâmica no modo automático local**, que deve alternar unicamente entre `gemma3:1b` e `qwen3:1.7b`.
3. **Próximos passos:** Avançar na ordem de trabalho. Conforme reordenação aprovada no backlog, o item 6 (A2 — proposta de comando) antecede o item 4b (desenho do modo automático).
