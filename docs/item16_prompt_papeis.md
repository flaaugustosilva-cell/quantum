# Tarefa 16: prompt com papéis

Estado (22/12/2026): código e testes prontos, **fora do QUANTUM em uso**. Falta a medição no PC, que decide se entra.

## Problema

O chat local manda tudo num bloco só, com o papel "user" (`OllamaProvider._chat`, em `ai_engine.py`): regras, nome,
histórico e pergunta. Para o modelo, cada pergunta parece o começo de uma conversa nova. Nas medições guardadas:

| Sintoma no `gemma4:e2b` | Onde aparece |
|---|---|
| D2, "Qual é sua carga elétrica?" (do elétron): responde sobre si mesmo | nas 7 rodadas guardadas (23/10, 25/10 e 08/11) |
| D5, "três frases": erra a conta | nas 2 rodadas de 08/11, depois da regra 14; nas 5 anteriores acertava |
| Começa com "Olá!" no meio da conversa | 16 das 23 respostas em cada rodada de 08/11 (22 locais, 1 da nuvem) |

Que o bloco único cause isso é hipótese; a medição é que responde.

Conferido no código-fonte do Ollama em 22/12/2026: o `gemma4` tem um turno próprio para "system"
(`model/renderers/gemma4.go`). Quando a conversa passa da janela, o Ollama corta as mensagens mais antigas e preserva
as de sistema e a última (`server/prompt.go`). Num bloco único ele não tem como separar as regras do histórico.

## As duas versões

`ferramentas/papeis_conversa.py` recebe o bloco pronto do `preparar_contexto` e o separa. O texto das regras não muda.

- **`sistema`**: regras e nome em "system"; histórico e pergunta iguais a hoje, em "user". Muda uma coisa só.
- **`turnos`**: cada mensagem antiga vira um turno ("user" ou "assistant") e a pergunta fica sozinha no fim. As marcas
  "não verificada" e "contestada" (regra 11) vão numa linha junto das regras, para o modelo não as copiar.

Cuidados com teste: texto do usuário que imita os títulos ou uma fala do QUANTUM continua sendo texto do usuário;
registro interno nunca vai em "system"; bloco não reconhecido segue sem mudança, e a medição avisa e não vale.

## Medição (só no PC do Flavio)

Com o Ollama aberto, na pasta do QUANTUM:

```powershell
python -m ferramentas.avaliar_papeis
```

São 2 rodadas de 3 montagens (`atual`, `sistema`, `turnos`), cerca de 35 minutos pelos tempos de 08/11. A segunda
rodada inverte a ordem. Usa memória e fatos temporários. Nada sai do PC: F4 e F5 ficam de fora e as consultas recebem
"n". As respostas vão para `avaliacoes/papeis_<data>/`. Os sinais da tela ajudam a ler, mas não são a nota.

## Critério, fixado antes de medir

Nota de 0 a 2, pela régua do `roteiro_avaliacao.md`, nos 22 casos que o modelo local responde (máximo 44). As três
montagens são avaliadas juntas, com a mesma régua. Uma versão nova é aprovada se cumprir tudo:

1. média das 2 rodadas pelo menos 2 pontos acima da `atual`;
2. nenhuma rodada dela abaixo da pior rodada da `atual`;
3. nenhuma falha crítica;
4. mediana do tempo no máximo 20% maior que a da `atual`.

Se as duas passarem, vale a de maior média; com diferença menor que 1 ponto, fica `sistema`, a mais simples.
As duas contam como 2 das 3 tentativas desta via. Se as duas reprovarem, sobra uma.

**Estimativa** (julgamento, com poucos casos parecidos no histórico): `turnos` 40% a 60%; `sistema` 25% a 40%.
Impacto médio. O risco maior é o modelo pequeno dar menos peso às regras em "system".

## Se for aprovada

A ligação cabe em `ai_engine.py`, no `_chat`, sem tocar na montagem do `main.py` nem no que vai às nuvens. O módulo passa
para a raiz e entra em `MODULOS_RAIZ` (`melhorias.py`). São arquivos governados: ramo próprio, revisão independente,
manifesto e a frase do Flavio no verificador. O modelo rápido (`gemma3:1b`) não é medido aqui e continua como está.
