# Roteiro do guardião no Windows (02.2f)

Para o Flavio, depois da verificação com a frase e antes do "pode juntar" da 02.2f. Leva uns 10 minutos.
Use a pasta de verificação (worktree), não a pasta de uso diário. Nada aqui usa internet, a não ser o passo 5,
que é opcional.

## O que você vai ver

Duas janelas do PowerShell:
- **Janela A, o guardião:** mostra os pedidos e é onde você responde `sim`, `s`, `n` ou digita `parar`.
- **Janela B, o QUANTUM:** funciona como sempre. Quando algo precisar da sua aprovação, ela avisa
  "Pedido de aprovação enviado ao terminal do guardião: responda lá".

## Passos

1. **Janela A.** Na pasta da verificação, rode `python iniciar_guardiao.py`.
   Deve aparecer "Pronto. Agora abra o QUANTUM no outro terminal."
2. **Janela B.** Na mesma pasta, rode `python main.py`.
   Deve aparecer "✓ Guardião conectado".
3. **Nota (o guardião executa).** Na janela B, digite `criar nota teste-guardiao`.
   - O pedido e a simulação aparecem na janela A. Responda `sim` lá.
   - Confira que a nota foi criada e anote o código que aparece.
   - Digite `desfazer` na B para ver a lista; depois `desfazer <código>` e responda `sim` na A.
4. **Recusa.** Repita o passo 3 com outro nome e responda `n` na janela A.
   A janela B deve dizer "Nada foi criado." e nenhuma nota nova pode existir.
5. **Leitura externa (opcional, usa internet).** Na B, digite `wikipedia átomo`.
   - A janela A mostra exatamente o que vai sair e para onde.
   - Responda `s` e confira que a resposta chega na B.
6. **Freio no guardião.**
   - Faça um novo pedido na B, por exemplo `wikipedia luz`.
   - Quando a pergunta aparecer na A, digite `parar` lá.
   - A B deve recusar esse pedido e também os próximos, inclusive `seguranca` e `biblioteca`, até você reiniciar
     os dois programas.
7. **Interromper no QUANTUM.**
   - Reinicie os dois programas.
   - Faça um pedido e, com a pergunta aberta na A, aperte Ctrl+C na B.
   - Em menos de 1 segundo a pergunta some da A ("Pergunta retirada") e a B diz que foi recusado.
   - Depois digite `parar` na B: o freio liga, e a A mostra que recebeu o freio.
8. **Sem guardião.** Feche a A com `sair` e rode `python main.py` na B.
   - Deve aparecer o aviso "O guardião não está aberto".
   - `criar nota x` primeiro pede o texto; depois de digitar o texto e `fim`, deve ser recusado.
9. **Segundo guardião.** Com um guardião aberto, tente abrir outro numa terceira janela.
   Ele deve falhar avisando "talvez outro guardião já esteja aberto", e o primeiro continua funcionando.
10. **Memória e CPU.** Com o guardião parado esperando, abra o Gerenciador de Tarefas e olhe o processo `python`
    da janela A. A meta é menos de 100 MB e quase 0% de CPU.

11. **Transcrição comparada.** Copie o texto da janela B dos passos 3 a 5 e compare com o mesmo uso antes do guardião.
    As únicas diferenças aceitas são: a linha "Pedido de aprovação enviado ao terminal do guardião: responda lá", a
    pergunta s/n que não aparece mais na B e a linha "✓ Guardião conectado" no início.

Limite conhecido: só um QUANTUM por vez conversa com o guardião. Com a janela `--sempre` aberta, um segundo
`python main.py` não consegue aprovar nada (falha fechada).

## O que me mandar

Escreva "roteiro do guardião ok". Se algum passo falhar, mande o número do passo e uma foto da tela; não precisa
explicar mais nada.

Com o roteiro ok, o "pode juntar" junta 02.2a até 02.2f de uma vez.
