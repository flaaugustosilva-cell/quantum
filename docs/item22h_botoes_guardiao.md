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
2. O texto foi mostrado até o fim. Pedido comprido só libera depois de descer até a última linha.
3. A janela está parada e descoberta há 1,2 segundo. Isso evita o clique que era para outra janela.

Recusar, parar, retirar delegações e fechar aceitam qualquer clique, porque só tiram permissão.
Pergunta que o guardião não reconhece, janela que não abre ou falha de desenho: nada é autorizado.

## O que continua sem proteção

- Um programa malicioso pode cobrir ou imitar a tela para enganar quem lê. A janela refaz o desenho a cada segundo e confere se está
  na frente, mas não vê uma camada transparente por cima.
- Um programa com poder de administrador pode instalar um mouse falso ou se passar por ferramenta de acessibilidade do Windows.
- Quem já roda na conta do Flavio continua podendo agir **fora** do guardião (abrir programas, clicar em outras janelas).
- Assistência remota também conta como clique simulado: por ela, dá para recusar e parar, mas não para autorizar.

A 22g (confirmação no celular) continua sendo o passo acima deste, para ações mais perigosas.

## O que continua digitado

- **A senha da conta `quantum-exec`**, ao abrir o guardião. Quem pede é o Windows. Guardá-la deixaria qualquer programa da conta do
  Flavio abrir coisas como `quantum-exec`.
- **A frase do verificador**, ao juntar código que governa o sistema. Ela protege o próprio guardião: um botão do guardião não deve
  aprovar a troca do guardião. Recomendação: manter.
- As perguntas que o próprio QUANTUM faz na conversa (o texto da nota, "Executar? (s/n)" de um comando sugerido) não são do guardião.

## Emergência

Se os botões não funcionarem no PC, `ferramentas\guardiao-isolado.cmd digitar` abre o modo antigo. O guardião nunca volta sozinho a ele.

## Tarefas com várias ações

A tela aceita um pedido com várias linhas. A lista de ações do plano "tarefa inteira na tela" cabe nela sem protocolo novo: a
resposta fica presa ao código do texto inteiro.

## Teste no PC (falta fazer)

O GitHub não tem mouse de verdade; só o PC mostra se o mouse e o **touchpad** do Flavio são aceitos.

1. PowerShell como administrador: `powershell -ExecutionPolicy Bypass -File ferramentas\preparar-conta-guardiao.ps1`.
2. Abrir `ferramentas\guardiao-isolado.cmd` e digitar a senha. Aparece a janela "QUANTUM: guardião".
3. No QUANTUM, `criar nota teste_botao`. Clicar em **Recusar**: a nota não é criada.
4. Repetir e clicar em **Autorizar** com o mouse; repetir com o touchpad (toque e botão). A nota é criada nas duas vezes.
5. `agir janela` no Bloco de Notas e `agir digitar oi`: um botão para a captura, dois para a ação.
6. Clicar em **PARAR TUDO** com um pedido aberto: nada é feito.

Critério de pronto: os seis passos certos, e nenhum clique de verdade recusado.
Se o touchpad for recusado, a janela diz a origem do clique; mandar essa linha.
