# Item 22h — Ordens do guardião por botão

Pedido do Flavio em 24/12/2026: "quero que as ordens do guardião sejam todas em botão". Feito sobre `ac5d98b`.
Governado: muda como a autorização é dada. Não muda **o que** precisa dela.

## O que mudou

| Antes, digitado no guardião | Agora |
|---|---|
| `s` ou `sim` | botão **Autorizar** |
| `sim` do `desfazer` | botão **Autorizar desfazer** |
| `CONFIRMO A ACAO IRREVERSIVEL` | dois botões, em lugares trocados: **Autorizar (1 de 2)** e **Autorizar mesmo assim (2 de 2)** |
| `parar`, `sair` | **PARAR TUDO**, **Fechar o guardião** |
| `delegar`, `revogar`, `delegacoes`, `conferir auditoria` | um botão para cada; delegar oferece 1 dia (10 ações) ou 7 dias (30 ações) |

Cada botão vale para um pedido só, com o texto inteiro na tela. O portão (`autorizacao.py`), o canal e o protocolo não mudaram: o
botão entrega ao portão a mesma resposta que o Flavio digitaria.

## O que o botão exige para autorizar

1. O Windows diz que o aperto e a soltura vieram de um aparelho de verdade (`GetCurrentInputMessageSource`). Clique simulado,
   mensagem forjada e teclado não autorizam. O clique simulado é recusado, avisado na janela e registrado (`clique_recusado`).
   Valem mouse e touchpad; tela de toque e caneta, não.
2. Todas as linhas foram mostradas. Pedido comprido só libera depois de descer até o fim, com o mouse, sem pular nenhuma.
3. A janela está parada, inteira na tela e sem outra por cima (texto e botões) há 1,2 segundo. Clicar antes recomeça a espera.

**Mais firme desde a revisão externa (22j, 24/12/2026):**
- O clique vale para o que estava na tela na hora em que foi dado. Se ficou na fila enquanto a janela estava ocupada, não vale para um
  pedido que apareceu depois. A espera de 1,2 s conta do fim do desenho.
- Cada coluna do texto precisa estar descoberta, não só três pontos por linha (metade a cada 0,1 s).
- Cada parte de um texto comprido só conta como vista depois de meio segundo parada na tela; antes disso, a janela não desce.
- **PARAR TUDO** vale já no aperto, mesmo que um pedido chegue antes de soltar o botão.
- Botão cuja legenda não pôde ser desenhada não autoriza.
- Espaço especial, caractere invisível e acento solto aparecem como código, e espaços repetidos não são juntados.
- Resposta depois do prazo, ou que não pôde ser registrada na auditoria, não vale. Delegar com o freio acionado é recusado.

Recusar, parar, retirar delegações e fechar aceitam qualquer clique, porque só tiram permissão.
Pergunta que o guardião não reconhece, janela que não abre ou falha de desenho: nada é autorizado.

## O que continua sem proteção

- Um programa malicioso pode cobrir ou imitar a tela para enganar quem lê. A janela refaz o desenho a cada segundo e confere se está
  na frente, mas não vê uma camada transparente por cima.
- Um programa com poder de administrador pode instalar um mouse falso ou se passar por ferramenta de acessibilidade do Windows. Uma dessas
  ferramentas já instalada (com a permissão UIAccess, como o teclado virtual) também é vista pelo Windows como aparelho de verdade: a
  função usada não separa os dois casos.
- Um clique antigo em "Fechar o guardião" pode cair em **PARAR TUDO** se um pedido chegar no meio. O erro é para o lado seguro.
- Depois de 10 minutos sem resposta, o canal com o QUANTUM fecha e reabre no pedido seguinte; nesse intervalo, o freio dado no guardião só chega
  ao QUANTUM quando ele reconecta. Nada que dependa do guardião passa.
- Falta medir no PC se a conferência da tela deixa a janela lenta.
- Letras parecidas de alfabetos diferentes continuam parecidas na tela.
- Quem já roda na conta do Flavio continua podendo agir **fora** do guardião (abrir programas, clicar em outras janelas).
- Enquanto a janela é arrastada, ela não responde: nem **PARAR TUDO**. O `Parar` do QUANTUM continua valendo.
- "Teclas do mouse" (acessibilidade do Windows): no teste, teclas simuladas não moveram o ponteiro, então não deu para saber que origem o
  Windows dá a esse clique. Fica em aberto.
- Assistência remota também conta como clique simulado: por ela, dá para recusar e parar, mas não para autorizar.

A 22g (confirmação no celular) continua sendo o passo acima deste, para ações mais perigosas.

## O que continua digitado

- **A senha da conta `quantum-exec`**, ao abrir o guardião. Quem pede é o Windows. Guardá-la deixaria qualquer programa da conta do
  Flavio abrir coisas como `quantum-exec`.
- **A frase do verificador**, ao juntar código que governa o sistema. Ela protege o próprio guardião: um botão do guardião não deve
  aprovar a troca do guardião. Recomendação: manter.
- As perguntas que o próprio QUANTUM faz na conversa (o texto da nota, "Executar? (s/n)" de um comando sugerido) não são do guardião.

## O que foi conferido num Windows de verdade (GitHub, 24/12/2026)

- O guardião abriu com botões na conta `quantum-exec`, e um pedido real de nota apareceu nele.
- Não autorizaram: clique simulado de outra conta, mensagem forjada e teclas. Os dois primeiros ficaram na auditoria.
- Toque e caneta simulados (`InjectTouchInput`, ponteiro sintético) também são marcados pelo Windows como vindos de programa.
- O clique simulado em **Recusar** recusou, e fechar a janela encerrou o guardião.
- **Não deu para confirmar** se o modo antigo aceita texto digitado por outro programa (achado A1): a janela não ganhou o foco no teste.

Revisão independente: 0 crítico, 1 alto e 6 médios, todos corrigidos no mesmo ramo. O alto: o atalho deixava um terminal aberto na conta do
guardião depois de fechá-lo; agora ele fecha junto.

## Sem terminal (26/12/2026, pedido do Flavio)

- `ferramentas\guardiao-isolado.cmd` mostra a caixa de senha do Windows (`abrir-guardiao.ps1`, copiado para `C:\QuantumExec`) e abre o guardião
  com o `pythonw.exe`. A senha não é guardada nem passa pelo QUANTUM. Três tentativas por clique.
- Como no terminal preto de antes, um programa malicioso na conta do Flavio poderia imitar a caixa ou ler o teclado.
- Erros e a parada incompleta aparecem na janela do guardião, que fica até ser fechada. Se ele fechar com erro antes de o canal abrir, a
  própria caixa avisa.
- **Celular primeiro (22l, escolha do Flavio no cartão de 26/12/2026):** com o pedido no celular, a janela não aparece. O botão "Autorizar neste
  PC", na janela do QUANTUM, manda `mostrar`, que só a faz aparecer; ela some depois da resposta. `mostrar` não leva resposta, vale só para o
  pedido aberto, e as regras do clique são as mesmas. Pedido que o guardião não manda ao celular (sem cadastro, grande demais, cinco assinaturas
  erradas) aparece logo. Se o envio falhar depois (sem internet), o QUANTUM avisa, e a janela espera o clique dele.
- O X da janela recusa o pedido que estiver nela e a esconde. Só o botão "Fechar o guardião" fecha.
- Parada incompleta: o endereço do canal fica ocupado até a janela do aviso ser fechada, para um segundo guardião não escrever na mesma auditoria.
- **Escondido por completo.** Sem pedido, nada do guardião aparece, nem na barra de tarefas. PARAR TUDO está na janela do QUANTUM e no painel do
  guardião, aberto pelo atalho "QUANTUM Guardião" do menu Iniciar (`icone-unico.ps1 -Guardiao`). O atalho não fala com o QUANTUM nem com o
  canal, só mostra a janela: funciona com o QUANTUM travado. Mostrar não autoriza.
- O ícone perto do relógio foi descartado: exigiria uma função chamada de volta pelo Windows, que a auditoria do código proíbe.
- Não testado num Windows de verdade.

## Emergência

Se os botões não funcionarem no PC, `ferramentas\guardiao-isolado.cmd digitar` abre o modo antigo. O guardião nunca volta sozinho a ele.

## Tarefas com várias ações

A tela aceita um pedido com várias linhas. A lista de ações do plano "tarefa inteira na tela" cabe nela sem protocolo novo: a
resposta fica presa ao código do texto inteiro.

## Teste no PC (falta fazer)

O GitHub não tem mouse de verdade; só o PC mostra se o mouse e o **touchpad** do Flavio são aceitos.

1. PowerShell como administrador: `powershell -ExecutionPolicy Bypass -File ferramentas\preparar-conta-guardiao.ps1`.
2. Abrir `ferramentas\guardiao-isolado.cmd` e digitar a senha. Nada aparece na tela até haver um
   pedido. Para ver a janela: menu Iniciar, "QUANTUM Guardião".
3. No QUANTUM, `criar nota teste_botao`. Clicar em **Recusar**: a nota não é criada.
4. Repetir e clicar em **Autorizar** com o mouse; repetir com o touchpad (toque e botão). A nota é criada nas duas vezes.
5. `agir janela` no Bloco de Notas e `agir digitar oi`: um botão para a captura, dois para a ação.
6. Clicar em **PARAR TUDO** com um pedido aberto: nada é feito.

Critério de pronto: os seis passos certos, e nenhum clique de verdade recusado.
Se o touchpad for recusado, a janela diz a origem do clique; mandar essa linha.
