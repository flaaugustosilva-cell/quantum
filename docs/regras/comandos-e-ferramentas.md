# Regras: comandos e ferramentas (T28 a T32, auditoria do código)

Texto movido SEM alteração do `PROJETO.md` (tarefa 3 da Ordem única, 15/11/2026). As regras valem como antes; o `PROJETO.md` guarda o resumo e aponta para cá. Documento que governa o sistema: só muda por tarefa pedida pelo Flavio e revisada.

- **Propostas de melhoria (T28, v1.45.0):** o comando exato `propor melhorias` é a ferramenta `propor_melhorias`
  (`melhorias.py`, risco `leitura`, sem argumentos) do portão; a auditoria guarda só a ação. Ela lê **apenas** `dados/quantum_casos.jsonl`
  e `dados/quantum_casos_rotas.jsonl` (caminhos fixos, por `ancorar`, nunca o arquivo antigo da raiz), com as cinco travas do
  `biblioteca.py` (pasta e arquivo sem atalho, junção, reparse nem hard link; `realpath` esperado; `fstat` igual ao `lstat` depois
  do `open`), até 2 MiB, e passa cada linha pelo `validar_evento` do módulo gravador: linha inválida é contada e nunca mostrada.
  Nunca abre memória, fatos, experiências, auditoria, `biblioteca/`, `avaliacoes/` nem código. O **código** calcula os sinais
  (SA a SE, janela de 30 dias, disparo com denominador ≥ 5, numerador ≥ 2 e fração ≥ 20% só com inteiros) e escreve a evidência;
  o modelo local fixo `gemma4:e2b` (uma chamada, só dentro da ferramenta, só se algum sinal disparar; sem sinal, sem modelo) recebe
  instruções fixas e os sinais, nunca dado do usuário, e só redige hipótese, melhoria e como medir em JSON estrito. O código recusa o
  que tiver algarismo ou número por extenso, quebra de linha ou controle, link, comando, afirmação de execução, moldura do programa,
  nome de módulo ou caminho, dado pessoal (a comparação rígida da B5 e a P1, com os fatos já em memória) ou termo de segurança
  somado a afrouxamento; toda proposta sai com a marca de que a área toca arquivo que governa o sistema. A saída só aparece na
  tela: não vai à memória, aos fatos, à auditoria, aos registros P5/C1, ao contexto do planejador (CTX1), ao `ultima_fonte`, a
  outro modelo nem à nuvem; a ferramenta não grava nada e a lista `GRAVACAO_PERMITIDA` da R4 não mudou. O comando fica fora do
  catálogo do planejador e da A2; formas parecidas ("propor melhoria", "sugerir melhorias") recebem um texto fixo e não chegam ao
  modelo da conversa. Nada é aplicado: quem implementa uma proposta é uma tarefa pedida pelo Flavio. Desenho:
  `docs/t28_autoaperfeicoamento.md`; régua da medição: `docs/regua_t28.md`.
- **Criar nota (T29, v1.46.0):** o comando exato `criar nota <nome>` é a ferramenta `criar_nota` (`notas.py`, risco
  `alteracao_reversivel`, argumentos `{"nome", "conteudo"}`) do portão. O texto vem **só** do terminal (linhas até uma
  linha `fim`) e é normalizado (sem espaço no fim da linha, sem tabulação, sem caractere invisível; até 1.500 caracteres e
  30 linhas); o nome tem de 1 a 40 caracteres ASCII (`A-Z a-z 0-9 - _`), sem nome reservado do Windows. O portão mostra
  a simulação inteira (arquivo, tamanho, SHA-256 e o texto), exige `sim` digitado, a ferramenta cria com `O_EXCL` (nunca
  sobrescreve), `verificar` compara tamanho e SHA-256 com o texto APROVADO e o recibo (caminho, SHA-256, tamanho; nunca o
  texto) fica na memória e, com o guardião, também em `recibos.json` (D9). `desfazer <código>` pede outro `sim` e só apaga a nota se ela ainda for idêntica ao recibo, for
  arquivo comum (sem atalho, junção ou hard link) e for da mesma sessão ou, só com o guardião isolado, tiver o recibo gravado por ele (22d). A pasta `notas/` (criada pelo Flavio) passa a cada uso
  pelas travas de pasta (sem atalho, junção nem ponto de reparse; caminho real esperado). No máximo 20 notas por sessão; o
  freio `parar` vale também enquanto o texto é digitado. O comando fica **fora** do planejador, da A2, do modo automático e da
  T28; o texto não vai à memória, aos fatos, ao contexto do planejador (CTX1), aos registros P5/C1, a modelo nem à nuvem. A
  auditoria local guarda o texto na linha da proposta e, se o portão recusar a ação por argumentos, na linha da recusa (como a consulta da pesquisa); resultado, verificação e reversão levam só o recibo. Linhas coladas a mais depois do `fim` são descartadas antes do portão (`descartar_pendentes` do canal), para não virarem o `sim` nem conversa. O `autorizacao.py`
  não mudou. Desenho: `docs/t29_ferramenta_alteracao.md`.
- **Triagem de link (T31 Leva 1, v1.48.0):** o comando exato `checar link <link>` é a ferramenta `triar_link`
  (`triagem_link.py`, risco `leitura`, argumento `{"url"}`) do portão. O `main.py` valida o link com o `validar_link` **antes**
  do portão: link com usuário/senha, parâmetro sensível ou caractere invisível recebe só o alerta na tela e **nunca** chega ao
  portão nem à auditoria. A triagem (`triar`) é função pura sobre o TEXTO do link, sem rede, sem DNS, sem disco, sem modelo; lista
  fechada de regras L1 a L11 (sem cadeado, endereço numérico, letras especiais, encurtador, nome que imita outro domínio, porta
  fora do comum, programa/script, compactado, domínio `.zip`/`.mov`, link dentro de parâmetro, códigos `%xx`). **Só alerta, nunca
  "seguro"**: toda saída termina com a frase fixa "Sem alerta não quer dizer que o site é seguro". A mesma triagem aparece como
  linha a mais na simulação do `ler` (e portanto na janela de autorização) e, numa linha à parte depois de "Fontes:", nos
  resultados de `pesquisar`, `wikipedia`, `artigos` e `cve`; o texto guardado das fontes (`ultima_fonte`, pesquisas da síntese)
  não muda. A saída só aparece na tela: não vai à memória, aos fatos, ao planejador (CTX1), a modelo nem à nuvem; o comando fica
  fora do planejador, da A2 e do modo automático. Nenhum destino de rede nem local de gravação novo; a lista `GRAVACAO_PERMITIDA`
  não mudou. Desenho: `docs/t31_seguranca_malware.md` (Levas 1 a 3; a Leva 3, v1.49.1, trouxe `docs/guia_seguranca_navegacao.md` e `requirements-lock.txt`, só documento e teste).
- **Estado da proteção do Windows e conferir arquivo (T31 Leva 2, v1.49.0):** dois comandos exatos, ambos de risco `leitura` no
  portão, só leitura local, sem rede, sem modelo e sem local de gravação novo (a lista `GRAVACAO_PERMITIDA` não mudou).
  `seguranca` é a ferramenta `estado_seguranca` (`seguranca_pc.py`): lê CONFIGURAÇÕES (registro do Windows só com `KEY_READ`,
  serviços pelo `psutil`; sem `ctypes`, `subprocess`, PowerShell nem WMI) e mostra os indicadores I1 a I9 (Defender, tempo real,
  definições, adulteração, apps indesejados, firewall, UAC, atualizações, Smart App Control). **"ok" só com evidência positiva**: chave
  ausente, acesso negado ou tipo estranho é "não deu para saber"; a política vence a configuração; nunca há resumo "protegido" e a
  saída termina com a frase fixa de que é uma leitura de configuração, não um teste. `conferir arquivo <nome>` é a ferramenta
  `conferir_arquivo` (`conferir_arquivo.py`): lê UM arquivo comum da pasta Downloads do usuário (nome sem subpasta, validado ANTES de
  tocar no disco; pasta e arquivo sem atalho, junção, ponto de reparse nem hard link; caminho real igual ao esperado e fora da pasta do
  programa; `fstat` igual ao `lstat`; até 4 GiB), em modo binário, só para calcular o SHA-256 e olhar os primeiros bytes. Mostra nome,
  tamanho, SHA-256, tipo pelo conteúdo, a origem (`Zone.Identifier`: só a zona e o NOME do site, nunca caminho nem parâmetros) e os
  alertas F1 a F7; **nunca o conteúdo**. Não abre por programa, não executa, não descompacta, não move nem apaga. A auditoria do portão
  guarda a ação e o nome, nunca o hash. Os dois comandos ficam fora do planejador, da A2, do modo automático e da T28; a saída só
  aparece na tela. Desenho: `docs/t31_seguranca_malware.md` (Leva 3, guia e dependências fixas, feita na v1.49.1).
- **`conferir auditoria` (22c, 22/12/2026):** no QUANTUM e na janela do guardião. Só lê o registro do guardião e mostra sinais de edição ou corte;
  o resultado só aparece na tela. É leitura de um arquivo do próprio programa e não passa pelo portão (como `fatos`). Limites: sem a conta
  isolada, quem edita o arquivo pode refazer o encadeamento inteiro sem deixar sinal; linhas antigas, sem encadeamento, não são protegidas. Linhas apagadas no fim só são percebidas pelo guardião que as gravou, enquanto está aberto. O guardião
  também avisa ao abrir se o registro foi mexido, grava toda delegação concedida (antes de valer) e revogada, e só gasta o teto da
  delegação quando o pedido chega à pergunta. Na auditoria do portão a origem da resposta ainda aparece como `terminal`; o código da
  ação liga essa linha ao evento `delegacao_usada` do guardião (a correção no portão é da tarefa 21).
- **Ordens do guardião por botão (22h, 24/12/2026; pedido do Flavio):** no Windows, as perguntas do portão e os comandos do guardião são
  respondidos por botão, na janela `QUANTUM: guardião` (`guardiao/botoes.py` decide, `guardiao/janela_windows.py` desenha). Onde estas regras
  dizem "digitar `s`, `sim` ou a frase", no guardião com janela vale o botão; a frase vira dois botões. Só autoriza (ou delega) o clique que o
  Windows diz vir de um aparelho de verdade, de mouse ou touchpad, com todas as linhas mostradas e a janela parada, inteira na tela e sem outra por cima há 1,2 s. Clique simulado, mensagem
  de outro programa e teclado nunca autorizam; podem recusar e parar. Sem janela, o guardião não abre: o modo digitado só com o argumento
  `digitar`, escolhido por quem abre. Sem pedido, a janela fica escondida (26/12/2026) e
  abre pelo atalho `QUANTUM Guardião` do menu Iniciar. No pedido ela aparece; com o celular cadastrado, só se o Flavio clicar em "Autorizar neste PC".
  Esse botão manda `mostrar`, que só leva o `id` do pedido aberto: não leva resposta e nunca autoriza. O X recusa e esconde. Limites e teste: `docs/item22h_botoes_guardiao.md`. A senha da conta e a frase do verificador continuam digitadas.
- **Autorizar pelo celular (22i, 24/12/2026; escolha do Flavio: "ouvir e usar digital"):** com um celular cadastrado, cada pergunta do guardião
  isolado também vai, cifrada, ao app do Flavio, que lê em voz alta. "Não" falado ou o botão recusa; **só a digital autoriza**, com uma assinatura
  que cobre o texto inteiro, um número de uso único e a validade de 120 s. O guardião continua sem rede: quem leva é o QUANTUM
  (`celular_guardiao.py`), que não consegue autorizar. Vale a primeira resposta, da janela ou do celular; o freio vence. Um pedido por digital: não
  existe "autorizar tudo". Desligado até o cadastro, feito por administrador. Limites: `docs/item22i_celular_guardiao.md`.
- **Desde a 02.2f (guardião):** as perguntas do portão (s/n, `sim`, a frase, o `desfazer`) são respondidas no terminal
  do guardião (`python iniciar_guardiao.py`), não mais na janela de autorização nem no terminal do QUANTUM; a janela e o
  terminal só mostram o pedido. O botão `Parar` da janela aciona o freio da porta na hora (o guardião retira a pergunta).
  Um QUANTUM por vez conversa com o guardião (o segundo recebe "ocupado" e não consegue aprovar nada). A janela mostra
  "● Guardião aberto", "○ Guardião fechado" ou "■ Parado por você": a queda do canal aparece sozinha; a abertura é
  conferida quando a janela volta à tela ou recebe o foco, num clique no aviso ou ao enviar um texto, nunca por relógio. Conferir só abre o canal autenticado, sem pedir nem aprovar nada. O texto abaixo
  descreve a T30 fase 2 e a T32 como eram antes disso.
- **Janela de autorização (T30 fase 2, v1.47.0):** com `python janela.py`, a pergunta do PORTÃO (`s/n`, `sim`, a frase
  `CONFIRMO A ACAO IRREVERSIVEL`, o `desfazer`) abre uma janela de autorização (`Toplevel`) própria, aberta SÓ pelo portão:
  o `ler_confirmacao_portao` do `main.py` chama `canal.perguntar_aprovacao` (um teste por AST confere que nenhum outro ponto
  chama). O texto do pedido (simulação inteira) é o mesmo que o portão escreve no terminal (`canal.escrever_aprovacao`); o
  campo de resposta só liga 1 s depois e com o fim do texto à vista. **Aprovar é digitar** a resposta; não existe botão que
  aprove (o botão Recusar entrega a resposta vazia). O portão recebe a string e a confere como sempre: `autorizacao.py` não
  mudou (teste de hash). As outras perguntas (texto da nota, `analisar`, números da síntese, registro de experiência, o s/n do `ler`
  antes do portão) são respondidas no campo de conversa, em "modo resposta", ou por botão (`botoes_janela.py`: Sim, Não, Salvar nota…); o campo de conversa NUNCA responde ao portão
  (`Controlador.enviar` recusa). Cada pergunta tem um identificador aleatório (`secrets.token_hex(16)`) e a resposta vale uma vez,
  só para ela; resposta atrasada, repetida ou com identificador errado é descartada. Sem resposta em 10 minutos, `Parar`
  (recusa na hora a pergunta e todas as seguintes) ou fechar a janela: recusa (o núcleo recebe `EOFError`, que o portão já trata
  como "não"). Teclas dos 1 s depois de a pergunta chegar são descartadas e o campo de conversa é limpo; o foco só vai para o campo de autorização depois de 1 s sem tecla na conversa. Sem porta, sem
  rede, sem arquivo de troca; o comando `send` do Tk é desligado e `janela.py` não usa `send`, `event_generate` nem lê a
  área de transferência. Limite aceito: um programa malicioso do mesmo usuário do Windows pode simular teclas na janela, como
  já pode no terminal; a auditoria não diz se a resposta veio do terminal ou da janela. Nenhum local de gravação novo.
  `python janela.py --terminal` mantém a fase 1 (tudo no terminal). Desenho: `docs/t30f2_aprovacao_janela.md`.
- **Comando de voz (24/12/2026):** o botão Falar da janela abre o microfone; cada frase vira texto NESTE computador e entra como pedido
  novo, igual ao digitado. O som não é gravado nem sai do PC. **A voz nunca autoriza:** com o QUANTUM trabalhando ou falando, uma
  autorização esperando, a janela minimizada ou a tela travada (Win+L), o microfone fecha e o que foi dito é descartado. Das perguntas da conversa, a fala só responde às de conteúdo e diz "não". No modo local a frase vai direto; fora dele, para no campo, é lida em voz alta e espera "enviar", falado ou clicado (28/12/2026). Para
  `usar`, `verificar`, `teia` (menos `teia pedidos`), `planejar`/`pensar` ligado ou desligado, `limpar fontes`, `corrigir rota`, `agir liberar`, `sair` e a frase que diz o nome, só o clique em Enviar vale. O que foi pedido falando é respondido em voz alta (`fala.py`), no próprio PC e nunca com a tela travada. Desliga com o
  botão, dizendo "parar", com 2 minutos de silêncio ou pausa e com 15 minutos sem clique ou tecla na janela. O freio continua no
  botão Parar. É opcional: `ferramentas/instalar-voz.ps1`. Desenho: `docs/voz_pc.md`.
- **Chamar pela voz (26/12/2026):** o botão "Chamar pela voz" deixa o microfone esperando "Quantum",
  mesmo com a janela fechada (o processo do `--sempre` continua). Um detector pequeno responde só "parece a chamada"; a frase então passa pelo
  reconhecedor e só vira pedido se começar por ela. Abre uma conversa curta (10 segundos de espera depois de cada resposta, desde 28/12/2026), com todas as regras do comando de voz acima. A chamada não prova quem falou e não autoriza nada. Enquanto o microfone está aberto, uma placa fica por cima de tudo, no
  canto da tela, com o botão Desligar; o Parar tudo também desliga. O som não é gravado nem sai do PC.
  O QUANTUM guarda só se a escuta ficou ligada ou desligada (27/12/2026): se o Flavio a deixou ligada, ela volta quando ele abre, com a placa à vista.
- **Sempre disponível (T32, v1.50.0):** `pythonw.exe janela.py --sempre` abre a mesma janela da T30 fase 2 (aprovações na janela de
  autorização) **minimizada** (com `--visivel`, na tela: é o clique no ícone, que mostra só esta janela; 26/12/2026); o Flavio cria à mão o atalho na pasta Inicializar do Windows (o QUANTUM nunca se instala, não usa
  Agendador, registro nem `schtasks`) e chama o QUANTUM pelo botão da barra de tarefas. O X só minimiza; `sair` encerra. **Nada roda
  sozinho:** o núcleo só reage ao que o Flavio digita (sem relógio, sem observação, sem modelo na abertura, sem porta nem IPC; um teste por AST
  confere que só o fio de trabalho chama `processar`). **Só o ramo `main` inicia** (`conferir_ramo` lê o texto de `.git/HEAD`; outro ramo
  = janela de aviso e nada é carregado). **Uma instância por pasta** (`pegar_trava`: trava de 1 byte do Windows, `msvcrt.locking`, no arquivo
  vazio e versionado `ferramentas/trava_instancia.txt`, aberto SÓ para leitura; `python main.py`, `python janela.py` e `--sempre` a pedem; o
  `main()` em si não muda). **Sem console:** com `pythonw` o `print` vai para a janela (só na memória, nunca para arquivo), `input()` vira
  fim de arquivo (o portão trata como "não") e erro interno mostra só o TIPO. **Depois de 60 min sem mensagem** (hora do relógio, não
  `monotonic`): a tela é limpa quando o Flavio volta à janela e a primeira mensagem faz o modo VOLTAR ao local (`Nucleo.voltar_ao_local`, o
  mesmo código do `usar local`; nunca liga nuvem, Groq nem automático). Pergunta com a janela minimizada a traz de volta. `autorizacao.py`
  não mudou; nenhum local de gravação novo (a `GRAVACAO_PERMITIDA` não mudou). Limites: ramo visto só pelo nome (mudança sem commit não
  aparece; protege contra esquecer um ramo aberto, não contra um ramo que altere a própria entrada); código novo no disco só vale depois de reiniciar; a trava fica aberta enquanto o QUANTUM roda (feche com `sair` antes de `git checkout` de commit antigo ou `git revert` da T32); o X só minimiza (travou: Gerenciador de Tarefas); quem está no teclado com o Windows destravado usa o QUANTUM (travar com Win+L). A tela é limpa ao voltar de minimizada ou ao receber o foco depois de 60 min parado.
  Desenho: `docs/t32_sempre_disponivel.md`.

- **Auditoria do próprio código (T20b):** `auditar codigo` é a ferramenta `auditar_codigo`
  (`leitura`, sem argumentos) do portão. Lê como texto, sem importar nem executar, só a lista
  fechada `LEITURA_PERMITIDA` de `auditoria_codigo.py`: na raiz (sem subpastas) `.py`, `.pyw`,
  `.md`, `.ps1`, `requirements.txt` e `.gitignore`; em `tests/` (com subpastas) `.py`, `.pyw`,
  `.md`, `.txt` e `.json`; em `docs/` e `referencias/` (com subpastas) `.md`; em `ferramentas/` (sem subpastas)
  `.ps1`, `.py` e `.pyw`; em `tests_externos/` (sem subpastas, desde a Etapa 02, 02.0) `.py` e `.md`; em `teia/` (com subpastas, repositório único) `.py`, `.pyw`, `.md`, `.ps1`, `.c`, `.txt`, `.log` e `.jsonl` (os `.json` de resultados não), com a R1 contada à parte e o QUANTUM proibido de importar a TEIA; e a lista de caminhos do `.git/index`. **Nunca** lê nem lista `dados/`
  ou outra pasta `dados*`, `quantum_memory*`, `quantum_facts*`, `quantum_auditoria*`,
  `quantum_experiencias*`, `quantum_casos*`, `.env*`, o resto do `.git/`, `avaliacoes/`, `biblioteca/` nem atalhos;
  o que fica de fora assim aparece só pelo nome em "Não verificado" e a regra afetada sai como
  INCOMPLETA. Regras: R1 execução dinâmica, R2 formato de chave, R3 dado pessoal e Git, desde o item
  11b2 R4 gravação em disco (ver "Gravações em disco aceitas") e, desde a T31 (v1.48.0), R5 comandos
  perigosos em `.ps1` (`Invoke-Expression`/`iex`, baixar da internet, `Start-Process`, desligar defesa, ficar no PC;
  sem lista de exceções: a regra só recebe o texto do script). A saída (arquivo, linha e regra; nunca o valor de uma chave) só aparece na tela:
  não vai a modelo, nuvem, memória, fatos nem à auditoria do portão, que guarda só a ação. Integra
  o catálogo do planejador (I2, nível 1; leitura local sem rede) a partir da I2d. Fica fora da A2.
  Detalhes e limites em `docs/t20b_auditoria_codigo.md` e `docs/i2d_catalogo_planejador.md`.
