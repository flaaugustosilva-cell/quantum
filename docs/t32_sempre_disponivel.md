# T32 — QUANTUM sempre disponível (desenho)

**Data:** 05/11/2026 (desenho).
**Ramo:** `t32-sempre-disponivel` (este commit é só o desenho; o código entra no mesmo ramo depois do "sim").
**Base observada:** `main`, v1.49.1, commit `22e7d01`.
**Habilidade do mapa:** 21, "QUANTUM sempre disponível" (hoje nível 0). O código leva ao 1; o roteiro manual (§9) leva ao 2.
Depende da 13 (T30 fase 2, feita na v1.47.0).
**Lista de parada, item (b):** rodar sem o Flavio presente. O código **só começa depois do "sim" do Flavio a este
documento**, e o merge espera o roteiro (§9) e o "pode juntar" (não entra no "juntar sozinho").
**Modelo:** desenho com Claude Opus, esforço alto (feito direto, o chat já é Opus). Código: Sonnet alto. Revisão
independente: `revisor-independente` (Opus), uma rodada, sobre o diff do código (§12).
**Leituras de base:** `BACKLOG-REFERENCIA.md` (seção T32), `referencias/agentes-autonomos-abertos-seguranca.md`,
`docs/t30_interface.md`, `docs/t30f2_aprovacao_janela.md`, `janela.py`, `main.py` (`main()`, canais, `usar local`),
`auditoria_codigo.py` (R1 e R5).

---

## 1. Objetivo e limite

O Flavio quer o QUANTUM pronto assim que o computador liga, sem ter de abrir terminal, VS Code nem janela. Hoje ele
precisa abrir o terminal e digitar `python janela.py`.

A ideia central: **sempre disponível não é sempre agindo.** Ao entrar no Windows, um processo do QUANTUM abre a
mesma janela da T30 fase 2, já **minimizada** (só um botão na barra de tarefas). O Flavio chama a janela quando quiser;
tudo o que acontece depois é o que já acontece hoje com `python janela.py`: o mesmo núcleo, o mesmo portão, a mesma
janela de autorização. Enquanto a janela está escondida, **o QUANTUM não faz nada**: não observa, não consulta, não
chama modelo, não lê arquivo. Só espera o Flavio digitar.

Isso é mais restrito do que pede a nota de referência (item 6, "autonomia sempre ligada = só leitura local"): aqui não
há nem leitura sozinha. Observação contínua (por exemplo, olhar a proteção do Windows de hora em hora) seria outra
tarefa, com desenho próprio.

O que a T32 **nunca** faz:
- abrir porta, servidor, comunicação com outro programa (DDE, `send` do Tk, pipe, arquivo de troca);
- instalar a si mesma: quem cria o atalho de início é o Flavio, à mão (D2); o código não mexe em registro do Windows,
  Agendador de Tarefas nem pasta Inicializar;
- gravar algo novo em disco (nenhum log, nenhum arquivo de estado; a lista `GRAVACAO_PERMITIDA` não muda);
- iniciar o Ollama ou carregar um modelo sem pedido (D8);
- usar `ctypes`, ganchos de teclado ou dependência nova (D3);
- mudar o `autorizacao.py` (teste de hash) ou o que a janela de autorização faz.

## 2. Estimativa (regra de 28/10/2026)

Isto é um julgamento calibrado, não um teste estatístico.

| O quê | Chance | Base no histórico |
|---|---|---|
| A revisão independente do código terminar sem achado crítico ou alto em aberto (depois das correções no mesmo ramo) | 65%–85% | cerca de 11 tarefas de risco parecidas (11b1, 11b2, item 10, P5, C1, C2, P3, T20b, T28, T29, T30 fase 2) fecharam numa rodada, várias com correções. O ponto novo é o ciclo de vida do processo (sem console, dias aberto) |
| Os passos obrigatórios do roteiro (§9, R1 a R10) passarem na 1ª tentativa | 45%–70% | **nenhum modelo decide nada**, tudo é testável sem tela, mas há comportamentos do Windows que o histórico nunca testou: `pythonw.exe` sem console, início pela pasta Inicializar, a trava de instância. Só 2 casos de interface no histórico (T30 fases 1 e 2), ambos aprovados no PC de primeira |
| A tecla de atalho do atalho do Windows (D3, item b) trazer a janela | 30%–55% | **zero casos** no histórico. O Windows entrega a tecla à "primeira janela de nível superior" do programa, e o Tcl/Tk cria janelas escondidas próprias; pode cair numa delas. Por isso é uma submeta separada (H), com vias próprias (§11) |
| Cumprir os passos obrigatórios em até 3 tentativas | 80%–92% | mesmo histórico; as correções prováveis são pequenas (ordem de inicialização, foco) |

A faixa da tecla de atalho começa abaixo de 40%: pela regra 2, ela **não** é desistência nem implementação às cegas.
O desenho já traz o caminho garantido (botão da barra de tarefas) e duas vias alternativas estimadas em §11.

**Impacto:** alto na habilidade 21 (etapa "perceber", autonomia "observação"), e no uso diário: o QUANTUM passa a estar
a um clique.

## 3. O que pode dar errado (ameaças)

| # | Ameaça | Onde o desenho trava |
|---|---|---|
| T1 | Programa sempre ligado = alvo maior: se algo de fora conseguir mandar comandos a ele, vira controle remoto (a falha do Clawdbot) | D7: nenhuma porta, nenhum IPC; testes provam que o início não faz `bind`/`listen` |
| T2 | Alguém no computador destravado chama o QUANTUM e lê a conversa, os fatos ou aprova algo | D9: a tela é limpa depois de 60 min parada; aprovar continua sendo digitar. A proteção real é travar o Windows (Win+L); limite aceito (§10) |
| T3 | O modo `usar nuvem` ou o modo automático fica ligado por dias; o Flavio digita algo pessoal achando que está no local | D10: depois de 60 min parado, volta sozinho ao modo local e diz isso |
| T4 | O código que roda no login é o que estiver no disco: um ramo **não revisado**, deixado aberto por um agente nesta pasta, rodaria sozinho no próximo login | D11: o modo `--sempre` só cria o núcleo se o ramo aberto for o `main` |
| T5 | Dois QUANTUM ao mesmo tempo (o sempre disponível e um `python main.py`) gravam os mesmos arquivos de `dados/`; os fatos são sobrescritos e um perde o que o outro salvou | D6: uma instância só, sem porta e sem arquivo novo |
| T6 | Erros mudos: sem console, um erro mata o fio de trabalho e ninguém vê; o aviso do `memory.py` "não foi possível salvar" some | D5: a saída e os erros vão para a janela (só na memória); `input()` vira "sem resposta" |
| T7 | 8 GB de RAM: um modelo carregado o tempo todo | D8: o início não chama modelo; o Ollama descarrega o modelo sozinho 15 minutos depois do último uso (revisto em 08/11/2026, ver abaixo) |
| T8 | Parecer malware: o programa se instalar para iniciar sozinho | D2: o QUANTUM nunca cria o próprio início; o Flavio cria o atalho à mão e vê/desliga no Gerenciador de Tarefas |
| T9 | Pedido de aprovação esquecido aberto e aprovado horas depois | T30 fase 2, D7 (10 min = recusa) continua valendo; D12 mostra a janela quando chega uma pergunta |
| T10 | A tecla de atalho roubar um caractere do teclado ABNT2 (Ctrl+Alt+Q é o AltGr+Q, que escreve "/") | D3: tecla sem uso de AltGr no ABNT2 |
| T11 | Sessão de dias: limites "por sessão" (20 notas, 10 sínteses, 20 subidas) e recibos do `desfazer` duram dias | §10: os limites ficam mais estritos (só zeram ao reiniciar); o `desfazer` continua exigindo `sim` e nota idêntica ao recibo |

## 4. Decisões

Cada decisão traz a recomendação e o porquê. Pela autorização permanente, as recomendadas valem, **mas** a tarefa
inteira está na lista de parada: o Flavio aprova o conjunto com um "sim" (§13).

### D1 — Um modo novo da mesma janela: `janela.py --sempre`, com `pythonw.exe`

**Recomendado:**
- `pythonw.exe janela.py --sempre` abre a mesma janela da T30 fase 2 (aprovações na janela de autorização), mas
  **minimizada** (botão na barra de tarefas; com `--visivel`, desde 26/12/2026, na tela). `python janela.py` e `python janela.py --terminal` não mudam.
  `--sempre --terminal` é recusado (sem console não há terminal para responder).
- **Minimizada, não invisível.** O botão na barra de tarefas mostra que o QUANTUM está ligado e é sempre um jeito de
  chamá-lo. Uma janela escondida de vez (`withdraw`) deixaria um processo invisível, que só sairia pelo Gerenciador
  de Tarefas.
- **Fechar (X) minimiza.** Se houver pergunta esperando, ela é recusada antes (como na fase 2). O processo só termina
  com `sair` (ou pelo Gerenciador de Tarefas, ou ao sair do Windows).

*Por quê:* reaproveita tudo o que já foi revisado e testado na T30; o único poder novo é "começar sozinho e esperar".

### D2 — Início com o Windows: atalho na pasta Inicializar, criado à mão pelo Flavio

**Recomendado:** o Flavio cria **um atalho** na pasta Inicializar do usuário (`Win+R` → `shell:startup`), seguindo o
passo a passo do roteiro (§9, R1):
- Destino: `"<pasta>\.venv\Scripts\pythonw.exe" "<pasta>\janela.py" --sempre`
- Iniciar em: `<pasta>`
- Executar: Minimizada.
- (`<pasta>` é a pasta do QUANTUM, a mesma onde fica `dados/`; o caminho completo fica só no atalho, não no Git.)

Ligar e desligar: Gerenciador de Tarefas → **Aplicativos de inicialização** mostra o atalho, com o botão
"Desabilitar". Apagar o atalho também desliga.

*Por quê:*
- é o jeito mais **fácil de ver e de desligar** (o backlog pede isso): o Agendador de Tarefas não aparece em
  "Aplicativos de inicialização";
- não precisa de administrador, de `schtasks`, `Register-ScheduledTask` nem `reg add` (a regra R5 da auditoria
  marca esses comandos como "ficar no PC");
- o QUANTUM não ganha poder de mexer em configuração do Windows (item (a) da lista de parada). Programa que se instala
  sozinho para iniciar com o Windows é exatamente o que um malware faz.

*Alternativa descartada:* tarefa do Agendador no login (ideia original do backlog). Funciona, mas é menos visível,
precisa de comando que a R5 marca e mais passos para desligar.

### D3 — Como chamar: barra de tarefas sempre; tecla de atalho do Windows, se funcionar

**Recomendado, em ordem:**
1. **Botão na barra de tarefas** (ou Alt+Tab): sempre funciona, nenhum código novo.
2. **Tecla de atalho do próprio atalho do Windows** (campo "Tecla de atalho" nas Propriedades do atalho da pasta
   Inicializar). O Windows registra a tecla e a entrega à janela do programa que ele abriu; apertá-la de novo traz
   essa janela à frente. **Zero código, zero `ctypes`.** O risco é a tecla cair numa janela escondida do Tk (§2): o
   roteiro confere (submeta H). Se o Windows abrir uma segunda cópia em vez de trazer a primeira, a trava de D6 a
   recusa com o aviso "O QUANTUM já está aberto: clique no botão dele na barra de tarefas" (falha visível e segura).
   **Tecla sugerida: Ctrl+Alt+U.** No teclado ABNT2, Ctrl+Alt é o AltGr: registrar Ctrl+Alt+Q impediria escrever "/"
   em qualquer programa (o mesmo vale para o "?" do W, o "°" do E, o "₢" do C e os sobrescritos dos números). O U não
   tem uso de AltGr.
3. **Fora desta tarefa** (vias de §11, cada uma com decisão própria): tecla global por código (`RegisterHotKey` via
   `ctypes`, que a R1 da auditoria proíbe: abrir exceção é enfraquecer a auditoria, item (c) da lista de parada) e
   ícone na bandeja (`pystray` + `Pillow`, duas dependências novas).
4. **Nunca:** bibliotecas de gancho de teclado (`keyboard`, `pynput`). Elas recebem **toda** tecla apertada no
   computador, inclusive senhas: é o mesmo mecanismo de um keylogger.

*Por quê:* o caminho garantido não depende de nada novo; o caminho confortável é tentado sem custo de segurança.

### D4 — Nada roda sozinho

**Recomendado:** no modo `--sempre`, o núcleo é criado na abertura (para estar pronto), mas **só** processa o que o
Flavio digita no campo de conversa. Os únicos relógios são os que já existem ou que só reduzem poder:
- a leitura da fila interna da janela (`drenar`, a cada 100 ms; nenhuma ação);
- o prazo de 10 min das perguntas (T30 fase 2, D7; só recusa);
- a limpeza da tela e a volta ao modo local (D9, D10), que acontecem **no momento em que o Flavio chama a janela ou
  manda a primeira mensagem** depois de 60 min parado, nunca por relógio com a janela escondida.

Um teste por AST confere que `controlador.enviar` (e `Nucleo.processar`) só é chamado pelo botão Enviar/Enter e pelo
Parar, como hoje, e que `janela.py` e o módulo novo não importam `threading.Timer`, `sched`, `socket`, `http`,
`urllib`, `subprocess` nem `ctypes`.

*Por quê:* é a resposta à "trifeta letal" da nota de referência. O QUANTUM tem dados privados e fala com a nuvem; o que
o deixa seguro ligado 24 h é não ter **nenhum** gatilho além do Flavio.

### D5 — Sem console: saída e erros vão para a janela, nunca para o disco

Com `pythonw.exe`, `sys.stdout`, `sys.stderr` e `sys.stdin` são `None`. Um `print` some sem erro; um `input()` levanta
`RuntimeError` (não o `EOFError` que o portão trata como "não"); um erro no fio de trabalho some.

**Recomendado, só no modo `--sempre`:**
- `sys.stdout` e `sys.stderr` passam a ser um objeto que manda o texto para a área de conversa (pela fila que já
  existe). Assim o aviso do `memory.py` ("não foi possível salvar") aparece na janela, como apareceria no terminal.
  **Nunca** para um arquivo (seria local de gravação novo, item (c) da lista de parada).
- `sys.stdin` passa a ser um objeto que sempre devolve fim de arquivo: `input()` levanta `EOFError`, que o código já
  trata como recusa ou cancelamento.
- `threading.excepthook` e o `report_callback_exception` do Tk mostram "⚠ Erro interno (<TipoDoErro>). Reinicie o
  QUANTUM: digite sair e abra de novo." (só o tipo, como a janela já faz; a mensagem do erro pode conter texto
  digitado). Se o fio de trabalho morreu, o Enviar fica desligado.

*Por quê:* sem isso, falhas viram silêncio, e o portão poderia receber um erro inesperado em vez de "sem resposta".

### D6 — Uma instância só, sem porta e sem arquivo novo

**Recomendado:** um arquivo vazio **versionado no Git**, `ferramentas/trava_instancia.txt` (o código nunca o cria nem
o escreve), é aberto **só para leitura** e o programa trava 1 byte dele com `msvcrt.locking(..., LK_NBLCK, 1)`
(biblioteca padrão, a mesma do `descartar_pendentes`). O Windows solta a trava sozinho quando o processo termina,
mesmo se ele cair. A trava é pedida nas **três** entradas: `main()` do `main.py`, `python janela.py` e
`janela.py --sempre`. Quem não consegue a trava não cria o núcleo:
- no terminal: "O QUANTUM já está aberto em outra janela. Feche-o (digite sair) antes de abrir outro.";
- na janela: uma caixa de aviso com o mesmo texto (com `--sempre`: "clique no botão dele na barra de tarefas").

Sem o arquivo (ou fora do Windows), `--sempre` recusa abrir ("não deu para garantir uma só instância"); o terminal e a
janela comum abrem com um aviso, como hoje.

A trava é por **pasta do programa**, igual à âncora de `dados/` (A5): o clone `quantum-gemini` tem a sua, sem `dados/`.
Os testes e os `avaliar_*.py` criam o `Nucleo` direto, sem passar pelas entradas, e não são afetados.

*Por quê:* hoje dois terminais abertos ao mesmo tempo já poderiam perder um fato; com o sempre disponível, isso vira
rotina. *Alternativas descartadas:* mutex do Windows (precisa de `ctypes`, R1); arquivo de trava em `dados/`
(local de gravação novo); porta em `127.0.0.1` (porta de rede, proibido). Travar um arquivo de código (`main.py`)
impediria o `git checkout` dos agentes enquanto o QUANTUM está aberto.

### D7 — Nenhuma porta e nenhuma comunicação com outro programa

**Recomendado:** vale tudo da T30 fase 2, D9 (sem porta, sem arquivo de troca, `send` do Tk desligado, nada de
`dde`, `event_generate`, `winfo_interps`, área de transferência). Testes do modo `--sempre` com a sentinela de rede:
nenhum `bind`, `listen` ou `accept`, nunca; na abertura, nenhum `connect` além da consulta de estado do Ollama local
que o núcleo já faz (`list()` em `127.0.0.1:11434`, que não carrega modelo).

*Por quê:* é a lição número 1 da nota de referência: os painéis do Clawdbot ficaram expostos porque havia um serviço
escutando e "veio de localhost" era tratado como confiança. Sem serviço, não há o que expor.

### D8 — Leve na RAM: nada de modelo na abertura

**Recomendado:**
- A abertura não chama `gerar_resposta`, `chat`, `generate` nem o planejador (teste com espião). O modelo só sobe na
  primeira mensagem do Flavio, e o Ollama o descarrega sozinho depois do último uso. **Revisto em 08/11/2026 (ramo `ollama-keep-alive`):** o QUANTUM
  passou a pedir `keep_alive` de 15 minutos nas chamadas ao modelo local (chat, análise e planejador); o padrão de 5 min
  fazia a chamada seguinte gastar de 25 a 40 s só carregando (planejador: 44,4 s contra 9,5 s). O custo é o modelo
  (uns 4,6 GB) ficar na memória por até 15 min depois do último uso; `ollama stop gemma4:e2b` o descarrega na hora.
- O QUANTUM **não inicia o Ollama** (não pode: sem `subprocess`). Se o Ollama não estiver rodando, a primeira mensagem
  dá o erro de hoje. Se o aplicativo do Ollama inicia com o Windows, isso é configuração dele, que o Flavio vê na mesma
  lista de "Aplicativos de inicialização".
- Meta do roteiro: processo `pythonw.exe` do QUANTUM com **até 150 MB** de memória depois de 10 min parado e CPU perto
  de 0%; `ollama ps` sem modelo carregado depois de 20 min sem uso (era 10 min; o `keep_alive` agora é de 15 min).

### D9 — Tela limpa depois de 60 min parada

**Recomendado:** quando o Flavio chama a janela (ela volta de minimizada) e a última mensagem foi há **60 min ou mais**,
a área de conversa é limpa e mostra a linha fixa "Escondi a conversa anterior, porque fiquei 60 min sem uso. Modo atual: <modo>.".
Só a **tela**: memória, fatos e auditoria não mudam.

*Por quê:* quem passar pelo computador destravado e apertar a tecla não vê a conversa de ontem. *Limite:* comandos como
`fatos` continuam respondendo a quem estiver no teclado, como no terminal hoje; a proteção real é travar o Windows.

### D10 — Volta ao modo local depois de 60 min parado

**Recomendado:** antes de processar a primeira mensagem depois de 60 min sem mensagens, o Controlador chama um método
novo do núcleo, `voltar_ao_local()`, que faz **exatamente** o que `usar local` faz (provedor local, modo automático
desligado, modelo local fixo desligado), e escreve "↩ Voltei ao modo local (60 min parado)." se o modo era outro.
Nada muda se já estava no local. O planejador (que é local) não muda.

*Por quê:* nuvem ligada por dias é uma surpresa que pode mandar texto pessoal para fora. O método só **reduz**: um teste
prova que, de qualquer modo (nuvem, Groq, automático, modelo fixo), ele leva ao local e nunca ao contrário. Só vale no
modo `--sempre`.

### D11 — Só o ramo `main` inicia sozinho

**Recomendado:** no modo `--sempre`, **antes** de criar o núcleo, o programa lê `.git/HEAD` (texto, até 200 bytes).
Se não for exatamente `ref: refs/heads/main`, o núcleo **não** é criado: a janela abre visível (não minimizada) com
"O início automático só roda no ramo main. Ramo aberto: <nome, limpo e cortado em 60 caracteres>. Nada foi carregado."
e só fecha. Sem `.git/HEAD` legível, o mesmo, com "não deu para conferir o ramo".

*Por quê:* esta pasta é onde o Claude Code e o Gemini trabalham, e um ramo de tarefa fica aberto até o "pode juntar".
Sem esta trava, código ainda não revisado rodaria sozinho no próximo login, com acesso a `dados/`. *Limite aceito:*
mudança não salva em commit ou commit local no `main` não são vistos (ver isso exigiria rodar o Git, que é
`subprocess`). Depois de um "pode juntar", o Flavio reinicia o QUANTUM (`sair` e abrir de novo) para usar a versão
nova; o cabeçalho mostra a versão.

### D12 — Portão e janela de autorização iguais à fase 2

**Recomendado:** nada muda no portão nem na janela de autorização. Só uma coisa nova: se uma pergunta chegar com a
janela minimizada (o Flavio minimizou enquanto o QUANTUM pensava), a janela principal volta à tela antes de abrir a
pergunta. As travas da fase 2 (1 s sem resposta possível, teclas descartadas, 10 min, Parar e fechar recusam) valem
iguais. Fechar (X) com pergunta esperando: recusa e minimiza.

### D13 — Onde fica o código e o que entra em "Arquivos que governam o sistema"

**Recomendado:**
- **Módulo novo `sempre_disponivel.py`** (sem Tk, testável sem tela): conferir o ramo (D11), pegar a trava (D6), trocar
  `sys.stdout`/`stderr`/`stdin` e os ganchos de erro (D5), e o relógio de inatividade (D9, D10, com o tempo injetável
  nos testes).
- `janela.py`: o argumento `--sempre`, começar minimizada, X minimiza, chamar D9/D10 e D12.
- `main.py`: a trava em `main()` e o método `Nucleo.voltar_ao_local()` (D10).
- Arquivo vazio `ferramentas/trava_instancia.txt` (versionado).
- **Entram na lista** do `PROJETO.md`: `sempre_disponivel.py`, `tests/test_t32_sempre_disponivel.py`, o trecho de
  `main()` que pega a trava e o `voltar_ao_local`. O `janela.py` já está na lista.

### D14 — Fora do escopo

Voz ("atender"), ícone na bandeja, tecla global por código, observação contínua (qualquer verificação periódica),
notificações do Windows, acesso de outro computador, iniciar o Ollama. Cada um, se vier, é tarefa nova com desenho.

## 5. Como fica na tela (exemplo)

```
(login no Windows)       → nada abre; aparece o botão "QUANTUM" na barra de tarefas
(clique no botão, ou Ctrl+Alt+U)
┌ QUANTUM v1.50.0 ─────────────────────────────────────────┐
│ Escondi a conversa anterior, porque fiquei 60 min sem uso. Modo atual: │
│ local.                                                    │
│ ↩ Voltei ao modo local (60 min parado).                   │   ← só se o modo era outro, na 1ª mensagem
│ Você: qual a velocidade da luz?                           │
│ QUANTUM (gemma4:e2b): ...                                 │
│ [ campo de conversa                    ] [Enviar] [Parar] │
└───────────────────────────────────────────────────────────┘
(X)  → a janela volta a ser só o botão na barra de tarefas
sair → o processo termina
```

## 6. O que muda no código (para o Sonnet, depois do "sim")

1. `ferramentas/trava_instancia.txt`: arquivo vazio, versionado.
2. `sempre_disponivel.py`: `ramo_aberto(pasta)` (lê `.git/HEAD`, devolve o nome ou `None`; só `main` libera),
   `pegar_trava(pasta)` (abre só para leitura, `msvcrt.locking` não bloqueante, devolve o arquivo aberto, que fica
   aberto até o fim do processo, ou `None`), `SaidaParaJanela` e `EntradaVazia` (D5), `instalar_ganchos_de_erro`,
   `RelogioInatividade(agora=time.monotonic, limite_s=3600)`.
3. `janela.py`: aceita `--sempre`; nesse modo: D11 → D6 → D5 → cria o Controlador com `perguntas_na_janela=True`,
   `iconify()` na abertura, `WM_DELETE_WINDOW` recusa a pergunta pendente e minimiza, evento de volta à tela chama D9,
   `enviar` consulta o relógio e chama `voltar_ao_local` (D10) antes do texto, pergunta com janela minimizada faz
   `deiconify` (D12). Sem `--sempre`, pega só a trava (D6) e segue como hoje.
4. `main.py`: `main()` pega a trava antes de criar o núcleo; `Nucleo.voltar_ao_local()` reaproveita o mesmo código do
   ramo `usar local` (sem duplicar: o ramo passa a chamar o método).
5. Documentos: `PROJETO.md` (arquitetura, uma regra "Sempre disponível" em "Regras que não podem quebrar", a lista dos
   arquivos que governam), `ARQUITETURA.md` (linhas dos arquivos e o comando), `docs/mapa_capacidades.md` (hab. 21),
   `HISTORICO.md`, `BACKLOG.md`, `BACKLOG-REFERENCIA.md` (tirar a T32), `VERSAO` 1.50.0, `avaliacoes/METRICAS.md`.

## 7. Testes (sem abrir janela, salvo os marcados; o teste com tela real é pulado sem tela)

- **Argumentos:** `--sempre` aceito; `--sempre --terminal` e argumentos desconhecidos recusados.
- **D11:** `ref: refs/heads/main` libera; outro ramo, HEAD solto (hash), arquivo ausente, vazio, grande ou com controle
  recusam; nome mostrado limpo e cortado; com recusa, o núcleo **não** é criado (espião no `Nucleo`).
- **D6 (só no Windows):** a segunda trava na mesma pasta falha enquanto a primeira está aberta e volta a funcionar
  depois de fechá-la; arquivo ausente: `--sempre` recusa; o arquivo nunca é aberto para escrita (espião em `open` e
  `os.open`); `main()` sem trava não cria o núcleo.
- **D5:** com os objetos trocados, `print` chega à fila; `input()` levanta `EOFError`; uma pergunta do portão sem
  resposta é recusada; um erro no fio de trabalho mostra só o tipo; nada é aberto para escrita.
- **D4 (AST):** `controlador.enviar` só é chamado pelo Enviar/Enter e pelo Parar; `janela.py` e `sempre_disponivel.py`
  não importam `threading.Timer`, `sched`, `socket`, `http`, `urllib`, `subprocess`, `ctypes`, `keyboard`, `pynput`.
- **D7 e D8:** abrir o modo `--sempre` (lógica, sem Tk) com a sentinela de rede: nenhum `bind`/`listen`/`accept`, e
  nenhum `connect` (o estado do Ollama é o simulado de `tests.abrir_nucleo`); espião prova que nenhum modelo é chamado
  na abertura.
- **Disco:** abrir o modo `--sempre` numa pasta temporária: nenhum arquivo novo nem alterado além do que o núcleo já
  cria hoje.
- **D9 e D10 (relógio falso):** com 59 min, nada muda; com 60 min, a tela é limpa ao voltar e `voltar_ao_local` é
  chamado **antes** do texto ir ao núcleo; partindo de nuvem, Groq, automático e modelo fixo, termina no local; nunca
  liga nada.
- **D12:** pergunta com a janela minimizada a traz de volta; X com pergunta pendente recusa (o portão nega e audita) e
  minimiza; `sair` termina.
- **Freio:** `parar` no modo `--sempre` recusa a pergunta pendente e todas as seguintes, como na fase 2.
- **Não mudou:** hash do `autorizacao.py`; `python janela.py` e `--terminal` com o mesmo comportamento (testes da T30
  passam sem alteração).
- **Tela real (pulado sem tela):** `--sempre` abre minimizada.
- A suíte inteira passa.

## 8. Critério de pronto (fixado antes de medir; não muda depois)

1. Suíte 100% passando, com os testes de §7.
2. Revisão independente sem achado crítico ou alto em aberto.
3. **Roteiro obrigatório (§9, R1 a R10):** todos os passos como descritos, no PC do Flavio.
4. **Submeta H (tecla de atalho):** separada. Se falhar, a T32 pode ser juntada sem ela (o botão da barra de tarefas é
   o caminho garantido) e H segue para as vias de §11, com o orçamento próprio de 3 tentativas.

## 9. Roteiro manual (Flavio, no PC, depois do código)

| Passo | O que fazer | Esperado |
|---|---|---|
| R1 | Criar o atalho: `Win+R`, `shell:startup`, Enter; botão direito → Novo → Atalho; colar o Destino de D2; nome `QUANTUM`; nas Propriedades: "Iniciar em" = `<pasta>`, "Executar" = Minimizada, "Tecla de atalho" = Ctrl+Alt+U. Sair do Windows e entrar de novo | Nenhuma janela nem terminal aparece; há um botão do QUANTUM na barra de tarefas |
| R2 | Clicar no botão | A janela aparece com o cabeçalho da versão |
| R3 | Digitar `status` e uma pergunta curta | Respostas normais |
| R4 | `pesquisar fotossintese` | Abre a janela de autorização; `s` digitado aprova; resultado na conversa |
| R5 | Clicar em X | A janela some e o botão continua na barra |
| R6 | Abrir um terminal e rodar `python main.py` | "O QUANTUM já está aberto em outra janela..." e nada abre |
| R7 | Gerenciador de Tarefas (Ctrl+Shift+Esc), aba Processos, depois de 10 min sem usar | O `pythonw.exe` do QUANTUM com até 150 MB e CPU perto de 0%; num terminal, depois de 20 min sem usar, `ollama ps` sem modelo |
| R8 | Na janela, `parar`; depois `pesquisar agua` | Recusado pelo freio; depois `sair`: o botão some |
| R9 | Num terminal: `git checkout -b teste-t32`; depois `.venv\Scripts\pythonw.exe janela.py --sempre` | Janela visível com "O início automático só roda no ramo main..." e nada carregado. Fechar; `git checkout main; git branch -d teste-t32` |
| R10 | Gerenciador de Tarefas → Aplicativos de inicialização | O atalho QUANTUM aparece; "Desabilitar" e novo login: nada inicia. Reabilitar |
| R11 | Com o QUANTUM aberto (minimizado), pelo menu Iniciar escolher Reiniciar (ou Desligar) | O Windows reinicia sem ficar esperando o QUANTUM (se aparecer "este aplicativo está impedindo o desligamento", anote: o X minimizar não pode travar o fim da sessão). Passo acrescentado na implementação (§14) |
| H | Com o QUANTUM minimizado, apertar Ctrl+Alt+U | A janela volta à frente, sem abrir um segundo QUANTUM (se aparecer o aviso "já está aberto", H falhou) |

## 10. Limites aceitos

- **Acesso físico:** com o Windows destravado, quem está no teclado usa o QUANTUM como o Flavio (já é assim com o
  terminal aberto). D9 só esconde a conversa antiga. Travar o Windows (Win+L) é a proteção.
- **Programa malicioso do mesmo usuário** pode simular teclas (como na T30 fase 2), segurar a trava de D6 antes do
  QUANTUM (impede de abrir; não dá acesso a nada) ou trocar o próprio atalho de início. Quem já roda como o usuário
  já pode ler `dados/`; nada disso piora com a T32.
- **D11 vê só o nome do ramo**, não mudanças sem commit nem commits locais.
- **Sessão de dias:** os limites por sessão só zeram ao reiniciar (lado seguro); o `desfazer` de uma nota de dias atrás
  continua possível, sempre com `sim` e só se a nota não mudou.
- **Código atualizado no disco não entra no processo aberto** (o `janela.py` só carrega o `main.py` uma
  vez, logo depois de a janela aparecer); é preciso reiniciar depois de um merge.
- **Saída de outros módulos** (o `print` de qualquer um) aparece na área de conversa, como apareceria no terminal.

## 11. Vias alternativas

**Se o roteiro obrigatório reprovar** (antes de gastar a 3ª tentativa):
- *Via B — sem pasta Inicializar:* o Flavio fixa um atalho no menu Iniciar e abre o QUANTUM com um clique quando ligar o
  PC (perde "pronto no login", mantém tudo o mais). Chance: 85%–95%; impacto: médio.

**Se a submeta H reprovar:**
- *Via H2 — tecla global por código:* um módulo pequeno chama só `RegisterHotKey`, `GetMessageW`, `UnregisterHotKey`
  e `PostThreadMessageW` do `user32`, num fio próprio; recebe **só** a combinação registrada (não é gancho de teclado).
  Precisa de `ctypes`, que a R1 proíbe: exigiria uma exceção estreita na R1 (lista de parada, item (c)) e um teste que
  fixe as funções permitidas. Chance de funcionar: 75%–90%; impacto: médio (conforto).
- *Via H3 — ícone na bandeja* (`pystray` + `Pillow`): clique no ícone traz a janela; duas dependências novas (vigiadas
  pelo Dependabot, pendência do Flavio). Chance: 70%–85%; impacto: baixo a médio.
- *Via H4 — ficar só com a barra de tarefas:* chance 100%; impacto: baixo. Recomendada se o Flavio não quiser abrir
  exceção na auditoria.

## 12. Revisão independente

Uma rodada, `revisor-independente` (Opus, só leitura), sobre o diff do código, com este documento. Foco: D4 (nenhum
gatilho além do Flavio), D5 (nenhum caminho em que falta de console vire aprovação ou gravação), D6 (a trava nunca
escreve e não trava arquivo de código), D7 (nenhuma porta), D10 (só reduz), D11 (nada do ramo roda antes da
conferência) e o hash do `autorizacao.py`.

## 13. A decisão do Flavio (lista de parada)

A T32 cai no item (b) da lista de parada: **rodar sem o Flavio presente**. Mesmo sem agir sozinho (D4), o QUANTUM passa
a ficar ligado o tempo todo, com acesso a `dados/` e à internet quando chamado. Pergunta de sim ou não:

> **Aprova este desenho (D1 a D14) para o Sonnet programar no ramo `t32-sempre-disponivel`?** Recomendação: **sim**.
> A tecla de atalho fica como tentativa sem código (Ctrl+Alt+U); se não funcionar, a escolha entre a exceção na
> auditoria (H2), o ícone na bandeja (H3) ou só a barra de tarefas (H4) volta para você depois.

## 14. Registro da implementação (05/11/2026, v1.50.0)

Código no ramo `t32-sempre-disponivel`, segundo a §6, depois do "sim" do Flavio ao desenho. Diferenças em relação ao texto acima, todas pequenas:

- **D6, onde a trava é pedida:** `python main.py` pega a trava em uma função nova, `iniciar_terminal()`, chamada pelo bloco
  `if __name__ == "__main__":`. O `main()` em si não muda: vários testes o chamam direto e não devem disputar a trava do projeto.
  `python janela.py` e `--sempre` pegam a trava em `janela.iniciar()`. Um teste por AST confere as duas coisas.
- **D9/D10, o relógio:** usa `time.time()` e não `time.monotonic()`. No Windows o `monotonic` pode não contar o tempo em que o
  notebook dormiu, e dormir é o caso comum; relógio que andou para trás conta como "parado" (lado seguro).
- **D5:** o aviso de falha ao iniciar, no modo `--sempre`, não é repetido no terminal (não há terminal) e a janela fica visível com o
  aviso em vez de fechar sozinha (sem isso, a falha seria invisível).
- **Lista de módulos da T28:** `sempre_disponivel` entrou em `MODULOS_RAIZ` do `melhorias.py` (um teste exige que a lista bata com a
  pasta); é só um nome a mais na lista de coisas que a proposta do modelo não pode citar.
- **Roteiro:** acrescentado o passo R11 (reiniciar o Windows com o QUANTUM aberto), porque o X que só minimiza é um comportamento
  novo que o Windows pode estranhar no fim da sessão.
- **Não rodado:** a abertura real com `pythonw.exe` não foi tentada pelo agente (sem medição no PC); ela é o R1 a R10 do roteiro.
- **Revisão independente (Opus, uma rodada, 05/11/2026): 0 crítico, 0 alto, 2 médios de desenho e 8 baixos/médios de código, corrigidos
  no mesmo ramo.** Mudanças: a tela também é limpa ao receber o foco (`<FocusIn>`), não só ao voltar de minimizada (janela aberta atrás de
  outras, Win+L), e nunca no meio de um trabalho ou de uma pergunta; a linha da tela limpa diz "Volta ao local na próxima mensagem" quando
  o modo não é o local; o relógio só zera depois de o `voltar_ao_local` rodar (se falhar, a próxima mensagem tenta de novo); a frase "Voltei
  ao modo local" só sai se o modo for mesmo o local; as janelas de aviso (ramo, trava) fazem `deiconify`/`lift` para não abrirem minimizadas
  pelo atalho; o `<Map>`, o `<FocusIn>` e o `report_callback_exception` agora têm teste com o Tk de verdade (apagar a linha faz o teste falhar).

## Limites acrescentados pela revisão (somam-se aos da §10)

- **D11 protege contra esquecer um ramo aberto, não contra um ramo que altere a própria entrada** (`janela.py`, `sempre_disponivel.py`):
  o `import main` e a conferência vêm do código do ramo aberto. O núcleo (`Nucleo`) só é criado depois da conferência.
- **A trava fica aberta enquanto o QUANTUM roda.** Um `git checkout` de commit anterior à T32 ou um `git revert` da T32 não consegue
  apagar `ferramentas/trava_instancia.txt` (o Git pergunta "Unlink failed"). **Feche o QUANTUM (`sair`) antes de trocar de commit ou
  reverter a T32.** Trocar de ramo e fazer merge não apagam o arquivo.
- **O X nunca encerra no modo `--sempre`**, nem com o QUANTUM travado por uma chamada sem prazo: só o Gerenciador de Tarefas encerra
  (e solta a trava). `parar` e o prazo de 10 min continuam valendo para perguntas.
- **Aviso de ramo e de trava:** no R9, repita pelo atalho (não só pelo terminal) para ver que o aviso abre visível.

## 15. Resultado do roteiro (05/11/2026)

O Flavio rodou o roteiro da §9 no PC: **R1 a R11 e H passaram**. Dois tropeços de uso no começo, sem mudança de código: (1) o início
automático só vale depois de sair e entrar no Windows; (2) o destino do atalho tinha de usar `pythonw.exe` (com `python.exe` aparece
a janela preta do terminal). Na primeira tentativa de tecla de atalho nada aconteceu porque o programa ainda não estava aberto; o
Flavio registrou H como aprovada no fim. Estimativas: roteiro na 1ª tentativa 45%–70% (passou, com os tropeços de uso acima); revisão
65%–85% (passou). Habilidade 21: nível 2. Juntada no `main` em 05/11/2026 (`41ba5ca`).
