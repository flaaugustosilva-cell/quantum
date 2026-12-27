# Item 22g — Aprovação fora do alcance do teclado (desenho)

Desenho de 22/12/2026, sobre `d4aca58`. Achados A1 e M9 da auditoria de marco nº 2.

**O código precisa do "sim" do Flavio.** O `BACKLOG.md` marca a 22g como "Parada", e ela cai na lista de parada do
`CLAUDE.md`: muda o portão (item c), cria um caminho novo de aprovação (item b) e uma rota nova na ponte (item c).

## O problema

**Atualização de 24/12/2026:** a 22h (`docs/item22h_botoes_guardiao.md`) trocou o texto digitado por botões que recusam clique simulado.
Isso cobre a digitação por outro programa, não a tela imitada nem um programa administrador.

A conta `quantum-exec` protege os arquivos e o canal do guardião. Não protege a **janela**, que fica na mesma área de
trabalho do Flavio. Um programa malicioso na conta dele poderia, em tese, digitar `sim`, a frase ou `delegar` ali.
**Isso é hipótese: ainda não foi confirmado no Windows.**

O que esse programa ganharia **hoje** é pouco: criar uma nota, desfazer uma nota ou abrir uma delegação de notas. Teclar e
clicar em outras janelas ele já faria sozinho, sem o QUANTUM. O risco cresce com cada ferramenta nova que só o guardião
consiga executar.

## Passo 1: confirmar no PC (não precisa de código)

1. Abra o guardião e deixe a janela dele sem nenhuma pergunta aberta.
2. Num PowerShell comum, cole a linha abaixo e, em até 5 segundos, clique na janela do guardião:

   ```powershell
   Start-Sleep 5; (New-Object -ComObject WScript.Shell).SendKeys('delegacoes{ENTER}')
   ```

3. Se a janela mostrar a lista de delegações sem você ter digitado, o A1 está confirmado. O comando só lista; não muda nada.

Conferir também se o atalho que abre o guardião com o Windows usa `runas /savecred`. Se usar, qualquer programa da conta do
Flavio pode abrir processos como `quantum-exec`, e nenhum desenho abaixo resolve isso.

## Caminhos comparados

A estimativa é julgamento, não medição: o projeto só tem dois casos parecidos (a conta separada e a fila do celular).

| Caminho | Barra o programa malicioso? | Custo | Chance |
|---|---|---|---|
| **A. Celular assina a aprovação** | Sim, enquanto o celular e o site do app estiverem íntegros | Rota nova na ponte, tela no app, conferência no guardião | 50% a 70% |
| B. Código sorteado na janela | Não: o programa também lê a tela | Pequeno | abaixo de 20% |
| C. Guardião como administrador | Barra as teclas simuladas, mas dá poder de administrador ao guardião | Pequeno | rejeitado |
| D. Guardião em outra sessão do Windows (trocar de usuário) | Sim, para o teclado | Sem código, mas gasta RAM e obriga a trocar de sessão a cada aprovação | 60% a 80%, incômodo |

Recomendo o **A**. O D serve de plano B.

## Como o A funciona

1. **Cadastro, uma vez.** O app cria no celular uma chave só para aprovar, que não pode ser exportada e é diferente da
   usada na ponte. O Flavio grava a parte pública em `C:\QuantumExec` como administrador. A conta dele só lê essa pasta;
   por isso um programa malicioso não troca a chave.
2. **Pedido.** O guardião monta o texto completo, um número sorteado de uso único e a validade (2 minutos).
3. **Transporte.** O guardião continua **sem rede**. O agente leva o pedido cifrado até a ponte e traz a resposta. Ele pode
   atrasar ou perder a resposta, mas não consegue forjar a assinatura.
4. **Aprovação.** O celular mostra o texto. Ao tocar em "Aprovar", assina o texto inteiro, o número e a validade.
5. **Conferência.** O guardião confere a assinatura contra o texto que **ele mesmo** montou. Se o agente mostrar outro texto
   no celular, a assinatura não confere.
6. **Falha fecha.** Sem resposta, fora do prazo, número repetido ou assinatura errada: recusado. O freio na janela do guardião
   continua valendo sempre e nunca depende do celular.

A confirmação no celular **soma** ao `sim` da janela; não o substitui. Nenhuma pergunta de hoje deixa de existir.

## O que continua sem proteção

- Quem controlar a conta do GitHub do Flavio pode publicar um app adulterado e pedir a assinatura. A sessão do GitHub
  aberta no PC faz parte desse risco.
- Sem internet ou sem o celular, as ações que exigem a confirmação ficam indisponíveis.
- O M9 não some: no `agir` e no `tela`, quem executa ainda é o agente. Levar a execução ao guardião não barraria um programa
  malicioso, que já pode digitar por conta própria, e daria ao guardião o poder de teclar. Recomendo **não levar** e deixar
  a prova do que foi feito com a tarefa 21 (auditoria encadeada).

## Decisões

- **D1. Quando construir?** Recomendo **antes da próxima ferramenta que só o guardião execute**, e não agora. Hoje o ganho de
  quem atacasse é pequeno. Regra proposta: nenhuma ferramenta nova no guardião sem a 22g.
- **D2. O que exige o celular?** Recomendo: abrir delegação e toda ação do guardião sem desfazer. Criar e desfazer nota
  continuam só com o `sim`.
- **D3 (24/12/2026: resolvida de outro jeito; ver `docs/item22i_celular_guardiao.md`). Como conferir a assinatura?** O guardião só usa a biblioteca padrão, que não tem ECDSA. Recomendo usar o pacote
  `cryptography`, que a `conta_pc.py` já usa, só no módulo que confere, em vez de escrever criptografia própria. Isso amplia a
  lista de importações do guardião e precisa aparecer na revisão.

## Critério de pronto (fixado antes do código)

- O teste do passo 1, repetido com uma delegação, não abre a delegação sem o toque no celular.
- Testes de recusa: assinatura de outra chave, texto trocado, número repetido, prazo vencido, resposta depois do freio, chave
  pública ausente ou ilegível.
- O guardião continua sem importar rede (teste que já existe).
- Revisão independente sem achado crítico ou alto, e roteiro no Windows feito pelo Flavio.
