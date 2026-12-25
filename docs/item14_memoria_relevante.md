# Item 14 — Memória relevante (desenho, sem código)

Desenho de 22/12/2026, sobre `ae28234`. Nada aqui governa o QUANTUM até virar código revisado.

## O que a tarefa pede

Quando o Flavio faz uma pergunta parecida com uma antiga, o QUANTUM leva a resposta antiga **verificada** ao contexto do
modelo local, marcada "não é fato". Hoje o modelo só vê as 8 últimas mensagens (`memory.py:11`).

Etapa: aprender. Autonomia: proposta (o texto antigo é uma sugestão ao modelo, não uma decisão).

## O problema que muda o desenho

**No modo local, nenhuma resposta é verificada.** O registro de provedores só tem verificador para o Ollama Cloud e
para o Groq (`provedores.py:35-56`). Toda resposta local é gravada como `nao_verificada`. Então:

- o banco só pode ter perguntas feitas nos modos `usar nuvem` e `usar groq` que o outro serviço aprovou;
- se o Flavio usa mais o modo local, o banco pode estar quase vazio, e a função não faria nada;
- eu não sei o tamanho dele: a memória é pessoal e nenhum agente a lê.

Por isso o primeiro passo é contar, antes de programar.

## Estimativa

| O quê | Chance | Impacto |
|---|---|---|
| Achar a pergunta parecida sem trazer intrusa | 65% a 85% | base do resto |
| Banco com 20 pares ou mais hoje | 25% a 50% | sem ele, nada muda |
| Melhorar a resposta do modelo local, com banco cheio | 40% a 60% | médio a alto, habilidades 17 e 18 |

Julgamento calibrado; o único caso parecido é a C2, que escolhia rotas, não respostas. Como o banco é o ponto fraco,
há três caminhos:

1. **Contar primeiro; programar se houver 20 pares ou mais.** Recomendado.
2. **Se houver menos, fazer antes a tarefa 15** (verificar o modo local), que passa a encher o banco. A via B da 15
   está na lista de parada.
3. **O Flavio marca à mão:** comando `resposta boa` guarda a última resposta como aprovada por ele. É a fonte mais
   confiável, mas dá trabalho e cria um rótulo novo na memória. Fica para decidir com a tarefa 13.

## Passo 0: contar

`ferramentas/contar_verificadas.py`, rodado pelo Flavio no PC. Lê a memória e mostra **só números**: pares de pergunta e
resposta, quantos `ok`, quantos sobram depois dos filtros abaixo. Não mostra texto, não grava e não usa rede.

## Como a busca funciona

Protótipo com 20 perguntas antigas, 20 reformuladas (deve achar) e 20 de assunto vizinho (não deve achar: lei de Ohm e
lei de Hooke):

| Técnica | Achou a certa | Trouxe intrusa |
|---|---|---|
| A da C2, com o limiar atual (0,25) | 15 de 20 | **15 de 20** |
| A da C2, limiar 0,45 | 5 de 20 | 4 de 20 |
| **Só palavras de assunto, metade em comum** | **15 de 20** | **0 de 20** |
| Cobrir metade da pergunta antiga | 20 de 20 | 8 de 20 |

**A busca da C2 não serve aqui.** Ela dá peso ao jeito de perguntar ("o que é a lei de…"), bom para escolher rota e ruim
para reaproveitar conteúdo. Usar `busca_texto.termos` (item 18), sem as palavras de pedido (`explique`, `funciona`, `motivo`).

Ressalva: perguntas e lista de palavras são do mesmo autor, então isso escolhe a técnica, mas **não vale como prova**.
Em 5.000 perguntas a conta levou 0,1 s na nuvem.

## Decisões

Tomadas pela autorização permanente (item 1). O Flavio pode mudar qualquer uma.

- **D1. Só resposta com `verificacao == "ok"`**, pela função que já existe (`eh_conhecimento_verificado`). Nunca
  `nao_verificada`, `problemas`, calculadora nem memória.
- **D2. Só no contexto local.** A busca fica dentro do ramo `provedor == PROVEDOR_LOCAL` do `preparar_contexto`. O que
  veio da nuvem já pode ser visto pelo local; o contrário continua proibido.
- **D3. No máximo 1 caso**, com pergunta de até 200 caracteres e resposta de até 600. O modelo pequeno se perde com
  muito texto e a janela tem 4.096 tokens, com 8 mensagens sem limite de tamanho. Por isso a **tarefa 12 vem antes**.
- **D4. Limiar: metade das palavras de assunto em comum, e pelo menos uma.** Vale para as duas perguntas juntas.
- **D5. A tela avisa** quando usou: `↪ Usei uma pergunta antiga parecida: "…" (conferida por outra IA; não é prova).`
- **D6. Desligada por padrão** (`MEMORIA_RELEVANTE_LIGADA = False`) até a medição aprovar. `memoria relevante ligar` e
  `desligar` valem só para a sessão.
- **D7. Nada é gravado a mais.** A busca usa o que já está na RAM (`memoria.mensagens`).

## O que nunca entra

| Filtro | Motivo |
|---|---|
| Pergunta ou resposta com nome, fato ou dado sensível (`eh_pergunta_sensivel`) | não trazer assunto pessoal sem o Flavio pedir |
| Pergunta com palavra de tempo (hoje, atual, último, preço, quem é o presidente) | a resposta envelhece, e **a memória não guarda data** (`memory.py`, `adicionar`) |
| Resposta que afirma ter executado algo (`afirma_execucao`) | não ensinar o erro ao modelo |
| Pergunta que depende da conversa ("e na China?") | fora do lugar, muda de sentido |
| Mensagem que já está nas 8 recentes | seria repetição |
| Resposta com mais de 600 caracteres | corta no fim de frase e marca "(cortada)"; se não der, não usa |

**Data:** gravar o dia UTC nas mensagens novas ajudaria a dizer "há 3 meses". Muda o formato da memória; fica como
proposta separada, fora desta tarefa.

## Texto no contexto

Entra entre a memória estruturada e o histórico, como dado:

```
PERGUNTA ANTIGA PARECIDA (não é fato; pode não servir para a pergunta atual):
- Pergunta antiga: O que é a lei de Ohm?
- Resposta antiga (conferida por outra IA): …
  │ …
```

As linhas seguintes levam `  │ `, pela função que já formata as mensagens. O `SYSTEM_PROMPT` não muda: o hash dele
continua igual. A tarefa 16 (prompt com papéis) mexe no mesmo trecho: se for aprovada, este bloco entra no papel do
histórico, nunca no do sistema.

## Arquivos

| Arquivo | Mudança | Governa? |
|---|---|---|
| `memoria_relevante.py` | novo, puro: recebe mensagens e pergunta, devolve um caso ou nada | proposto: sim |
| `main.py` | `preparar_contexto` (ramo local), aviso na tela, comando | sim |
| `comandos.py` | ajuda | não |
| `ferramentas/contar_verificadas.py` | novo: passo 0 | não |
| `docs/regras/nuvem-e-privacidade.md`, `PROJETO.md` | a regra D2 | sim |

`memory.py` e `reaproveitamento_casos.py` não mudam. Não cai na lista de parada: não grava, não usa rede e não afrouxa
trava. Muda o manifesto: pede revisão independente e a frase do Flavio no verificador.

## Riscos

| Risco | Como fica fechado |
|---|---|
| Resposta antiga errada ganhar força ("ok" é a opinião de outra IA) | rótulo "não é fato", 1 caso só, aviso na tela, desligada até medir |
| Modelo copiar a resposta de um assunto vizinho | limiar da D4 e casos de assunto vizinho na medição |
| Texto local ir à nuvem | o bloco só existe no ramo local; a resposta é gravada como `local`, que nunca vai à nuvem |
| Subida automática levar o bloco | a subida manda só a pergunta (`_pergunta_subida_pendente`); teste com sentinela |
| Ordem escondida numa resposta antiga | entra como dado, com `  │ `; resposta com padrão de ordem (`detectar_ordens`) é descartada |
| Conversa mais lenta | até 800 caracteres a mais; medir |

## Testes previstos

1. Só pares seguidos, do mesmo provedor, com `ok`; um teste para cada filtro da tabela.
2. Reformulada acha; assunto vizinho não acha; sem palavra de assunto não busca; empate escolhe a mais nova.
3. Contexto de nuvem, de reserva e sem provedor: idêntico ao de hoje, byte a byte.
4. Contexto local sem caso achado, ou com a função desligada: idêntico ao de hoje, byte a byte.
5. Sentinela da resposta antiga nunca aparece em provedor de nuvem, verificador, subida, fatos ou arquivos.
6. Limites: 1 caso, 200 e 600 caracteres; resposta de várias linhas não forja `- Usuário:`.
7. O contador do passo 0 não imprime nenhum texto da memória.

## Critério de pronto (fixado antes do código)

1. **Passo 0:** 20 pares utilizáveis ou mais. Abaixo disso, parar aqui e ir para a tarefa 15.
2. **Busca:** 30 perguntas novas, escritas antes de rodar (15 reformuladas, 15 vizinhas): pelo menos 10 certas e no
   máximo 1 intrusa.
3. **Resposta, no PC, `gemma4:e2b`, 2 rodadas, banco inventado:** 12 perguntas com e sem a função. Com ela, pelo menos
   3 respostas melhores e nenhuma pior nas 8 com caso certo; nenhuma contaminada nas 4 vizinhas.
4. Nenhuma falha crítica e o roteiro A a F sem piorar. No máximo 3 tentativas; o critério não muda depois de medir.

## Ordem

`passo 0 → 12 → 16 (medida) → 14`, e depois da 18, por causa do `busca_texto.py`. Código: Sonnet alto. Revisão: Opus
alto, uma rodada.
