# Modo de ensino e nome do modelo (27/12/2026)

## O problema

No teste do Flavio de 26/12/2026, o QUANTUM deu quatro atividades de uma vez, usou fórmula sem explicar e
disse ser "GPT-4". A pergunta sobre o modelo não estava entre as frases reconhecidas, então foi ao próprio
modelo, e um modelo de linguagem não sabe com segurança o próprio nome.

## O que mudou

- **Nome do modelo:** perguntas como "Qual o modelo de linguagem que responde aqui?" ou "Você é o GPT-4?" são
  respondidas pelo sistema, sem chamar modelo nenhum. Uma frase fora da lista ainda pode ir ao modelo.
- **Modo de ensino:** "me ensine…", "quero aprender…" ou o menu Ajustes ligam. "Fim da aula" desliga. Frase que pede uma fonte
  ("quero aprender X, pesquise artigos") não liga a aula. Vale só
  até fechar o QUANTUM; nada é gravado.
- Com o modo ligado, o contexto ganha o bloco `BLOCO_ENSINO` depois da memória e antes do histórico: saber antes
  o que o aluno conhece, uma pergunta por vez, exemplo do dia a dia antes do conceito e da fórmula, e procurar a
  origem do erro. O `SYSTEM_PROMPT`, que foi medido, não mudou; com o modo desligado o contexto é igual ao de antes.
- Na aula, a escolha automática fica no modelo local inteligente e nada sobe à nuvem por ela;
  essas trocas não entram no registro de rotas, para não ensinar a rota errada. Se o Flavio
  escolheu `usar nuvem` ou `usar groq`, a conversa continua lá, com as regras de sempre. O planejador
  não recebe as respostas do aluno; um pedido claro como "pesquise…" ainda passa por ele, se estiver ligado.

## Limites

- O bloco pede; não garante. O `gemma4:e2b` pode desobedecer, e isso só se mede com o modelo, no PC.
- O histórico recente é curto: numa aula longa, o começo sai da conversa.
- No plano B, a resposta da reserva não leva o bloco de ensino.

## Como testar no PC (critério fixado antes de medir)

Abra o QUANTUM no modo local e escreva, uma por vez:

1. `Qual o modelo de linguagem que responde aqui?` Esperado: o nome certo, com "vem do sistema".
2. `Me ensine frações` Esperado: ele pergunta o que você já sabe, sem dar a aula.
3. `Sei só que metade é 1/2` Esperado: um exemplo do dia a dia e uma única pergunta.
4. Responda errado de propósito. Esperado: ele explica de outro jeito, sem só repetir.
5. `fim da aula` e `O que é energia?` Esperado: resposta normal, direta.

Aprovado se o 1 e o 5 acertarem e se, em três assuntos, pelo menos 7 das 9 respostas dos passos 2 a 4 tiverem
uma pergunta só e nenhuma fórmula sem explicação.
