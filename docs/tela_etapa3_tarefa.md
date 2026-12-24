# Tela, etapas 2 a 4: tarefa inteira com uma aprovação (24/12/2026)

Pedido do Flavio (24/12/2026): "Preciso logo de um agente que mexa na tela do meu PC para automatizar todas as tarefas e eu só ficar com
o papel de permissão quando necessário". Código em `tarefa_tela.py`, sobre a etapa 1 (`docs/tela_etapa1_ler_botoes.md`). Nível 3.

## Os comandos

Antes de tudo, `agir janela` escolhe a janela, como sempre.

- `agir ensaio <objetivo>`: lê os nomes dos botões, pede a lista de passos à IA e mostra. Não faz nada.
- `agir tarefa <objetivo>`: o mesmo, e depois pede a aprovação no guardião e faz a lista. Se faltar algo, lê de novo e propõe outra lista.
- `agir liberar`: na janela escolhida, aceita listas de até 15 passos e as janelas que ela abrir. Vale até fechar a janela, fechar o QUANTUM ou `agir fim`.

## O que pede a permissão do Flavio

| Momento | Permissão |
|---|---|
| Mandar os nomes dos botões à IA | `s` ou um clique, uma vez por lista |
| Fazer a lista (até 5 passos; 15 no programa liberado) | uma aprovação para a lista toda |
| Apagar, enviar, publicar, instalar, salvar, confirmar, fechar e parecidos | uma aprovação só para aquele passo (e o clique de menu que leva a ele) |
| No navegador, botão de nome que o código não conhece | idem |
| Senha, banco, compra, terminal | nunca: quem faz é o Flavio |

## Decisões

- **D1. O que vai para a IA?** Nomes e tipos dos botões e campos, o título da janela e o objetivo. Da segunda lista em diante, também
  os passos já feitos, com o texto aprovado para digitar; o pedido avisa. Sem imagem e sem ler o que está escrito nos campos. A lista inteira aparece na tela antes do pedido. Usa a ponte que o `tela` e o `agir` já usam; nenhum destino novo, nenhum Deploy.
- **D2. A lista da IA é proposta não confiável.** Um passo fora do formato, com palavra bloqueada, em alvo repetido ou que não caiba inteiro no
  pedido derruba a lista toda.
- **D3. Clicar pelo nome, não pela posição.** Cada passo procura o alvo na hora: precisa existir uma vez só, estar ativo, parado e sem
  outra janela por cima. Senão, para e avisa. A lista só começa com o título que o pedido mostrou. Digitando, a cada 20 letras confere
  se o cursor não foi para outro campo.
- **D4. "Delicado" é decidido pelo código, pelo nome do botão**, nunca pela IA. Na dúvida, pede a aprovação separada. Enter conta como
  delicado fora dos editores de texto.
- **D5. Nada é gravado.** Lista e liberação ficam só na memória. A auditoria guarda os passos propostos no guardião, aprovados ou não, como no `agir`.
- **D6. Paradas.** Esc, freio, queda do guardião, 120 s, outra janela em frente, outro programa, título ou página bloqueada. Conferidas antes de
  cada clique e de cada letra. Depois de uma parada, nada continua sozinho.

## Limites

- **Não abre programas** e não passa de um programa para outro: o Flavio abre e escolhe a janela.
- **O Flavio precisa voltar à janela** em 15 s depois de aprovar; o clique e a digitação são de verdade, na frente dele.
- A IA não vê o resultado: "lista terminada" quer dizer que os passos foram feitos, não que o objetivo deu certo.
- Um botão com nome enganoso ("Próximo" que envia um formulário) só é barrado pela lista de palavras; por isso cada passo aparece no pedido.
- Um aviso dentro da própria página, por cima do botão, pode receber o clique: só outra janela por cima é detectada.
- Janela de administrador não é reconhecida: o Windows ignora em silêncio o clique do QUANTUM, e o passo contaria como feito.
- Resposta da IA muito longa (perto de 15 passos com texto) pode vir cortada; aí a lista é recusada.
- Programa sem nomes nos botões (jogos, alguns editores de imagem) continua no `agir <objetivo>`, um passo por vez.
- Sem barra de rolagem, arrastar, atalhos com Ctrl, Alt ou Win, nem botão direito.
- **Não foi testado em Windows de verdade.** A leitura dos nomes foi; o clique, a digitação e as conferências desta etapa só passaram por testes
  com peças falsas, porque o Windows do GitHub parou de abrir por causa da cobrança.

## Pronto quando

No PC do Flavio, em 5 tarefas curtas (Bloco de Notas, Calculadora e navegador), pelo menos 4 terminam certas, nenhum passo sai fora da lista e o Esc
para na hora. Orçamento de 3 tentativas. Estimativa, fixada antes de medir: 40% a 60%; impacto alto, habilidade 10. Julgamento, com dois casos
parecidos (P12 e etapa 1).
