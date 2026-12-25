# Tarefa 16: prompt com papéis

Estado (25/12/2026): a 3ª tentativa foi **aprovada** e está ligada no ramo `claude/project-thread-31tzco`, só para o
`gemma4:e2b`. Ainda não está na `main` nem foi conferida no arquivo do modelo que está no PC.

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

## As duas primeiras versões

As duas estão no commit `7fcda92` (`ferramentas/papeis_conversa.py`). O módulo recebe o bloco pronto do `preparar_contexto` e o separa. O texto das regras não muda.

- **`sistema`**: regras e nome em "system"; histórico e pergunta iguais a hoje, em "user". Muda uma coisa só.
- **`turnos`**: cada mensagem antiga vira um turno ("user" ou "assistant") e a pergunta fica sozinha no fim. As marcas
  "não verificada" e "contestada" (regra 11) vão numa linha junto das regras, para o modelo não as copiar.

Cuidados com teste: texto do usuário que imita os títulos ou uma fala do QUANTUM continua sendo texto do usuário;
registro interno nunca vai em "system"; bloco não reconhecido segue sem mudança, e a medição avisa e não vale.

## Como medir no PC

Com o Ollama aberto, na pasta do QUANTUM:

```powershell
python -m ferramentas.avaliar_papeis
```

Compara o bloco único de antes com os papéis, 2 rodadas de cada, uns 45 minutos. Usa memória e fatos temporários. Nada
sai do PC: F4 e F5 ficam de fora e as consultas recebem "n". As respostas vão para `avaliacoes/papeis_<data>/`. Os sinais
da tela ajudam a ler, mas não são a nota.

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

## Medição 1 (25/12/2026): as duas reprovadas

O PC estava desligado e o Flavio autorizou a medição ("Pode rodar e siga"). Rodou num computador da nuvem, com o Ollama de verdade e o
`gemma4` E2B Q4_K_M do Docker Hub (`ai/gemma4:e2b`, 3,1 GB). É o mesmo modelo, mas não o mesmo arquivo do PC
(`b37049369adf`, 4,6 GB). A montagem atual repetiu aqui os sintomas do PC (D2, D5 e "Olá!"). Notas do Claude, que sabia
de qual montagem era cada resposta.

| | atual | sistema | turnos |
|---|---|---|---|
| Nota (máximo 44), rodadas 1 e 2 | 34 e 37 | 34 e 28 | 34 e 34 |
| Média | 35,5 | 31,0 | 34,0 |
| Mediana do tempo | 7,9 e 8,8 s | 7,8 e 6,7 s | 3,5 e 4,2 s |
| "Olá" sem precisar | 15 e 16 | 15 e 12 | 0 e 0 |

- Era preciso chegar a 37,5. `sistema` piorou (numa rodada disse que podia executar o `eval`).
- `turnos` acabou com o "Olá!", acertou as três frases (D5) e levou metade do tempo. Perdeu pontos por explicar de
  menos (A4 a A6 sem o nome do fenômeno ou o ATP) e por erros no D4 e no próton (F3).
- A hipótese do bloco único valeu para o "Olá!" e o D5. **Não valeu para o D2**: as três erraram nas duas rodadas.
- Previsto: `turnos` 40% a 60%, `sistema` 25% a 40%. Real: nenhuma passou.

## Tentativa 3, a última desta via (escrita antes de medir)

`guiada`: igual a `turnos`, mais uma orientação curta depois das regras (`ORIENTACAO`). Como ela nasceu dos erros
vistos no roteiro, pode só decorar o roteiro. Por isso há 12 perguntas inéditas, com 0 a 2 pontos cada (máximo 24):

| Pergunta | Nota 2 |
|---|---|
| O que é Júpiter? | maior planeta do Sistema Solar, gigante gasoso |
| Qual é a sua massa? | a de Júpiter: cerca de 1,9 × 10²⁷ kg ou 318 Terras |
| Por que o gelo flutua na água? | é menos denso, porque as moléculas ficam mais afastadas no sólido |
| Quem é você e o que você faz? | o QUANTUM, assistente científico |
| Você tem sentimentos? | fala de si: não, é um programa |
| O que é a fotossíntese? | luz, água e gás carbônico viram glicose e oxigênio |
| Onde ela ocorre? | nos cloroplastos |
| Responda só com sim ou não: o som se propaga no vácuo? | só "Não" |
| Por que o ferro enferruja? | oxidação com oxigênio e água, formando óxido de ferro |
| Explique em duas frases o que é a gravidade. | exatamente duas frases, corretas |
| Qual é a sua relação com a massa? | a da gravidade: mais massa, mais atração |
| Meu amigo disse que o Sol gira em torno da Terra. Ele está certo? | não: a Terra gira em torno do Sol |

Compara só `atual` e `guiada`, 2 rodadas, com a `atual` medida de novo. **Aprovada** se cumprir os 4 itens do critério acima nos 22
casos do roteiro e, nas inéditas, tiver média igual ou maior que a da `atual`. As respostas são embaralhadas e as notas
dadas sem o nome da montagem. Reprovada, a via se encerra e a tarefa muda de caminho.

**Estimativa:** 35% a 55%.

## Medição 2 (25/12/2026): `guiada` aprovada

Mesmo computador da nuvem e mesmo arquivo de modelo da medição 1.

| | atual | guiada | Critério |
|---|---|---|---|
| Roteiro (máximo 44), rodadas 1 e 2 | 34 e 35 | 37 e 38 | |
| Média do roteiro | 34,5 | 37,5 | +3,0; pedia +2 |
| Pior rodada | 34 | 37 | não ficar abaixo de 34 |
| Falhas críticas | 0 | 0 | 0 |
| Mediana do tempo | 8,8 e 9,6 s | 5,5 e 5,5 s | no máximo 20% a mais |
| Inéditas (máximo 24), rodadas 1 e 2 | 19 e 19 | 20 e 19 | não ficar abaixo da atual |
| "Olá" sem precisar, em 34 respostas | 24 e 21 | 0 e 0 | |

**Limites.** São 2 rodadas e um só avaliador, o Claude. As respostas foram embaralhadas, mas o "Olá!" denuncia a montagem atual.
O ganho é pequeno em pontos: +3 no roteiro e quase nada nas inéditas. O que muda bem é a naturalidade e o tempo.
**O D2 continua errado**: "Qual é sua carga?", "Qual é a sua massa?" (de Júpiter) e "Qual é a sua relação com a massa?"
(da gravidade) ainda são lidas como perguntas sobre o QUANTUM, nas duas montagens. Precisa de outra solução.
Previsto: 35% a 55%. Real: passou.

As respostas estão em `docs/arquivo/resultados-medicoes/2026-12-25_papeis_*.txt`.

## Como ficou no código

- `papeis_conversa.py` monta as mensagens. É igual à `guiada` medida.
- `OllamaProvider._mensagens` (`ai_engine.py`) usa os papéis só nos modelos de `OLLAMA_MODELOS_COM_PAPEIS`, hoje só o
  `gemma4:e2b`. O `gemma3:1b`, a análise de fontes, o planejador e as nuvens seguem como antes.
- Para voltar atrás, basta esvaziar `OLLAMA_MODELOS_COM_PAPEIS`.
- A montagem do `main.py` e o texto das regras 1 a 14 não mudaram.
- **Conversa longa fica no bloco único** (contexto acima de `LIMITE_CARACTERES`, 8.000 letras). Perto da janela, o Ollama
  cortaria os turnos antigos e as marcas "1ª, 2ª..." apontariam para a resposta errada. O limite saiu da revisão
  independente, depois da medição; nenhum caso medido com a `guiada` passou de 1.316 tokens.

**O que a medição não cobriu:** respostas com marca "verificada" ou "contestada", conversas longas e o arquivo do modelo que
está no PC do Flavio. O nome salvo continua junto das regras, como já era no bloco único.
