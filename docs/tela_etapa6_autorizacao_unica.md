# Tela, etapa 6: um sim para o pedido inteiro (28/12/2026)

O Flavio, por voz: "se for um pedido com várias tarefas, eu autorizando uma vez só (…) só uma autorização única". No cartão, escolheu
"Tudo, menos o que não tem volta": "Um sim vale para abrir os programas que você citou, clicar e escrever. Apagar, enviar, publicar e instalar pedem outro."
Código em `pedido_unico.py`, `tarefa_tela.py` e `porta_acao.py` (`ACOES_DO_PEDIDO`). Nível 3.

**Estimativa, antes de medir:** 45% a 65% de passar no primeiro teste no PC; impacto alto, habilidade 10. Julgamento, com quatro casos parecidos (as versões do
`agir tarefa` e o abrir programas, que ainda não foi ao PC).

## Como fica

`agir tarefa abra o Bloco de Notas e escreva lista de compras`, ou a mesma frase falada sem o `agir tarefa`:

1. O guardião (ou o celular) mostra **um pedido**: a frase, a janela, os programas citados, o que vai à IA, os limites e o que não está incluído.
2. Com o sim, ele lê os nomes, pergunta à IA, abre e escreve, sem outra pergunta. Cada lista de passos aparece na conversa na hora em que é feita.
3. Se um passo não tem volta, ele para e pede um sim só para aquele passo, mostrando-o inteiro. Se ainda faltar algo depois, o resto pede mais um sim.

## Decisões

- **U1. O que conta como "não tem volta"?** A mesma lista que já pedia aprovação separada (`delicado`): apagar, enviar, publicar, instalar, salvar, confirmar, fechar, trocar um texto inteiro,
  Enter fora do documento de um editor, e botão, caixa de marcar ou opção de nome desconhecido. Quem decide é o código, pelo nome; a IA não muda isso. É mais larga que as quatro palavras do cartão, de propósito.
- **U2. O portão mudou?** Não. O pedido inteiro é uma ação irreversível como as outras (`pedido_tela`), com um sim. O que ela pode fazer enquanto roda é uma lista fechada de três ações na
  `porta_acao.py`; fora dela, ou com o pedido terminado, as mãos recusam.
- **U3. Auditoria.** Antes de cada ação do pedido, o portão grava o que ela é, e depois, como terminou (`anotar_pedido_tela`). Sem conseguir gravar, ela não é feita.
- **U4. O que continua igual.** Senha, banco e compra nunca; terminal e guardião fora; só programas citados no pedido; Esc, freio, queda do guardião, outra janela em frente ou página trocada param tudo.
- **U5. Limites do sim:** 4 listas de 5 passos (15 com `agir liberar`), 3 programas e 10 minutos. Vale para um pedido, não fica guardado e nunca é delegável.

## Limites

- **O Flavio não vê mais os passos antes de eles acontecerem**, só na hora. É o preço de um sim só. `agir ensaio` continua mostrando a lista sem fazer nada.
- A IA lê nomes de botões da janela. Uma página feita para enganar pode tentar desviá-la. O que ela consegue com este sim é clicar em botões comuns e escrever em campos; mandar, apagar e confirmar param no outro sim.
- Links comuns são clicados sem outra pergunta: abrir um endereço faz parte de "clicar". Uma busca no Chrome costuma pedir o segundo sim, no Enter.
- Escrever num campo de um site pode ser visto pelo site antes de enviar (busca que completa sozinha, rascunho salvo).
- Um passo sem volta no meio faz o pedido ter três autorizações: a dele, a do passo e a do resto.

## Pronto quando

No PC do Flavio: um pedido que abre um programa e escreve com um sim só; um que termina em Salvar, com o segundo sim; um recusado; e um parado com Esc. Os quatro como o esperado. Orçamento de 3 tentativas.

## Revisão independente (28/12/2026, com a resposta em voz alta)

0 crítico, 3 altos, 8 médios e 8 baixos. Os altos, corrigidos: um Esc dado enquanto a IA respondia era descartado; Enter sozinho numa caixa "Salvar como" passava no sim único;
e, com Win+L, quem estivesse perto podia pedir que a conversa fosse lida. Dos médios, todos corrigidos, menos links (escrito como limite). Ficam dois baixos: frase falada depois de texto digitado troca o conjunto, e a janela pode
parar por um instante ao fechar o microfone. As correções não tiveram outra revisão.
