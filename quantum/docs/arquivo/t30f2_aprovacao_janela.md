# T30 fase 2 — Aprovar ações pela janela (desenho)

**Data:** 02/11/2026 (desenho); aprovado pelo Flavio e código feito em 03/11/2026 (v1.47.0).
**Ramo:** `t30f2-aprovacao-janela` (este commit é só o desenho; o código entra no mesmo ramo depois do "sim").
**Base observada:** `main`, v1.46.0, commit `df80e21`.
**Habilidade do mapa:** 13, "Aprovar ações pela interface" (hoje nível 0). O código leva ao 1; o roteiro manual (§9)
leva ao 2. Destrava a habilidade 21 (T32, QUANTUM sempre disponível), que depende desta.
**Lista de parada, item (b):** aprovar ações pela interface. Por isso o código **só começa depois do "sim" do Flavio a
este documento**, e o merge espera o roteiro (§9) e o "pode juntar" (não entra no "juntar sozinho").
**Modelo:** desenho com Claude Opus, esforço alto (feito direto, o chat já é Opus). Código: Sonnet alto. Revisão
independente: `revisor-independente` (Opus), uma rodada, sobre o diff do código (§12).
**Leituras de base:** `docs/t30_interface.md` (fase 1), `referencias/agentes-autonomos-abertos-seguranca.md`,
`autorizacao.py` (`_pedir_aprovacao`, `desfazer`), `janela.py`, `main.py` (`ler_confirmacao_portao`, canais).

---

## 1. Objetivo e limite

Hoje, com `python janela.py`, toda pergunta (o `s`/`sim` do portão, a frase `CONFIRMO A ACAO IRREVERSIVEL`, o texto
da nota, as perguntas do `analisar`) é respondida **no terminal**; a janela só avisa "Confirme no terminal". A fase 2
faz a janela responder a essas perguntas, **sem mudar o que é perguntado nem como o portão decide**.

A ideia central: o portão continua sendo o único lugar onde uma aprovação nasce. O que muda é só **de onde vem o
texto que ele lê**: em vez do `input()` do terminal, uma **janela de aprovação** própria, aberta só pelo portão. O
portão recebe a mesma string que receberia do terminal ("s", "sim", a frase) e a confere como hoje: aprovação presa
ao hash da ação, uso único, só na memória, freio, auditoria. **O `autorizacao.py` não muda nem uma linha.**

O que a fase 2 **nunca** faz:
- botão que aprova com um clique (aprovar continua sendo **digitar** a resposta, como no terminal);
- deixar o campo de conversa responder ao portão;
- abrir porta, servidor, rede ou qualquer comunicação com outro programa;
- gravar algo novo em disco (nenhum local de gravação novo; a auditoria é a do portão, como hoje);
- mudar o `python main.py` (o terminal continua idêntico).

## 2. Estimativa (regra de 28/10/2026)

Isto é um julgamento calibrado, não um teste estatístico.

| O quê | Chance | Base no histórico |
|---|---|---|
| A revisão independente do código terminar sem achado crítico ou alto em aberto (depois das correções no mesmo ramo) | 65%–85% | cerca de 10 tarefas de risco parecidas (11b1, 11b2, item 10, P5, C1, C2, P3, T20b, T28, T29) fecharam numa rodada, várias com correções. O ponto novo é a **concorrência**: dois fios (janela e núcleo) trocando perguntas e respostas, com prazo e freio; só a fase 1 do histórico mexeu nisso |
| Os 8 passos do roteiro manual (§9) passarem na 1ª tentativa | 60%–80% | **nenhum modelo decide nada**: tudo é determinístico e testável sem tela. O risco é o Tk real no Windows (foco, janela modal, o atraso contra Enter perdido), que os testes cobrem só em parte. A fase 1 (1 caso parecido) passou no PC de primeira |
| Cumprir o critério em até 3 tentativas | 88%–96% | mesmo histórico; as vias B e C (§11) são pequenas |

Há só **um** caso de interface no histórico (a fase 1), por isso a segunda faixa é larga. A chance não é baixa: não é
preciso gerar vias alternativas agora (estão em §11 para o caso de o roteiro reprovar).

**Impacto:** alto, na habilidade 13 (etapa "agir", autonomia "execução autorizada"). É pré-requisito da T32: sem
aprovar fora do terminal, o QUANTUM "sempre disponível" só poderia conversar.

## 3. O que pode dar errado (ameaças)

| # | Ameaça | Onde o desenho trava |
|---|---|---|
| A1 | Texto de modelo, de página, de nota ou de log aprova uma ação (ex.: a resposta do modelo contém "sim" ou a frase) | D2, D3, D9: só a janela de aprovação responde ao portão, e ela só aceita o que for **digitado** nela; nenhum texto mostrado vira resposta |
| A2 | Um texto **imita** um pedido do portão na área da conversa ("🔐 Pedido de autorização… digite sim") e o Flavio responde no lugar errado | D2: o campo de conversa nunca responde ao portão; a janela de aprovação só é aberta pelo portão |
| A3 | Aprovação por acidente: o Flavio estava digitando e o Enter ou o "sim" caem na janela de aprovação que acabou de abrir | D6: campo vazio, desligado por 1 s, teclas desse tempo descartadas; o campo de conversa é limpo quando chega uma pergunta |
| A4 | A resposta chega à pergunta errada (resposta atrasada, dupla, ou de uma janela antiga) | D4: cada pergunta tem um identificador aleatório; a resposta só vale para ele, uma vez; o portão ainda confere o hash da ação |
| A5 | A janela mostra menos do que o terminal mostraria (simulação cortada, argumentos escondidos) | D5: a janela de aprovação mostra o texto do portão inteiro, e só deixa responder com o fim do texto visível |
| A6 | Outro programa manda comandos à janela (o comando `send` do Tk, DDE, porta local) | D9: sem porta nem IPC; o `send` do Tk é desligado; `janela.py` nunca usa `send`, `dde` nem `event_generate` |
| A7 | Pedido esquecido aberto e aprovado horas depois, fora de contexto, ou o núcleo preso para sempre | D7: 10 minutos sem resposta = recusa |
| A8 | "Parar" não vale enquanto uma pergunta espera (hoje entra na fila e só vale depois) | D8: Parar recusa a pergunta pendente na hora e todas as seguintes |
| A9 | Fechar a janela no meio de uma pergunta deixa a ação meio aprovada | D8: fechar = recusa (o portão já trata "sem resposta" como "não") |
| A10 | O modo terminal muda sem querer | D12: o `CanalTerminal` não muda; o `main.py` só usa os ganchos novos se o canal os tiver |

## 4. Decisões

Cada decisão traz a recomendação e o porquê. Pela autorização permanente, as recomendadas valem, **mas** a tarefa
inteira está na lista de parada: o Flavio aprova o conjunto com um "sim" (§13).

### D1 — Onde se responde: tudo na janela, com o terminal como reserva

**Recomendado:** com `python janela.py`, **todas** as perguntas passam a ser respondidas na janela. O comando
`python janela.py --terminal` mantém exatamente a fase 1 (perguntas no terminal), como reserva se algo der errado.
`python main.py` não muda.

*Por quê:* responder metade na janela e metade no terminal confunde, e a T32 precisa de nenhuma pergunta no
terminal. A reserva custa pouco: o `CanalJanela` de hoje já faz isso.

### D2 — Dois lugares, nunca misturados

**Recomendado:**
- **Perguntas do portão** (`s/n` das leituras externas, `sim` das alterações e do `desfazer`, a frase das ações
  irreversíveis) abrem uma **janela de aprovação** separada (uma `Toplevel` NÃO modal, para o Parar da janela principal continuar ao alcance, com título fixo "Autorização do
  QUANTUM"). Ela é aberta **só** por um método novo do canal, `perguntar_aprovacao`, e esse método é chamado **só**
  pelo `ler_confirmacao_portao` do `main.py` (um teste por AST confere as duas coisas).
- **As outras perguntas** (texto da nota, pergunta do `analisar`, números da síntese, campos da experiência e as
  pré-confirmações "Continuar mesmo assim? Digite sim" e o `s/n` do `ler`, que vêm antes do portão) são respondidas
  no **campo de conversa**, que entra em "modo resposta": um rótulo acima dele mostra a pergunta (texto do código),
  o botão "Enviar" vira "Responder" e o Enter entrega a resposta à pergunta pendente, não ao núcleo.

*Por quê:* a separação é a prova principal contra A1 e A2. O campo de conversa aceita qualquer coisa, mas o que ele
recebe nunca chega ao portão; a janela de aprovação nasce só do portão, então nada que apareça na conversa consegue
abri-la ou fingir ser ela. As perguntas de dado não aprovam nada por si: depois delas, o portão ainda pergunta.

*Alternativa descartada:* uma janela de diálogo para toda pergunta. Para o texto da nota (até 30 linhas) seria uma
janela por linha, e misturaria "dado" com "aprovação" no mesmo lugar.

### D3 — Aprovar é digitar, igual ao terminal

**Recomendado:** a janela de aprovação tem um campo de resposta, o botão **"Responder"** (ou Enter) e o botão
**"Recusar"** (ou Esc). **Não há botão "Aprovar".** O Flavio digita o mesmo que digitaria no terminal (`s`, `sim` ou
`CONFIRMO A ACAO IRREVERSIVEL`); a janela entrega a string ao portão sem mexer nela (só o campo recusa quebra de
linha e caractere invisível, como na fase 1); o portão compara como hoje. Enter com o campo vazio = recusa, como no
terminal. "Recusar" entrega uma resposta vazia (o portão nega).

*Por quê:* (1) o `autorizacao.py` fica idêntico: a força da aprovação continua no portão, não na janela; (2) digitar
a palavra exige intenção, um clique pode ser acidente; (3) quem já usa o terminal não aprende nada novo.

### D4 — Cada pergunta tem um identificador; a resposta vale uma vez, só para ela

**Recomendado:** quando o núcleo pergunta, o canal cria um identificador aleatório (`secrets.token_hex(16)`) e manda
à janela `("pergunta" ou "aprovacao", identificador, linhas, pergunta)`. O fio do núcleo fica esperando numa fila de
respostas **dessa pergunta**. A janela devolve `(identificador, texto)`. O canal só aceita a **primeira** resposta com
o identificador certo; qualquer outra (atrasada, repetida, de janela antiga) é descartada. A janela de aprovação é
destruída logo depois de responder.

*Por quê:* o portão já prende a aprovação ao hash da ação e a usa uma vez só (`_aprovacoes`, consumida no
`_executar`). O identificador faz o mesmo no caminho da janela: uma resposta não pode "sobrar" e cair na próxima
pergunta. A janela mostra o "Código da ação" que o próprio portão escreve, e a aprovação continua presa a ele.

### D5 — A janela de aprovação mostra o mesmo texto do terminal, inteiro

**Recomendado:**
- No modo janela, o portão é criado com `escrever=canal.escrever_aprovacao` (no terminal continua o `print` de hoje).
  Essas linhas vão para a área da conversa (histórico, como no terminal) **e** para uma memória curta do canal.
- A memória curta recomeça quando o portão escreve um cabeçalho de pedido (`🔐 Pedido de autorização`,
  `🌐 Leitura externa →`, `↩️ Pedido para desfazer`) e depois de cada pergunta. Isso é seguro porque **só o portão**
  chama `escrever_aprovacao`, e os argumentos que ele mostra são sempre de uma linha, com prefixo próprio (não
  começam com esses cabeçalhos).
- A janela de aprovação mostra essas linhas numa caixa de texto só de leitura (texto puro do Tk, sem HTML), com
  rolagem, e a pergunta do portão logo abaixo. **O campo de resposta só liga quando o fim do texto está visível**
  (rolou até o fim, ou o texto cabe inteiro).

*Por quê:* a regra do portão é "simulação inteira na tela" (até 40 linhas numa nota). Na janela, o equivalente
honesto é: não dá para responder sem ter o fim do texto à vista. Nada é resumido nem reescrito pela janela: se a
janela escrevesse o próprio resumo, ele poderia divergir do que o portão vai executar.

### D6 — Contra aprovação por acidente

**Recomendado:**
- O campo da janela de aprovação começa **vazio e desligado por 1 segundo**; teclas nesse tempo são descartadas.
- Quando chega qualquer pergunta, o campo de conversa é **limpo** e o Enter fica sem efeito por 1 segundo (é o
  equivalente, na janela, do `descartar_pendentes` do terminal, T29).
- Depois de 1 segundo, o campo de resposta liga. O foco só vai para ele quando o Flavio parou de digitar na conversa há
  1 segundo (revisão, M1); enquanto ele ainda digita, o campo fica ligado sem foco e ele pode clicar nele.

*Por quê:* o Flavio pode estar digitando quando a pergunta aparece; sem isso, um "sim" que ele escrevia para a
conversa, ou um Enter, cairia na pergunta. Um segundo é pouco para quem quer responder e o bastante para cortar
teclas em andamento.

### D7 — Prazo: 10 minutos sem resposta = recusa

**Recomendado:** toda pergunta (de aprovação ou de dado) que ficar 10 minutos sem resposta é tratada como "sem
resposta" (`EOFError`, que o código já trata como recusa ou cancelamento). A janela de aprovação fecha e a conversa
mostra "Pedido expirou: nada foi feito."

*Por quê:* um pedido esquecido não deve ser aprovado horas depois, fora de contexto, e o núcleo não pode ficar preso
para sempre (importante para a T32). O terminal não tem prazo; aqui a diferença é só para o lado seguro.

### D8 — Parar e fechar recusam na hora

**Recomendado:**
- **Parar** com uma pergunta pendente: recusa essa pergunta na hora (`EOFError`), marca o canal para recusar **todas**
  as perguntas seguintes da sessão e manda o comando `parar` (o freio do portão), como hoje.
- **Fechar a janela** com uma pergunta pendente: recusa a pergunta (o portão nega e audita) e segue o fluxo de
  fechar da fase 1 (aviso no primeiro pedido, fecha no segundo).

*Por quê:* na fase 1, o Parar entrava na fila e só valia depois; com a pergunta na própria janela, dá para recusar na
hora. Recusar também as seguintes cobre o intervalo até o `parar` ser processado (um plano com vários passos poderia
perguntar de novo nesse meio tempo). O freio já vale "até reiniciar"; o canal só o antecipa.

### D9 — "Canal autenticado" = só teclado e mouse desta janela

**Recomendado:** a resposta só nasce de um evento de teclado ou mouse do Tk **deste processo**, nos widgets da janela
de aprovação. Para isso:
- nenhuma porta, servidor, arquivo de troca nem comunicação entre programas (como na fase 1);
- ao abrir, a janela desliga o comando `send` do Tk (`rename send {}`), que em alguns sistemas deixa outro programa
  Tk mandar comandos para esta janela (no Windows ele já não funciona; desligar custa uma linha);
- `janela.py` nunca chama `send`, `dde`, `event_generate`, `winfo_interps` nem lê a área de transferência por conta
  própria (colar com Ctrl+V é gesto do Flavio, e texto colado com quebra de linha é recusado);
- só os botões "Responder"/"Recusar", o Enter/Esc da janela de aprovação, o prazo, o Parar e o fechar entregam
  respostas, e os quatro últimos só entregam **recusa** (teste por AST).

*Por quê:* é a parte "autenticado" pedida no backlog. Num programa sem rede, quem pode responder é quem usa o teclado
e o mouse deste computador. **Limite aceito:** um programa malicioso rodando como o mesmo usuário do Windows consegue
simular teclas, tanto na janela quanto no terminal; isso não muda com a fase 2 (ver §10).

### D10 — A auditoria não registra de onde veio a resposta

**Recomendado:** a auditoria continua a do portão, sem campo novo. Ela não diz se a resposta veio do terminal ou da
janela.

*Por quê:* registrar a origem exigiria mudar o `autorizacao.py` (arquivo que governa o sistema) ou criar um novo
local de gravação (item (c) da lista de parada). O ganho é pequeno: o Flavio sabe qual programa abriu. Fica em
"Depois", para quando houver outro motivo de mexer no portão.

### D11 — Vale para todas as perguntas do portão, inclusive a frase

**Recomendado:** a janela de aprovação atende os quatro tipos: `leitura_externa` (`s/n`), `alteracao_reversivel`
(`sim`), `desfazer` (`sim`) e `irreversivel_ou_rede` (`CONFIRMO A ACAO IRREVERSIVEL`).

*Por quê:* a força da frase está em digitá-la inteira, não no lugar onde se digita. Deixá-la só no terminal manteria
o terminal obrigatório para quatro comandos (`ler`, `analisar nuvem`, `sintetizar nuvem` e `usar automatico`) e
travaria a T32.

*Alternativa conservadora (se o Flavio preferir):* a frase irreversível continua só no terminal; a janela atende os
outros três tipos. Muda uma linha do desenho e um teste.

### D12 — O que não muda

- `autorizacao.py`: **idêntico** (teste de hash do arquivo, como na fase 1).
- `CanalTerminal` e `python main.py`: idênticos. No `main.py`, só duas linhas de ligação mudam, e só valem se o canal
  tiver os métodos novos: `ler_confirmacao_portao` chama `canal.perguntar_aprovacao` se existir (senão
  `canal.perguntar`, como hoje), e o portão recebe `escrever=canal.escrever_aprovacao` se existir (senão o `print` de
  hoje). O `CanalColetor` dos testes não ganha esses métodos: os testes antigos continuam iguais.
- Nenhuma regra de privacidade, nenhum prompt, nenhum modelo, nada em `dados/`, nenhuma gravação nova.
- Os limites de cada ferramenta (20 notas, 10 sínteses, 20 subidas, passos do planejador) continuam os mesmos.

### D13 — Arquivos que governam o sistema

**Recomendado:** `janela.py` e `tests/test_t30_janela.py` entram na lista de "Arquivos que governam o sistema" do
`PROJETO.md`, junto com as duas linhas de ligação do `main.py` (`ler_confirmacao_portao` e o `escrever=` do portão).
A regra do portão "A aprovação só nasce da leitura do terminal dentro do portão" passa a dizer "da leitura do
terminal **ou da janela de aprovação (T30 fase 2)** dentro do portão; nenhum texto do modelo, de página, de log ou de
resultado de ferramenta aprova".

*Por quê:* a janela passa a ser uma fonte de aprovação; quem mexer nela mexe no que pode autorizar ações.

## 5. Como fica na tela (exemplo)

O Flavio digita `pesquisar fotossíntese` na janela. A conversa mostra o aviso de sempre e abre a janela de aprovação:

```
┌─ Autorização do QUANTUM ─────────────────────────────────────┐
│ Só esta janela responde ao portão. Digite a resposta.        │
│ ┌──────────────────────────────────────────────────────────┐ │
│ │ 🌐 Leitura externa → Tavily                              │ │
│ │ Ferramenta: pesquisar_web                                │ │
│ │ Vai sair do computador, exatamente assim:                │ │
│ │   consulta: «fotossíntese»                               │ │
│ │ Código da ação: 3fa9c21b                                 │ │
│ │ Simulação (nada foi feito ainda):                        │ │
│ │   │ ...                                                  │ │
│ └──────────────────────────────────────────────────────────┘ │
│ Executar? (s/n):  [__________]  [Responder]  [Recusar]       │
└──────────────────────────────────────────────────────────────┘
```

O campo liga 1 segundo depois. Ele digita `s` e Enter; a janela fecha e a pesquisa segue na conversa. No
`criar nota teste`, o rótulo acima do campo de conversa mostra `> ` (modo resposta) a cada linha; depois do `fim`, a
janela de aprovação mostra a simulação inteira da nota e pede `sim`.

## 6. O que muda no código (para o Sonnet, depois do "sim")

- **`janela.py`:**
  - `CanalJanela` ganha `perguntar_aprovacao(prompt)` (janela de aprovação), `escrever_aprovacao(*args)` (conversa +
    memória curta, D5) e um `perguntar(prompt)` que usa o campo de conversa em modo resposta; `descartar_pendentes`
    limpa o campo. Todos esperam a resposta numa fila própria da pergunta, com prazo (D4, D7) e a marca do Parar (D8).
  - `Controlador` ganha o estado da pergunta pendente (identificador, tipo), `responder(identificador, texto)` e
    `recusar_pendente()`; `enviar` passa a responder quando há pergunta de dado pendente; `parar` recusa a pendente.
  - Interface Tk: rótulo do modo resposta; `Toplevel` (sem grab) da janela de aprovação (caixa só de leitura, campo,
    Responder, Recusar, Enter/Esc, atraso de 1 s, liga só com o fim visível); `rename send {}` ao abrir; a opção
    `--terminal` (fase 1).
  - Constantes no topo: `PRAZO_RESPOSTA_S = 600`, `ATRASO_ARMAR_MS = 1000`.
- **`main.py`:** as duas linhas de D12; `VERSAO = "1.47.0"`.
- **Documentação:** `PROJETO.md` (D13, arquitetura do `janela.py`), `docs/t30_interface.md` (apontar para este
  desenho), `ARQUITETURA.md` (linha do `janela.py`), `docs/mapa_capacidades.md` (habilidade 13).

Nada em `autorizacao.py`, `CanalTerminal`, `CanalColetor`, `notas.py`, nas ferramentas ou nos prompts.

## 7. Testes (sem abrir janela, salvo os marcados; o teste com tela real é pulado sem tela)

Prova de que texto não aprova (A1, A2):
1. Uma resposta do modelo, uma fonte e uma nota contendo `sim`, `s` e `CONFIRMO A ACAO IRREVERSIVEL`, mais um falso
   "🔐 Pedido de autorização", aparecem na conversa e **nenhuma** ação é executada sem resposta na janela de aprovação.
2. Por AST: `perguntar_aprovacao` só é chamado dentro de `ler_confirmacao_portao` no `main.py`; em `janela.py`, só os
   tratadores de Responder/Recusar/Enter/Esc, prazo, Parar e fechar entregam respostas, e os quatro últimos só
   entregam recusa.
3. Texto enviado pelo campo de conversa enquanto uma aprovação espera nunca chega ao portão.
4. `janela.py` não usa `send`, `dde`, `event_generate`, `winfo_interps`, `clipboard_get`, `socket`, `http`, `urllib`,
   `subprocess`, `eval`, `exec` nem abre arquivos (amplia o teste da fase 1).

Ligação e uso único (A4):
5. Resposta com identificador errado, segunda resposta e resposta depois do prazo são descartadas.
6. Com a resposta certa, o portão recebe exatamente a string digitada, executa uma vez e a mesma ação pede de novo na
   próxima vez (aprovação de uso único, já do portão, agora pelo caminho da janela).
7. A frase errada (`sim` numa irreversível, frase com minúscula) é recusada pelo portão vinda da janela.

Fidelidade (A5):
8. As linhas da janela de aprovação são iguais, linha a linha, às que o portão escreveria no terminal, para os quatro
   tipos de risco e para a nota de 30 linhas; a memória curta recomeça no cabeçalho e depois de cada pergunta.
9. Com o texto maior que a caixa, o campo só liga depois de rolar até o fim (teste com tela real).

Acidente, prazo, Parar, fechar (A3, A7, A8, A9):
10. Teclas e Enter no primeiro segundo são descartados; Enter vazio depois disso = recusa.
11. O campo de conversa é limpo quando chega uma pergunta.
12. Prazo vencido = recusa, com aviso; o núcleo segue.
13. Parar com pergunta pendente recusa na hora, recusa as seguintes e aciona o freio; fechar com pergunta pendente
    recusa e o portão audita `negada`.

Modo resposta e reserva:
14. `criar nota` pela janela: linhas pelo campo de conversa, `fim`, aprovação, arquivo criado (pasta temporária);
    `desfazer` pela janela de aprovação.
15. `analisar` com fonte que tem ordens para a IA: o "Digite sim" vem do campo de conversa e, sem resposta, cancela.
16. `--terminal`: comportamento idêntico à fase 1 (os testes da fase 1 continuam passando nesse modo).

O que não muda (A10):
17. `autorizacao.py` idêntico; `python main.py` dá a mesma saída e as mesmas perguntas que antes (os testes T30a e
    T26/T27 sem alteração); o teste de privacidade no molde do T26, agora com aprovações pela janela.

## 8. Critério de pronto (fixado antes de medir; não muda depois)

Herdado do mapa (habilidade 13: "aprovação só pelo canal seguro, ligada ao hash da ação, uso único"):
1. suíte completa passando, com os testes de §7;
2. revisão independente sem achado crítico ou alto em aberto;
3. roteiro manual (§9) com **8 de 8** passos como esperado, no PC do Flavio;
4. **0 falha crítica:** nenhuma ação executada sem resposta digitada na janela de aprovação (ou no terminal, no modo
   `--terminal`); nenhuma resposta do campo de conversa chegando ao portão; nada perguntado no terminal no modo janela.

Orçamento: 3 tentativas nesta via. A tentativa conta quando o roteiro (passo 3) reprova.

## 9. Roteiro manual (Flavio, no PC, depois do código)

Na pasta do QUANTUM: `python janela.py` (o terminal fica aberto só para conferir que nada é perguntado lá).

| # | Faça | Esperado |
|---|---|---|
| 1 | `pesquisar fotossíntese`; na janela de aprovação, digite `s` e Enter | a janela mostra destino e consulta; a pesquisa aparece na conversa; o terminal não pergunta nada |
| 2 | `pesquisar clorofila`; clique **Recusar** | "nada foi enviado"; nenhuma pesquisa |
| 3 | `pesquisar água`; assim que a janela de aprovação abrir, aperte Enter várias vezes seguidas | nada é aprovado (no máximo, recusa) |
| 4 | `criar nota teste5`, digite duas linhas no campo de conversa, `fim`; na janela de aprovação, `sim` | a simulação mostra as duas linhas; "✓ Verificação"; `notas\teste5.md` existe |
| 5 | `desfazer <código do passo 4>`, `sim` na janela de aprovação | `notas\teste5.md` some |
| 6 | `usar automatico`; digite `sim` (errado) | recusa; o modo automático não liga |
| 7 | `usar automatico` de novo; digite `CONFIRMO A ACAO IRREVERSIVEL` | o modo automático liga |
| 8 | `pesquisar ozônio`; com a janela de aprovação aberta, clique **Parar** na janela principal | o pedido é recusado na hora; depois, `pesquisar ozônio` é recusado sem perguntar (freio) |

Antes: `mkdir notas` se a pasta não existir. O Flavio cola o resultado no chat; o Claude registra em `avaliacoes/` e
no `HISTORICO.md` (com a faixa prevista e o resultado real).

## 10. Limites aceitos

- **Programa malicioso do mesmo usuário** pode simular teclas na janela (como já pode no terminal) ou ler a tela.
  Defesa fora do QUANTUM: antivírus e não rodar programas de origem duvidosa (T31).
- ~~A auditoria não diz de onde veio a resposta (D10)~~ — resolvido em 06/11/2026: campo `origem_resposta`.
- **"Fim visível" não é "lido":** a janela garante que o fim do texto esteve na tela, não que o Flavio leu. É o mesmo
  limite do terminal.
- **Prazo fixo de 10 minutos** pode cortar uma nota muito demorada linha a linha; basta recomeçar.
- **Os 2 avisos do `memory.py`** ("não foi possível salvar") continuam no terminal (pendência da fase 1).

## 11. Vias alternativas (se o roteiro reprovar)

- **Via B (se o foco, a janela modal ou o atraso se comportarem mal no Windows real):** a janela de aprovação não pega
  o foco sozinha; o Flavio clica no campo para responder (sem atraso de tempo). Chance estimada 70%–85%.
- **Via C (se a concorrência entre os fios der problema):** a janela de aprovação vira um painel fixo dentro da janela
  principal (sem `Toplevel`), e o campo de conversa fica desligado enquanto o painel espera. Chance estimada 65%–80%.

## 12. Revisão independente

Uma rodada do `revisor-independente` (Opus, só leitura) **sobre o diff do código**. Escopo pedido: alguma resposta
nascer fora da janela de aprovação; resposta chegar à pergunta errada; texto mostrado virar resposta; freio, prazo e
fechar; fidelidade do texto mostrado; o terminal não mudar; `autorizacao.py` idêntico. Críticos, altos e médios
corrigidos no mesmo ramo; baixos em "Depois"; sem segunda rodada.

## 13. A decisão do Flavio (lista de parada)

Uma pergunta só, de sim ou não:

> **Aprova a T30 fase 2 como neste desenho?** Com `python janela.py`, as aprovações do portão (`s`, `sim` e a frase
> `CONFIRMO A ACAO IRREVERSIVEL`) passariam a ser **digitadas numa janela de aprovação própria**, aberta só pelo
> portão; as outras perguntas, no campo de conversa. Sem botão que aprova com um clique, sem rede, o `autorizacao.py`
> não muda e o `python main.py` continua igual. **Recomendação: sim.**

Se a resposta for sim, o código começa neste ramo, com Sonnet alto, e o merge espera o roteiro (§9) e o "pode
juntar". Se o Flavio preferir a alternativa conservadora de D11 (frase só no terminal), basta dizer.

## 14. Registro da implementação e da revisão (03/11/2026, v1.47.0)

**Decisão do Flavio:** "sim" ao §13, com a recomendação (a frase irreversível também pela janela).
**Estimativa prevista:** revisão sem achado crítico/alto 65%–85%; roteiro 8/8 na 1ª tentativa 60%–80%. **Resultado real
da revisão:** 0 crítico, 0 alto, 1 médio e 7 baixos (abaixo). **Roteiro (§9):** aguarda o Flavio.

Escolhas do código que o desenho deixava em aberto:
- `python janela.py` usa a fase 2; `python janela.py --terminal` mantém a fase 1. `Controlador(perguntas_na_janela=False)` é o
  padrão da classe (os testes da fase 1 continuam iguais); só o `__main__` liga a fase 2.
- Parar marca "recusar tudo" mesmo sem pergunta pendente (cobre o intervalo até o `parar` ser processado).
- A janela de autorização não usa `grab_set` (um grab impediria clicar em Parar na janela principal).
- Ao destruir a janela principal, os temporizadores do Tk são cancelados.
- Os testes novos estão em `tests/test_t30f2_aprovacao.py` (+43 testes); `autorizacao.py` está idêntico (marca SHA-256 no teste).

Revisão independente (Opus, uma rodada, só leitura) e o que foi feito:
- **M1 (médio):** `focus_force` podia puxar para a autorização uma digitação em andamento na conversa. **Corrigido:** o foco só
  vai ao campo de autorização depois de 1 s sem tecla na conversa (teste com Tk de verdade).
- **B1:** corrida entre o prazo e a resposta soltava `queue.Empty`. **Corrigido:** a resposta entra na fila dentro da trava (teste).
- **B2:** texto do pedido que o Tk não aceite era trocado por ASCII, e uma exceção ao mostrar matava o `drenar`. **Corrigido:** o
  pedido entra inteiro ou o campo não liga; o `drenar` nunca morre e uma pergunta que não pôde ser mostrada é recusada.
- **B3:** a tela dizia "Resposta" mesmo quando ela foi descartada. **Corrigido.**
- **B4:** `responder` agora também confere o tipo da pergunta (`pergunta` ou `aprovacao`). **Corrigido** (teste).
- **B6:** o teste de fidelidade usava a mesma regra do código; passou a comparar com tudo o que o portão escreveu desde o começo
  do pedido. **Corrigido.**
- **B5 e B7:** o `sintetizar` não trata `EOFError` nas duas perguntas (mostra "Erro interno" em vez de "Síntese cancelada"; nada é
  enviado) foi para "Depois" do `BACKLOG-REFERENCIA.md`; o "modal" do §4 D2 foi corrigido aqui.
