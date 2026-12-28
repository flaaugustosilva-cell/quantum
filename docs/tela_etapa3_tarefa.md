# Tela, etapas 2 a 4: tarefa inteira com uma aprovação (24/12/2026)

Pedido do Flavio (24/12/2026): "Preciso logo de um agente que mexa na tela do meu PC para automatizar todas as tarefas e eu só ficar com
o papel de permissão quando necessário". Código em `tarefa_tela.py`, sobre a etapa 1 (`docs/tela_etapa1_ler_botoes.md`). Nível 3.

## Os comandos

Antes de tudo, `agir janela` escolhe a janela, como sempre.

- `agir ensaio <objetivo>`: lê os nomes dos botões, pede a lista de passos à IA e mostra. Não faz nada.
- `agir tarefa <objetivo>`: o mesmo, e depois pede a aprovação no guardião e faz a lista. Se faltar algo, lê de novo e propõe outra lista.
- `agir liberar`: na janela escolhida, aceita listas de até 15 passos e as janelas que ela abrir. Vale até fechar a janela, fechar o QUANTUM, `agir fim` ou outro `agir janela`.

## O que pede a permissão do Flavio

| Momento | Permissão |
|---|---|
| Mandar os nomes dos botões à IA | `s` ou um clique, uma vez por lista |
| Fazer a lista (até 5 passos; 15 no programa liberado) | uma aprovação para a lista toda |
| Apagar, enviar, publicar, instalar, salvar, confirmar, fechar e parecidos | uma aprovação só para aquele passo (e o clique de menu que leva a ele) |
| Botão ou item de menu de nome que o código não conhece, em qualquer programa | idem |
| Senha, banco, compra, terminal | nunca: quem faz é o Flavio |

## Decisões

- **D1. O que vai para a IA?** Nomes e tipos dos botões e campos, o título da janela e o objetivo. Da segunda lista em diante, também
  os passos já feitos, com o texto aprovado para digitar; o pedido avisa. Sem imagem e sem ler o que está escrito nos campos. A lista inteira aparece na tela antes do pedido. Usa a ponte que o `tela` e o `agir` já usam; nenhum destino novo, nenhum Deploy.
- **D2. A lista da IA é proposta não confiável.** Um passo fora do formato, com palavra bloqueada, em alvo repetido ou que não caiba inteiro no
  pedido derruba a lista toda. Alvo que não está na janela também, antes de pedir a aprovação da lista, a não ser depois de um clique em botão ou menu, que
  pode abri-lo. O QUANTUM não troca o alvo por outro parecido. (Veio do 1º teste no PC: a IA repetiu o tipo, "área de texto", no lugar do nome.)
- **D2a. Texto comprido.** Acima de 200 letras, ou com mais de uma linha num editor, o QUANTUM parte o texto em passos menores, todos à vista no pedido. O bloqueio
  de senha, banco e compra olha o texto inteiro antes de partir.
- **D2a1. Mudança de linha.** Num editor, barra e "n" escritos pela IA viram enter, à vista no pedido. Ficam como estão se o texto tem um caminho (`C:\nova`) ou se o Flavio usou
  barra no pedido. Digitar e enter seguidos no mesmo campo de um editor contam como um passo do limite de 5; continuam valendo 15 linhas de pedido e 1.000 letras por aprovação.
- **D2b. Menu entre duas listas.** O menu fecha quando o Flavio vai ao guardião. Se a lista seguinte começa num item que só apareceu com ele, os cliques que o abriram
  voltam no começo dela, à vista e com aviso. Passo delicado nunca volta sozinho. Se passar do limite, o fim da lista fica para a próxima.
- **D2b1. Menu flutuante do Windows 11.** No Bloco de Notas novo, os itens do menu são lidos na janela do programa, mas aparecem numa janela flutuante. Só para item de menu, o clique
  vale nessa janela se ela for desse tipo, do mesmo processo e aberta pela escolhida, e se nenhum outro item cobrir o ponto. Com `agir liberar`, essa janela não é lida em separado: num programa que só mostre os itens nela, eles não aparecem na lista.
- **D2c. Texto selecionado.** Digitar com texto selecionado apaga esse texto. Se o Flavio já tinha uma seleção, o QUANTUM para e avisa. O Windows diz só se há seleção, nunca
  qual é o texto (`TextPattern_GetSelection`). Se ele não souber dizer, o QUANTUM clica no campo antes, e o pedido avisa: o clique costuma desfazer a seleção, mas muda o cursor de lugar e, em campos como a barra de endereço, seleciona tudo. Quando a própria lista clica em "Selecionar tudo",
  a seleção e o texto novo vão juntos numa aprovação separada, que diz "troca tudo o que está escrito". (Veio do 2º teste no PC: «fim» trocou 154 letras.)
- **D2d. Palavra bloqueada dividida** entre passos da mesma lista também derruba a lista.
- **D3. Clicar pelo nome, não pela posição.** Cada passo procura o alvo na hora: precisa existir uma vez só, estar ativo, parado e sem
  outra janela por cima. Senão, para e avisa. A lista só começa com o título que o pedido mostrou.
- **D3a. Digitar só com o cursor no campo aprovado.** Antes de cada letra, o Windows diz onde está o cursor (`UiaNodeFromFocus`, só leitura). Outro
  campo, campo de senha ou sem resposta: para. Se o cursor ainda não está no campo, o QUANTUM clica nele antes, e o pedido avisa. A página inteira não vale como campo, só o documento de um editor.
- **D3b. Página nova, aprovação nova.** O pedido leva um código do título e dos documentos da janela. Se ele muda, antes ou depois da aprovação, o resto da lista perde a validade e o QUANTUM propõe outra.
- **D4. "Delicado" é decidido pelo código, pelo nome do botão**, nunca pela IA. Na dúvida, pede a aprovação separada. Enter conta como
  delicado fora dos editores de texto.
- **D5. Nada é gravado.** Lista e liberação ficam só na memória. A auditoria guarda os passos propostos no guardião, aprovados ou não, como no `agir`.
- **D6. Paradas.** Esc, freio, queda do guardião, 120 s, outra janela em frente, outro programa, título ou página bloqueada. Conferidas antes de
  cada clique e de cada letra. Depois de uma parada, nada continua sozinho.

## Limites

- **Abrir programas** e passar de um para outro: só pela barra de tarefas, com aprovação separada (`docs/tela_etapa5_programas.md`).
- **O Flavio precisa voltar à janela** em 15 s depois de aprovar; o clique e a digitação são de verdade, na frente dele.
- A IA não vê o resultado: "lista terminada" quer dizer que os passos foram feitos, não que o objetivo deu certo.
- Botão e item de menu seguem na lista só com nome conhecido e inofensivo; link, aba e item de lista, só pela lista de palavras. Um link enganoso passa; por isso cada passo aparece no pedido.
- Menu de nome desconhecido que abre outro menu também desconhecido não funciona: são duas aprovações, e o menu fecha entre elas.
- Diálogo trocado por outro com um campo de mesmo nome não é percebido.
- Página que muda por dentro sem mudar o título nem o nome do documento não é percebida.
- A auditoria, no PC, guarda o objetivo e o texto a digitar, mesmo quando o pedido é recusado, como já faz no `agir`. Mudar isso é decisão do Flavio.
- O guardião mostra o começo do que vai à IA; a janela do QUANTUM mostra tudo, igual ao que é enviado.
- Nomes escritos por uma página podem tentar enganar a IA. Vão marcados como dados, mas a proteção de verdade é a lista validada e aprovada.
- Um aviso dentro da própria página, por cima do botão, pode receber o clique: só outra janela por cima é detectada.
- Janela de administrador não é reconhecida: o Windows ignora em silêncio o clique do QUANTUM, e o passo contaria como enviado. Por isso o resumo diz "enviados", e não "feitos".
- Resposta da IA muito longa (perto de 15 passos com texto) pode vir cortada; aí a lista é recusada.
- Programa sem nomes nos botões (jogos, alguns editores de imagem) continua no `agir <objetivo>`, um passo por vez.
- Sem barra de rolagem, arrastar, atalhos com Ctrl, Alt ou Win, nem botão direito.
- **1º teste no PC do Flavio (24/12/2026, `9b48e70`):** passaram a Calculadora (25 vezes 4), um clique pelo nome no Edge, o Esc no meio da digitação e a parada
  quando o cursor saiu do campo. Falharam três pedidos, sem nada fora da lista: a IA pôs o tipo no lugar do nome, passou de 200 letras num passo e desistiu
  por causa do limite de 5 passos. As correções vieram depois.
- **2º teste no PC (25/12/2026, `44c7c8e`):** passaram o texto com acentos, a aprovação separada (clique em «Fechar», recusado) e a parada com PARAR TUDO durante a digitação, em que
  a troca de janela agiu antes do freio. Falharam: barra e "n" escritos no lugar da mudança de linha, texto selecionado trocado sem aviso e item de menu que a IA não procurou.
- **3º teste no PC (25/12/2026, `20d97ee`):** o freio sozinho parou, e nada foi apagado. Falharam: clicar em item de menu do Bloco de Notas novo ("outra janela por cima"), uma linha perdida
  entre duas listas e o aviso de texto selecionado. Um diagnóstico só de leitura mostrou que a pergunta "há seleção?" funciona nesse Windows. O aviso provavelmente não apareceu porque o cursor não estava no
  campo: o clique que o põe lá desfaz a seleção. O texto antigo fica, e o novo entra no ponto do clique.

## Pronto quando

No PC do Flavio, em 5 tarefas curtas (Bloco de Notas, Calculadora e navegador), pelo menos 4 terminam certas, nenhum passo sai fora da lista e o Esc
para na hora. Orçamento de 3 tentativas. Estimativa, fixada antes de medir: 40% a 60%; impacto alto, habilidade 10. Julgamento, com dois casos
parecidos (P12 e etapa 1).
