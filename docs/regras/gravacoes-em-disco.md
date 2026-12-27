# Regras: gravações em disco e pasta de dados

Texto movido SEM alteração do `PROJETO.md` (tarefa 3 da Ordem única, 15/11/2026). As regras valem como antes; o `PROJETO.md` guarda o resumo e aponta para cá. Documento que governa o sistema: só muda por tarefa pedida pelo Flavio e revisada.

- **Gravações em disco aceitas (item 11b2, A7):** além da auditoria do portão (acréscimo), o QUANTUM grava
  em disco só nos lugares desta lista (dados dele mesmo, a nota que o Flavio pede e as frases dos itens 12 e 13):
  (1) a **memória da conversa** (`memory.py`, `dados/quantum_memory.jsonl`, só acréscimo);
  (2) os **fatos** (`salvar_fatos` no `main.py`, `dados/quantum_facts.json`, sobrescreve com cópia `.bak`);
  (3) as **experiências** (`experiencias.py`, `dados/quantum_experiencias.jsonl`, acréscimo depois do "sim");
  (4) a **última resposta bruta da Tavily** (`web_search.py`, `dados/tavily_ultima.json`, sobrescrito a cada
  busca, sem a chave);
  (5) **eventos de casos** (`registro_casos.py`, `dados/quantum_casos.jsonl`, só acréscimo, P5 aprovada pelo
  Flavio em 26/10/2026): UUID aleatório, dia UTC, enums e contagens; nunca consulta, erro, domínio, URL, resposta,
  saída de modelo ou hash. O gravador não chama modelo ou rede, usa só este caminho fixo e pausa em 2 MiB sem
  apagar nem rotacionar o arquivo. A linha tem no máximo 1 KiB. O `.gitignore` bloqueia `quantum_casos*.jsonl`;
  a R3 da auditoria nunca o lê nem lista. Quem lê este arquivo, só leitura: a T28 (`melhorias.py`, ver "Propostas de melhoria").
  (6) **desfechos e correções de rota** (`registro_rotas.py`, `dados/quantum_casos_rotas.jsonl`, C1 aprovada pelo
  Flavio em 28/10/2026): UUID aleatório, dia UTC, rota proposta/usada, estado fechado da verificação e, quando
  digitada pelo Flavio, rota corrigida. O UUID também liga os eventos às mensagens já guardadas na memória; o
  arquivo novo nunca recebe pergunta, resposta, texto do verificador, motivo, provedor, modelo ou hash. Só
  acréscimo, limite de 2 MiB e 1 KiB por linha, sem rotação ou exclusão; não chama modelo nem rede. O arquivo
  é lido, só para leitura, pela C2 (`reaproveitamento_casos.py`) e pela T28 (`melhorias.py`, com as travas descritas
  em "Propostas de melhoria").
  O `.gitignore` e a R3 cobrem `quantum_casos_rotas.jsonl` pelo padrão `quantum_casos*`.
  (7) **notas** (`notas.py`, `notas/<nome>.md`, T29 aprovada pelo Flavio em 30/10/2026): um arquivo NOVO por
  `criar nota`, com o texto que o Flavio digitou, só depois do `sim` digitado no portão (risco `alteracao_reversivel`);
  nunca sobrescreve (`O_EXCL`), nunca cria pasta (o Flavio faz `mkdir notas`), nunca grava fora de `notas/`. Só duas
  funções escrevem ou apagam (`_criar_exclusivo` e `_apagar_se_igual`); o `desfazer` apaga só a nota criada na mesma
  sessão (ou, no guardião isolado, com recibo gravado por ele: 22d) e ainda idêntica ao recibo (ver "Criar nota"). A pasta `notas/` está no `.gitignore` e nenhum agente de código a lê.
  (8) **medidas de tempo** (`registro_medidas.py`, `dados/quantum_casos_medidas.jsonl`, aprovada pelo Flavio em
  06/11/2026): uma linha por resposta DO CHAT dada pelo modelo LOCAL (não pelo `analisar`, planejador ou síntese; a linha não diz qual modelo local respondeu), só com a versão, o dia UTC e até seis números que o
  Ollama informa (segundos de carregar, de ler o contexto, de gerar e total; tokens lidos e gerados). Nunca
  pergunta, resposta, consulta, erro, modelo, provedor, nome, hash nem o `caso_id`: a linha não tem
  identificador de conversa (revela só volume e tamanho das respostas por dia). Só acréscimo, destino fixo, limite de 2 MiB e 1 KiB por linha, sem rotação nem exclusão;
  nunca lê o arquivo de volta, não chama modelo nem rede, e a tela é avisada uma vez se a gravação falhar. O
  nome cai no padrão `quantum_casos*` do `.gitignore` e da auditoria do código (nunca lido nem listado). Só o
  `main.py` chama `registrar_medida`, depois de mostrar a resposta. Nada lê estes números ainda; quem quiser
  lê-los (por exemplo uma tarefa de análise de lentidão) precisa de decisão do Flavio.
  (9) **espelho da Universidade** (`ferramentas/espelho_universidade.py`, pacote U1 de 12/12/2026, aguarda a
  validação do Flavio): ferramenta de desenvolvimento, rodada à mão ou pelo CI, nunca importada pelo QUANTUM em
  execução. Grava só os arquivos do app em `universidade/` (e o `universidade/ESPELHO.json`) e, na exportação, numa
  pasta de destino que precisa estar vazia. Só quatro funções gravam (`importar`, `exportar`, `declarar_pendentes`,
  `_gravar_registro`); apaga só arquivo do app que saiu do público e estava no espelho anterior. Sem rede, sem
  subprocesso, sem ler `dados/`, `biblioteca/` nem `notas/` do QUANTUM.
  (10) **auditoria e recibos do guardião** (`guardiao/auditoria.py`, pacote 02.2b; auditoria própria aprovada como D5
  em 11/12/2026 e recibos como D9 em 17/12/2026; entra em vigor só com o "pode juntar" do Flavio depois da 02.2f):
  pasta fixa `dados_guardiao/` na pasta do programa (0o700, arquivos 0o600 onde o sistema respeita, no `.gitignore`,
  recusada dentro de `guardiao/`). Grava só: `auditoria.jsonl` (só acréscimo, `seq`, `fsync`, até 8 KB por linha),
  `quarentena_<data>.jsonl` (cópia conferida da linha final cortada por uma queda) e `recibos.json` (só código,
  ferramenta, `notas/<nome>.md`, tamanho, SHA-256 e estado; nunca o texto da nota; até 500; reescrita atômica).
  Na 02.2c também `chave_guardiao` (32 bytes aleatórios do aperto de mão, nova a cada início, 0o600, troca atômica)
  e, fora do Windows, o arquivo de socket `guardiao.sock` (no Windows é um pipe nomeado, sem arquivo).
  Na 02.2e o processo do guardião (`iniciar_guardiao.py`) passa a rodar o portão de sempre para o catálogo fechado
  (só `criar_nota` e o desfazer dela): a nota continua indo para `notas/` e a linha do portão para
  `dados/quantum_auditoria.jsonl` (mesmos arquivos e formatos de antes, resolvidos pela mesma âncora do `main`, agora
  escritos também pelo processo do guardião quando a ação é dele). Nenhum local novo. Os dois processos acrescentam
  linhas curtas no mesmo arquivo; na maior parte do tempo o agente está esperando o guardião, mas uma linha de freio
  pode coincidir com outra (no Windows, acréscimo de dois processos não é atômico): risco pequeno, registrado para a 02.3.
  O histórico antigo `dados/quantum_auditoria.jsonl` é só **lido** para gravar SHA-256 e tamanho (âncora): não é
  copiado, movido nem alterado. Só as funções `_criar_novo`, `preparar_pasta`, `_quarentena`, `registrar`, `_gravar` e `gravar_chave`
  gravam; a R4 ainda não olha `guardiao/`, e o `tests/test_022b_auditoria.py` faz esse papel até a 02.2c.
  O `caminhos_dados.py` só cria a pasta `dados/` e os `avaliar_*.py` gravam só o
  relatório em `avaliacoes/`, rodados à mão pelo Flavio. **A regra R4 da auditoria do código (`auditar
  codigo`) vigia isso:** abrir arquivo para escrita, apagar, mover, copiar ou criar pasta só é aceito
  nesses módulos (lista fechada `GRAVACAO_PERMITIDA` em `auditoria_codigo.py`; no `main.py`, só dentro de
  `salvar_fatos`; em `registro_casos.py` e `registro_rotas.py`, só dentro de `registrar_evento`; em `registro_medidas.py`, só dentro de `registrar_medida`; em `registro_pedidos.py`, só dentro de `_gravar`, que o `registro_erros_teia.py` também usa para o seu próprio arquivo; em `notas.py`, só dentro de `_criar_exclusivo` e `_apagar_se_igual`). Um módulo novo que grave em disco aparece como achado da R4 até o Flavio decidir
  incluí-lo na lista e nomeá-lo aqui. A R4 olha os `.py`/`.pyw` da
  raiz e de `ferramentas/`, não os testes. Limites: a regra enxerga as formas comuns (inclusive apelidos,
  `getattr` e `open` guardado em outro nome), mas não gravação por texto montado em tempo de execução, por
  módulo em C nem pelo registro do Windows; a lista controla QUEM chama a gravação, não PARA ONDE ela vai (os
  módulos com caminho configurável aceitam qualquer caminho; `registro_casos.py`, `registro_rotas.py` e `registro_medidas.py` usam só o destino fixo; os
  `avaliar_*.py` são liberados por inteiro; e o `main.py`
  também cria `dados/` ao abrir (via `caminhos_dados.py`).

- **Experiências (T14):** `dados/quantum_experiencias.jsonl` fica fora do Git e só
  recebe linhas pelo comando explícito `registrar experiencia`, após
  confirmação do Flavio. As respostas do registro não vão à memória de
  conversa nem a modelos. Segredos são mascarados antes de gravar; busca só
  exibe resultados, sempre com origem e com aviso para registros externos/de
  modelo não verificados. Experiências nunca vão a provedores de nuvem nem
  afetam prompt ou decisões.
- **Pasta de dados (T24b):** memória, fatos, auditoria e experiências ficam em
  `dados/` (fora do Git). Desde a v1.25.0 também `dados/tavily_ultima.json` (última resposta bruta da
  Tavily, sobrescrita a cada busca, sem a chave; a suíte de testes desliga a gravação). Se só existir o arquivo antigo na raiz, o QUANTUM o
  usa e avisa na abertura: nunca abre "vazio". O código **nunca move, copia nem
  apaga** esses arquivos; só o Flavio copia (com backup), confere com `status` e
  `fatos`, e decide quando remover as cópias antigas. A pasta é criada vazia e só
  recebe arquivos quando algo é gravado. Os testes e os scripts de avaliação usam
  sempre arquivos temporários: nenhum teste pode gravar nos arquivos reais. **Âncora (item 11b2, A5):**
  `dados/` e os arquivos antigos ficam na **pasta do programa**, não na pasta de onde ele foi aberto: rodar
  o `main.py` de outra pasta não abre mais memória e fatos vazios nem grava a auditoria em outro lugar
  (`caminhos_dados.pasta_raiz`; a suíte a troca pela pasta atual, ou por uma pasta temporária se o teste
  roda na pasta do projeto). Quem roda da pasta do projeto não vê diferença.
- (12) **pedidos para o treino da TEIA** (`registro_pedidos.py`, `dados/quantum_casos_pedidos.jsonl`, pedido do Flavio de
  23/12/2026): registro com TEXTO LIVRE (só este e o 13). Desligado até `teia guardar ligado`; a escolha fica no próprio arquivo e o
  QUANTUM avisa ao abrir. Ela é lida de novo a cada frase: desligar numa janela vale para todas, e apagar nunca religa. Só o comando exato
  liga (`teia guardar ligado?` não). Guarda só a frase digitada, a hora e o comando reconhecido, e, numa linha à parte, só o nome do comando
  sem argumento que ele usou ou que a TEIA mostrou, e um sinal vazio onde o filtro deixou uma frase de fora (26/12/2026); nunca resposta, fonte, histórico ou erro. Última linha cortada conta como desligado, e com os
  fatos ilegíveis nada é guardado na sessão. Este comando também liga, para e apaga o 13. Desenho: `docs/teia_aprende_conversas.md`.
  Pedido do celular aceito na `fila` não entra. Ficam de fora frases com o nome salvo do Flavio, nota ou biblioteca, contato, link, senha ou chave, número longo ou assunto sensível (`pode_guardar`; é um filtro
  por padrões: nome de terceiro pode passar, e a tela diz isso). Limite de 2 MiB e 500 letras por frase. `teia pedidos` mostra e
  `teia pedidos apagar tudo` apaga. Nada é enviado. Desde a escolha dele de 26/12/2026 ("Sim, e treina
  sozinha"), a própria TEIA (`teia_treino.py`) estuda essas frases neste PC; nenhum outro modelo as lê. O resultado é uma linha no mesmo arquivo, com data, contagens e marca
  (`marcar_treino`); não existe arquivo de pesos, e apagar as frases apaga o que ela aprendeu.
- (13) **perguntas de aula que a TEIA errou ou não soube** (`registro_erros_teia.py`, `dados/quantum_casos_aulas.jsonl`, pedido
  do Flavio de 26/12/2026): também TEXTO LIVRE. Nada é gravado até ele responder "pode anotar" ao convite, ou usar `teia guardar ligado` ou
  `teia erros ligado`; um "sim" solto não vale, o convite só vale para a mensagem seguinte, a escolha fica no arquivo e o QUANTUM avisa ao abrir. Guarda só a pergunta digitada, a hora, o
  motivo ("errou" ou "não soube"), o título do trecho mostrado e o do trecho que ele escolheu como certo; nunca a resposta do modelo ou outra frase. Mesmo filtro, mesmos
  limites e mesma função de gravação do 12; pedido do celular não entra. `teia erros` mostra, `teia erros desligado` para e `teia
  erros apagar tudo` apaga. Nenhum modelo lê o arquivo e nada é enviado; a TEIA só o usa para não repetir a resposta errada e para mostrar o trecho que ele escolheu.
