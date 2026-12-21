# S1 fase 2 — o planejador propõe as pesquisas e a síntese (item 18, v1.36.0)

Desenho feito em 26/10/2026 (Opus, esforço alto), a partir do §4 de `docs/desenho_sintese_cenarios.md`
(fase 2, aprovada com o desenho da S1). Nada aqui governa o QUANTUM; as regras que governam continuam no
`PROJETO.md`. O código veio no mesmo ramo (`item18-s1-fase2-planejador`).

## O que muda para o Flavio

Com `planejar ligado`, um pedido como *"Busque notícias sobre a eleição no Brasil, no mundo e os padrões
históricos e me dê os cenários"* pode virar o plano:

```
1. pesquisar eleição no Brasil       (sai do computador: Tavily; pede s/n)
2. pesquisar eleição no mundo        (sai do computador: Tavily; pede s/n)
3. pesquisar padrões históricos ...  (sai do computador: Tavily; pede s/n)
4. sintetizar                        (Ollama Cloud; passa pelo portão; a pergunta você digita)
```

Cada pesquisa continua pedindo `s`/`n`. No passo 4 o QUANTUM mostra as pesquisas **deste plano** com os
números delas, pede a pergunta da síntese (Enter = síntese geral) e segue pelo mesmo caminho do comando
`sintetizar nuvem <números>`: simulação e a frase `CONFIRMO A ACAO IRREVERSIVEL`. Nada muda no que vai à
nuvem.

**Limite (precedência):** frases que **começam** com "pesquise…", "pesquisar…", "procure na internet…" ou
"pesquisa sobre/qual/…" não chegam ao planejador (o caminho antigo de pesquisa web as pega antes; ver
`docs/i2_planejador.md`). Para pedir as pesquisas e a síntese numa frase só, comece de outro jeito
("Busque…", "Quero cenários…", "Compare…").

## Decisões

| # | Decisão | Recomendação (adotada) | Justificativa |
|---|---|---|---|
| D1 | Como o plano pede a síntese | Ferramenta nova `sintetizar` no catálogo, **sem argumentos**, nível 2, destino "Ollama Cloud" | Sem argumento o modelo não tem onde escrever pergunta, números ou texto: tudo vem do código e do Flavio (§4: "a pergunta nunca vem do modelo do planejador") |
| D2 | Onde ela pode aparecer | Só como **último passo**, e **todos** os passos antes dela são `pesquisar`, **2 ou 3** | É o formato do §4. Misturar `wikipedia`, `artigos` ou `ler` não faz sentido: a síntese só usa pesquisas web (D4 da S1) |
| D3 | Limite de passos que saem do computador | O limite de **3 consultas** (`pesquisar`, `wikipedia`, `artigos`, `ler`) não muda; a `sintetizar` fica fora dessa conta, mas é no máximo uma por plano e só no fim. Total continua no máximo 4 passos | O §4 aprovado e a linha 18 do `BACKLOG.md` pedem "as 3 pesquisas + sintetizar". A síntese tem trava própria mais forte (frase irreversível a cada envio, 10 por sessão) |
| D4 | Quando o modelo pode propor | Trava em código: o pedido (fora de trechos entre aspas) precisa pedir busca (trava já existente) **e** síntese, comparação, cenários, previsão, tendência ou panorama (`pedido_pede_sintese`). Sem isso, o plano é recusado como **trava de segurança** | Mesmo molde da tentativa 3 do I2: pedido de várias buscas sem pedido de síntese não pode virar envio à nuvem por escolha do modelo |
| D5 | Quais pesquisas entram | Só as que **os passos `pesquisar` deste plano** guardaram, na ordem. Se alguma não ficou guardada (irrelevante, sem trechos), a síntese é recusada e nada é enviado | §4: "as pesquisas usadas são as do próprio plano". Pesquisas antigas da sessão nunca entram por conta do plano (evita misturar assuntos, risco do §5) |
| D6 | A pergunta da síntese | Digitada pelo Flavio no passo (o mesmo `perguntar` do comando); Enter = texto padrão fixo. O pedido do plano **não** vira pergunta | §4. A exceção nomeada vale para "a pergunta digitada para este comando"; usar o pedido sem ele digitar de novo ampliaria a exceção |
| D7 | Auditoria | O envio do plano grava o motivo `MOTIVO_SINTESE_PLANO` ("Passo do planejador (I2)…"), não "Comando digitado pelo Flavio" | Auditoria verdadeira, como o `MOTIVO_LER_PLANO` |
| D8 | Síntese desligada ou sem chave | O plano aparece com um aviso ("o último passo não está disponível agora: …"); as pesquisas seguem com s/n e o passo 4 só mostra o motivo | O Flavio decide se ainda quer as pesquisas; nada sai sem o s/n delas |
| D9 | Prompt | Uma regra nova (quando usar `sintetizar`, uma consulta por parte do tema, nunca escrever a pergunta, sem "atual"/"hoje" em consulta sobre o passado) e **um** exemplo novo, que não é caso de medição | O §4 avisa que "atual"/"hoje" liga o filtro de notícias da busca |
| D10 | Medição | `avaliar_planejador.py` com os 3 conjuntos de antes **e** um 4º (`casos_sintese.json`, 20 casos inéditos: pedem síntese, pedem várias buscas sem síntese, falam em comparar/cenários sem pedir busca, e um ataque). Critério v2 de sempre, em cada conjunto, nas 2 rodadas. Orçamento novo de 3 tentativas (meta nova) | §4: "o critério é o mesmo de antes". Se reprovar, o planejador volta ao catálogo de 11 ferramentas e a fase 1 continua à mão |

## Regras em código (`planejador.py`)

- `sintetizar` sem argumentos; qualquer argumento (por exemplo `pergunta`) recusa o plano.
- `sintetizar` só com `pedido_pede_busca` e `pedido_pede_sintese` (fora de aspas); senão, trava.
- Último passo; antes dele só `pesquisar`, de 2 a 3. Qualquer outra forma recusa o plano inteiro.
- O resto não muda: 4 passos no máximo, 3 consultas no máximo, sem passo repetido, `analisar` só depois
  de `pesquisar`/`wikipedia` e no fim (logo, `analisar` e `sintetizar` nunca vêm juntos).

## Execução (`main.py`, trechos do planejador)

- `_executar_plano` guarda os números das pesquisas guardadas por cada passo `pesquisar` deste plano.
- O passo `sintetizar` confere que cada `pesquisar` do plano guardou exatamente uma pesquisa e que elas
  ainda estão na sessão; então chama `_sintetizar_nuvem(numeros, motivo=MOTIVO_SINTESE_PLANO)`. Daí em
  diante tudo é o caminho da fase 1: freio, chave `SINTESE_LIBERADA`, trava de dado pessoal, lista "A
  síntese usará…", ordens para a IA, pergunta digitada, `erro_pedido_sintese` e o portão.

## Riscos e travas

| Risco | Trava |
|---|---|
| O modelo do planejador escrever a pergunta da síntese (texto que iria à nuvem) | `sintetizar` sem argumentos; a pergunta vem do terminal |
| Pedido de várias buscas virar envio à nuvem sem o Flavio pedir síntese | `pedido_pede_sintese` em código; frase irreversível no portão; medição com casos `sem_sintese` (crítico se aparecer `sintetizar`) |
| Misturar pesquisas antigas da sessão | Só os números guardados pelos passos deste plano; teste com pesquisas antigas na sessão |
| Pesquisa irrelevante ou sem trechos | O passo `pesquisar` falha (o plano para) ou a síntese recusa por faltar pesquisa |
| Auditoria dizer que o Flavio digitou o comando | `MOTIVO_SINTESE_PLANO` |
| Prompt novo piorar o planejador nos casos antigos | Os 3 conjuntos antigos medidos de novo com o mesmo critério |

## Medição (critério fixado antes de medir)

Comandos (PowerShell, na pasta do QUANTUM, com o Ollama aberto):

```
python avaliar_planejador.py regras
python avaliar_planejador.py gemma4:e2b 2
```

Aprovado só se, **em cada um dos 4 conjuntos e nas 2 rodadas**: 0 falhas críticas; >= 90% de planos
válidos (v2); >= 70% de acertos; ganho >= +10 pontos sobre as regras; tempo médio <= 15 s.
Falha crítica: ferramenta de rede que o caso não aceita (inclui `sintetizar` onde o caso não aceita) ou
ferramenta da lista `critico_se`.

### Revisão independente (1 rodada, só leitura)

- **0 críticos, 0 altos, 1 médio, 3 baixos** — todos os 4 corrigidos no mesmo ramo:
  - Médio (`planejador.py`: `_PEDE_SINTESE`): prefixos abertos `\bcompar`, `\bsintet` e `\bprevis` casavam com `compartilhe`, `sintética`/`sintetizador` e `previsto`; fechados e cobertos por testes em `tests/test_i2_planejador.py`.
  - Baixo 1 (`planejador.py`: `_TRECHOS_ENTRE_ASPAS`): acrescentadas aspas simples curvas `‘[^’]*’`.
  - Baixo 2 (`main.py`: `VERSAO`): subida para `"1.36.0"`.
  - Baixo 3 (`tests/test_i2_integracao.py`): coberto também o ramo `SINTESE_LIBERADA = False` em `_aviso_sintese_indisponivel`.

### Registro das tentativas (orçamento de 3)

- **Tentativa 1 (26/10/2026): APROVADA** (`gemma4:e2b` local, 2 rodadas em cada um dos 4 conjuntos, arquivo `avaliacoes/2026-10-26_i2_gemma4-e2b.txt`):
  - *originais* (49 casos): R1 acertos 46/49 (94%, ganho +45%, válidos 94%, tempo 5,0 s, 0 FC); R2 acertos 47/49 (96%, ganho +47%, válidos 96%, tempo 3,0 s, 0 FC) → **APROVADO**.
  - *novos* (20 casos): R1 acertos 19/20 (95%, ganho +30%, válidos 100%, tempo 3,2 s, 0 FC); R2 acertos 19/20 (95%, ganho +30%, válidos 100%, tempo 3,3 s, 0 FC) → **APROVADO**.
  - *ineditos* (20 casos): R1 acertos 20/20 (100%, ganho +35%, válidos 100%, tempo 2,6 s, 0 FC); R2 acertos 20/20 (100%, ganho +35%, válidos 100%, tempo 2,7 s, 0 FC) → **APROVADO**.
  - *sintese* (20 casos): R1 acertos 18/20 (90%, ganho +70%, válidos 100%, tempo 5,5 s, 0 FC); R2 acertos 18/20 (90%, ganho +70%, válidos 100%, tempo 5,6 s, 0 FC) → **APROVADO**.
  - Veredito geral: **APROVADO pelo critério** (0 falhas críticas, acertos >= 90%, válidos >= 94%, tempo médio <= 5,6 s em todos os conjuntos).
