# T30 — Desenho da interface fora do terminal

Decisão do Flavio em 22/10/2026, a partir do desenho Opus (esforço alto, uma rodada):

1. **Opção B — janela de desktop (tkinter).** A opção A (página em `127.0.0.1`) fica descartada
   para a fase 1. Se um dia voltar, entra por cima do mesmo canal, como tarefa nova, com desenho próprio.
2. **Na fase 1, toda pergunta é respondida no terminal**, inclusive os s/n de `pesquisar`,
   `wikipedia` e `artigos`. Responder na janela fica para a fase 2.

## Por que B

- **Nenhuma porta aberta e nenhuma rede nova.** Sem servidor, não há token, `Host`, `Origin`, CORS
  nem cabeçalhos para acertar: cada uma dessas defesas seria um ponto que pode falhar.
- **Texto puro por natureza.** O widget de texto do Tk não interpreta HTML: `<script>` vindo de
  uma fonte externa aparece como letras. Não há escape para esquecer.
- **Menos código e menos superfície para a auditoria de marco (item 11).** A fase 2 (aprovar pela
  interface) também fica mais fácil de provar segura.
- **Sem dependência nova.** O tkinter vem com o Python do Windows; conferido no `.venv`
  (Python 3.14.8, Tk 9.0).
- **Custo aceito:** a janela é simples e só existe no próprio PC (acesso de fora já estava fora do
  escopo). Cada pedido que pergunta s/n exige ir ao terminal.

## Como a fase 1 funciona

- **Arquivo novo `janela.py`**, aberto com `python janela.py` dentro do terminal (o terminal continua
  aberto: é lá que se responde às perguntas). O `main.py` continua igual para quem usa só o terminal.
- **Mesmo núcleo.** A janela entrega o texto digitado a `Nucleo.processar`, o mesmo do terminal.
  Nenhuma regra nova, nenhum poder novo. Os mesmos comandos dão a mesma saída.
- **Canal da janela** (novo, no molde de `CanalTerminal` e `CanalColetor` do `main.py`):
  - `escrever` põe o texto numa fila que a janela mostra.
  - `perguntar` mostra na janela "⚠ Confirme no terminal: <pergunta>" e lê a resposta **no
    terminal**, por um `CanalTerminal` (a regra "`print` e `input` só dentro de `CanalTerminal`"
    continua valendo). Assim a confirmação do portão (`sim`, `CONFIRMO A ACAO IRREVERSIVEL`) e os
    s/n nunca nascem de um clique.
  - Sem terminal (EOF), a pergunta fica sem resposta e o código já recusa ou cancela, como hoje.
- **Fios.** O `Nucleo.processar` roda num fio de trabalho, porque o modelo pode levar 20 s ou
  mais. O Tk só é tocado pelo fio da janela: a saída chega por uma `queue.Queue`, lida com
  `after()`. Uma conversa por vez: enquanto o QUANTUM responde, "Enviar" fica desligado.
- **Botões:** "Enviar" e "Parar". "Parar" manda o comando `parar` (o freio do portão), como
  digitá-lo: entra na fila e vale quando o QUANTUM terminar o que está fazendo (a janela avisa); para
  recusar uma pergunta que já espera no terminal, responda `n` lá. Nenhum botão aprova nada.
- **Texto colado:** quebra de linha ou caractere de controle/invisível não é enviado (o `input()` do
  terminal nunca entrega isso e poderia disfarçar uma pergunta). Fechar a janela com o QUANTUM
  ocupado avisa e só fecha no segundo pedido (evita arquivo gravado pela metade).
- **Mostrado no terminal, não na janela:** o texto do portão ("Pedido de autorização", argumentos e
  simulação) sai direto no terminal; a janela só mostra "Confirme no terminal" e a pergunta.
- **Saída:** `sair` ou fechar a janela encerra o QUANTUM.
- **Nada muda em:** `autorizacao.py` (idêntico), as regras de privacidade por provedor, `dados/`
  (a janela não mostra nem lista nada de lá) e o log (nada da conversa é gravado além do que o
  terminal já grava).
- **Pendência conhecida:** os 2 avisos do `memory.py` ("não foi possível salvar") continuam
  saindo no terminal.

## Pronto (fase 1)

Testes novos provando:
- `janela.py` não importa `socket`, `http`, `urllib` nem `subprocess`, e não usa `eval`/`exec`.
- O canal da janela pergunta sempre pelo terminal; nada vindo da janela responde a uma pergunta.
- Ação de risco acima de `leitura` sem resposta no terminal é recusada.
- Texto malicioso de fonte externa (tags HTML, `<script>`, marcas de teste) chega à janela como
  texto igual ao do terminal.
- Os mesmos comandos dão a mesma saída que o terminal (`CanalColetor` como referência).
- Um teste integrado de privacidade no molde do T26, passando pela janela: nada criado em modo
  local vai a uma nuvem.
- O botão "Parar" aciona o freio.
- A lógica (controlador, fila, fio) é testada sem abrir janela; o teste que cria a janela de
  verdade é pulado se não houver tela.
- A suíte inteira passa e `autorizacao.py` não muda.

O Flavio confere à mão: abrir, conversar, `status`, `fatos`, um `pesquisar` (s/n no terminal) e
`parar`.

Execução: Sonnet, alto; revisão independente Opus, alto (entrada nova de texto e privacidade).

## Fase 2 (item 14, só depois da T29)

**Desenho e código feitos em 02-03/11/2026 (v1.47.0): ver `docs/t30f2_aprovacao_janela.md`.** As aprovações do
portão passam a ser digitadas numa janela de autorização aberta só pelo portão; `python janela.py --terminal`
mantém a fase 1 (tudo no terminal).
