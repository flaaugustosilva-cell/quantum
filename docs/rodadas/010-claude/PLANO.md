# Rodada 010: plano e estimativa (escritos antes de implementar, 28/12/2026)

## Atualização: entender o pedido em linguagem comum no QUANTUM do PC

O que entra:

1. "abra o X" abre o programa pela barra de tarefas (PR 32, agora juntado); "abra o X e faça Y" vira uma tarefa de tela.
2. Pedido de tela sem janela escolhida: o QUANTUM pede o clique na janela e segue, sem o Flavio digitar `agir janela` e repetir.
3. Mais jeitos de falar (cortesia, "me mostra", "quero que você…", "meu pc está lento", "o que você sabe fazer?") para os
   comandos que só leem.
4. O que ele não faz (volume, desligar o PC, mandar mensagem, pix…) é dito na hora, sem ir ao modelo fingir.
5. Pesquisa dita do jeito comum ("procura no google…") vira a mesma pergunta de s/n de sempre.
6. Na janela: enquanto o Flavio escreve, uma linha mostra como o QUANTUM vai entender; a saudação dá exemplos.

O portão não muda: abrir programa, clicar, digitar e sair do PC continuam pedindo o sim de cada vez.

## Critério de pronto (fixado antes)

- `tests/test_rodada010.py`: 100% das frases de ACEITAS viram o comando esperado, 100% dos AVISOS viram aviso, nenhuma
  das RECUSADAS vira pedido, incluindo os enganos que a auditoria achou na 009.
- Pesquisas em linguagem comum continuam com s/n (nível 2) e as frases de controle não viram rede.
- Suíte inteira e conferidor passando.

As frases são de quem escreveu as regras: medem o combinado, **não** a fala do Flavio.

Um ajuste no teste durante a implementação: na pesquisa falada, o valor esperado passou a ser "o preço do arroz" (a consulta
mantém o artigo, como o padrão antigo de pesquisa já fazia). Nenhuma frase de ACEITAS, AVISOS ou RECUSADAS mudou.

## Estimativa

Julgamento, não medição. Casos parecidos no histórico: 1 (o `pedido_comum` da 009, em que a auditoria achou 2 enganos de
classe média).

| O quê | Chance | Impacto | Motivo |
|---|---|---|---|
| Regras passarem no critério sem afrouxar o portão | 85% a 95% | alto | regras fixas, testáveis sem tela |
| Reconhecer melhor os pedidos reais do Flavio | 40% a 70% | alto (prioridade dele) | não há exemplos reais; a fala dele pode usar outras palavras |
| Abrir programas funcionar no PC dele sem ajuste | 45% a 65% | alto | igual à estimativa do PR 32, ainda não testado no PC |

Risco conhecido: regra fixa acerta o que foi previsto; o caminho para melhorar são os exemplos reais dele.
