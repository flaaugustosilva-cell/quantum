# QUANTUM — Guia do projeto

Leia este arquivo antes de qualquer tarefa. Ele vale para todas as IAs que
trabalham no projeto (Claude Code; GPT opcional).

## O que é

O QUANTUM é um assistente científico pessoal em Python, de linha de comando,
feito pelo Flavio (estudante de Licenciatura em Ciências da Natureza e
programador iniciante). Responde em português do Brasil, com rigor científico.

Objetivo de longo prazo: um assistente com memória e ferramentas, que pesquise,
calcule e, no futuro, automatize tarefas. **Por enquanto, nada de autonomia:**
o QUANTUM não executa código, comandos nem altera arquivos do usuário.
Única exceção, aprovada pelo Flavio em 30/10/2026 (T29, v1.46.0): `criar nota <nome>` cria um arquivo
novo em `notas/`, com o texto que ele digita e só depois do `sim` digitado (ver "Criar nota").

A visão de longo prazo (degraus de evolução, travas de segurança e princípios
de conhecimento amplo, como decolonialidade dos saberes, ética e diversidade
de fontes) está no `BACKLOG-REFERENCIA.md`, seções "Roteiro de longo prazo" e "Princípios
de conhecimento amplo". Ela orienta, mas não antecipa etapas.

## Ambiente

- Windows 11, PowerShell, VS Code, ambiente virtual em `.venv`
- **Python 3.14.8**
- Notebook com Intel i5-1135G7 e 8 GB de RAM
- Modelo local via Ollama: `gemma4:e2b` (padrão e modelo inteligente desde 16/10: 43/52 no roteiro, sem falha crítica, 20,1 s por resposta com pensamento desligado) e `gemma3:1b` (modelo rápido: 31/52, 7,9 s, sem pensamento). No modo local (sem `usar automatico` e sem `usar modelo <nome>` fixo), o QUANTUM escolhe automaticamente `gemma3:1b` apenas para saudação curta e definição curta ("o que é X?", até 8 palavras) e `gemma4:e2b` para todo o resto, mostrando na tela qual modelo respondeu. Todos os outros modelos locais (`qwen3:4b`, `phi4-mini`, `qwen3:0.6b`, `qwen3:1.7b`, `llama3.2:3b`, `gemma4:e4b`, `minicpm5:2b` e `qwen3.5:2b`) foram descartados.
- Nuvem principal: Ollama Cloud (mesma biblioteca `ollama`, endereço `https://ollama.com`), chave em `OLLAMA_API_KEY`, modelo `gemma4:31b` (trocável pela variável `OLLAMA_NUVEM_MODELO`). Plano grátis: 1 pedido por vez, créditos que renovam todo mês; a Ollama declara que não registra nem treina com os dados
- Segunda nuvem: Groq `openai/gpt-oss-120b` (formato OpenAI, via `httpx`), chave em `GROQ_API_KEY`, modelo trocável por `GROQ_MODELO`. Plano grátis: 30 pedidos/min, 1.000/dia, 8 mil tokens/min
- Gemini e Mistral foram removidos na T18b (planos grátis podem treinar com os dados). Se ainda houver `GEMINI_API_KEY` ou `MISTRAL_API_KEY` no Windows, o QUANTUM as ignora: apague-as
- As chaves ficam em variáveis de ambiente, nunca no código
- Dependências em `requirements.txt` (`ollama`, `httpx`, `psutil`); instalar com `pip install -r requirements.txt` (ou, para fixar também as indiretas, `requirements-lock.txt`, T31 Leva 3)
- Pesquisa web: Tavily, com a chave em `TAVILY_API_KEY` (sem ela, a pesquisa avisa que não há serviço e nada é enviado)

## Regras de colaboração (obrigatórias)

1. **Explique de forma simples.** O Flavio está aprendendo.
2. **Mudanças pequenas e incrementais.** Uma tarefa do `BACKLOG.md` por vez.
3. **Toda tarefa vem com testes** (`unittest`) que falham se a mudança for
   desfeita.
4. **Nunca use `eval`, `exec`, `subprocess`, `os.system`** ou qualquer
   execução dinâmica de código no QUANTUM.
5. **Nunca coloque chaves, tokens ou senhas no código**, em testes ou em logs.
   Nunca imprima o valor de `TAVILY_API_KEY`, `OLLAMA_API_KEY`
   nem `GROQ_API_KEY`.
6. **Compatível com Windows e Python 3.14.8.** Use `encoding="utf-8"` ao abrir
   arquivos de texto.
7. **Aponte problemas diretamente.** Se a tarefa pedir algo arriscado ou
   mal pensado, diga antes de implementar.
8. **Não altere** `quantum_memory.jsonl`, `quantum_facts.json` nem os backups
   deles, nem nada dentro da pasta `dados/` (onde eles ficam desde a T24b). São
   dados pessoais do Flavio e estão fora do Git. **Também não leia nem liste a pasta `biblioteca/`**
   (arquivos pessoais lidos só pelo comando `biblioteca`; agentes de código não a abrem; v1.32.0).

## Arquitetura atual (v1.51.0)

A tabela completa (uma linha por arquivo) e os comandos do terminal estão em
[`ARQUITETURA.md`](ARQUITETURA.md): leia só a linha do arquivo que vai mexer. Resumo:

- **Núcleo:** `janela.py` (T30: janela tkinter; desde a fase 2, v1.47.0, as autorizações do portão são digitadas numa janela de autorização aberta só pelo portão e as outras perguntas no campo de conversa; `python janela.py --terminal` mantém a fase 1, com tudo respondido no terminal), `main.py` (`Nucleo.processar` + canal `escrever`/`perguntar`; `main()` é só a casca do terminal), `orchestrator.py`, `comandos.py`, `proposta_comando.py` (propostas de comando por frase normal, A2), `planejador.py` (I2: plano de ferramentas proposto pelo modelo **local** e validado em código; desligado por padrão, `planejar ligado`; cada passo usa o consentimento de sempre; desde a v1.39.0 propõe também `cve` e `analisar nuvem`, pelo mesmo portão; desde a v1.39.2 (R1) "pesquise…" em linguagem natural passa por ele antes da regra fixa, e o comando exato `pesquisar <consulta>` segue direto).
- **Modelos:** `provedores.py` (registro central de provedores: `REGISTRO_PROVEDORES`, `PROVEDORES_NUVEM`, `VERIFICADOR_DE`, `RESERVA_DE`), `ai_engine.py` (Ollama local, Ollama Cloud, Groq; reexporta `provedores.py`), `verifier.py`.
- **Memória e dados:** `memory.py`, `caminhos_dados.py` (pasta `dados/`), `experiencias.py`, `registro_casos.py` (P5: metadados locais de fonte), `registro_rotas.py` (C1: metadados locais de rota e correção), `registro_medidas.py` (medidas: só números de tempo e tokens do modelo local), `reaproveitamento_casos.py` (C2: busca determinística por similaridade e contextualização in-context para sugestão de rotas pelo modelo local).
- **Fontes externas (só mostradas na tela):** `web_search.py`, `fontes_cientificas.py`, `consulta_cve.py`, `leitor_paginas.py`; `compreensao.py` analisa a última fonte no modelo local; `relevancia.py` (portão de relevância) e `caso_recente.py` (último caso, só metadados) desde a v1.25.0.
- **Segurança (governam o sistema):** `autorizacao.py` (portão e auditoria de envios à nuvem), `modo_automatico.py` (porteiro e ferramentas `ligar_modo_automatico` e `subir_modo_automatico`), `compreensao.py`, `limpeza_texto.py`, `analise_nuvem.py`, `privacidade.py`, `planejador.py` (I2), `auditoria_codigo.py` (T20b: `auditar codigo`, auditoria do próprio código por regras fixas, só leitura), `registro_casos.py` (P5: esquema e gravação de metadados locais), `registro_rotas.py` (C1: esquema fechado e gravação de metadados de rota), `registro_medidas.py` (medidas: esquema fechado só de números e gravação), `biblioteca.py` (item 10: leitura de `biblioteca/` com nove travas), `melhorias.py` (T28, v1.45.0: propostas de melhoria a partir dos registros P5 e C1, só na tela), `notas.py` (T29, v1.46.0: criar e desfazer uma nota em `notas/`, a primeira ferramenta de alteração), `triagem_link.py` (T31 Leva 1, v1.48.0: triagem de link por regras fixas, só alerta, sem rede nem disco), `seguranca_pc.py` e `conferir_arquivo.py` (T31 Leva 2, v1.49.0: estado da proteção do Windows e SHA-256 de um arquivo de Downloads, só leitura), `sugestao_frase.py` (C4, v1.51.0: `melhorar frase`, sugestão do modelo local fixo `gemma4:e2b`, validada em código e só na tela), `sempre_disponivel.py` (T32, v1.50.0: ramo `main`, trava de uma instância, saída sem console e relógio de inatividade do `python janela.py --sempre`).
- **Outros:** `calculator.py`, `percepcao.py`, `percepcao_audio.py` (AUD1, v1.41.0: diagnóstico de áudio, serviços e saídas Render via `psutil` e `winreg`), `gravidade.py` (GRAV1, v1.44.0: estudo da gravidade RG × MQ, habilidade 22), `roteiro_avaliacao.md`, `avaliar_roteiro.py`, `avaliar_melhorias.py`.

### Regras que não podem quebrar

- **Proxy do sistema (item 11a, v1.32.1):** todo cliente de rede do QUANTUM (`ollama.Client`, `httpx.get/post/stream`)
  é criado com `trust_env=False`: `HTTP_PROXY`, `ALL_PROXY` e o proxy do Windows não valem, nem para o Ollama local.
  `tests/test_a1_proxy.py` varre o código e falha se aparecer cliente de rede sem a trava. Limite aceito: numa rede que exige proxy ou certificado corporativo (`SSL_CERT_FILE`) a internet do QUANTUM para de funcionar.
- **Leituras externas pelo portão (item 11b2, v1.33.0):** `pesquisar` (Tavily), `wikipedia`,
  `artigos` (OpenAlex) e `cve` (NVD) são as ferramentas `pesquisar_web`, `consultar_wikipedia`,
  `buscar_artigos` e `consultar_cve`, de risco `leitura_externa`. O `s`/`sim` deixou de ser
  perguntado pelo `main.py` e passou a ser do portão: destino, dado inteiro e simulação na tela, aprovação
  presa ao hash da ação e de uso único, freio e Ctrl+C tratados e uma entrada na auditoria
  (`dados/quantum_auditoria.jsonl`, fora do Git) com proposta, decisão e resultado; **a consulta digitada
  e o código CVE ficam gravados ali**, como o texto do `analisar nuvem`. A pesquisa, o freio, a limpeza
  da consulta e a regra D9-b continuam; o resultado só aparece na tela. A A2 e o planejador só
  propõem: seguem pelo mesmo `portao.propor`. O `ler` continua `irreversivel_ou_rede` (frase de confirmação,
  decisão D2). O registro real é montado com `montar_registro` (nome repetido dá erro) e um teste golden
  fixa nome, risco, simulação e destino de cada ferramenta (`tests/test_item11b2_ligacao.py`). Pedido acima de
  500 caracteres, consulta acima do limite da pesquisa ou do termo, e pesquisa sem chave da Tavily nem chegam ao
  portão (só o aviso). **Dado sensível (P1, v1.33.1):** antes da proposta, da simulação e do s/n,
  `privacidade.motivo_bloqueio_consulta_externa` recusa a consulta de `pesquisar`, `wikipedia` e `artigos` que
  tenha CPF, e-mail, telefone com DDD, chave/senha/token, caminho local ou o nome/fato salvo (comparação rígida da
  B5); a tela diz o tipo do dado, nunca o dado, e nada vai ao portão, à rede nem ao disco (`docs/p1_filtro_consulta_externa.md`). **Função `verificar` nas 4 consultas externas (P3, v1.33.3):** as 4 ferramentas declaram `verificar` (`_verificar_leitura_externa`), que confere `success is True`, `answer` não vazio, a consulta devolvida contra os argumentos aprovados e, em `pesquisar_web`, `relevancia["ok"] is True`; quando o serviço falha ou a busca é irrelevante, a auditoria registra também `evento: "verificacao"` com `resultado: "falhou"` (`docs/p3_envios_nuvem_auditoria.md`). A auditoria guarda a consulta como foi digitada (desde a P1, só uma chave sem prefixo conhecido e sem "senha/chave/token" antes chega lá; o `cve` e o `ler` não têm a P1:
  limite aceito) e o `ARQUIVO_AUDITORIA` padrão do `autorizacao.py` ainda é relativo, mas só o `main.py` cria o
  portão e ele passa o caminho ancorado.
- **Gravações em disco aceitas (item 11b2, A7):** além da auditoria do portão (acréscimo), o QUANTUM grava
  em disco em oito lugares (sete deles dados dele mesmo; o outro é a nota que o Flavio pede):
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
  sessão e ainda idêntica ao recibo (ver "Criar nota"). A pasta `notas/` está no `.gitignore` e nenhum agente de código a lê.
  (8) **medidas de tempo** (`registro_medidas.py`, `dados/quantum_casos_medidas.jsonl`, aprovada pelo Flavio em
  06/11/2026): uma linha por resposta DO CHAT dada pelo modelo LOCAL (não pelo `analisar`, planejador ou síntese; a linha não diz qual modelo local respondeu), só com a versão, o dia UTC e até seis números que o
  Ollama informa (segundos de carregar, de ler o contexto, de gerar e total; tokens lidos e gerados). Nunca
  pergunta, resposta, consulta, erro, modelo, provedor, nome, hash nem o `caso_id`: a linha não tem
  identificador de conversa (revela só volume e tamanho das respostas por dia). Só acréscimo, destino fixo, limite de 2 MiB e 1 KiB por linha, sem rotação nem exclusão;
  nunca lê o arquivo de volta, não chama modelo nem rede, e a tela é avisada uma vez se a gravação falhar. O
  nome cai no padrão `quantum_casos*` do `.gitignore` e da auditoria do código (nunca lido nem listado). Só o
  `main.py` chama `registrar_medida`, depois de mostrar a resposta. Nada lê estes números ainda; quem quiser
  lê-los (por exemplo uma tarefa de análise de lentidão) precisa de decisão do Flavio.
  O `caminhos_dados.py` só cria a pasta `dados/` e os `avaliar_*.py` gravam só o
  relatório em `avaliacoes/`, rodados à mão pelo Flavio. **A regra R4 da auditoria do código (`auditar
  codigo`) vigia isso:** abrir arquivo para escrita, apagar, mover, copiar ou criar pasta só é aceito
  nesses módulos (lista fechada `GRAVACAO_PERMITIDA` em `auditoria_codigo.py`; no `main.py`, só dentro de
  `salvar_fatos`; em `registro_casos.py` e `registro_rotas.py`, só dentro de `registrar_evento`; em `registro_medidas.py`, só dentro de `registrar_medida`; em `notas.py`, só dentro de `_criar_exclusivo` e `_apagar_se_igual`). Um módulo novo que grave em disco aparece como achado da R4 até o Flavio decidir
  incluí-lo na lista e nomeá-lo aqui. A R4 olha os `.py`/`.pyw` da
  raiz e de `ferramentas/`, não os testes. Limites: a regra enxerga as formas comuns (inclusive apelidos,
  `getattr` e `open` guardado em outro nome), mas não gravação por texto montado em tempo de execução, por
  módulo em C nem pelo registro do Windows; a lista controla QUEM chama a gravação, não PARA ONDE ela vai (os
  módulos com caminho configurável aceitam qualquer caminho; `registro_casos.py`, `registro_rotas.py` e `registro_medidas.py` usam só o destino fixo; os
  `avaliar_*.py` são liberados por inteiro; e o `main.py`
  também cria `dados/` ao abrir (via `caminhos_dados.py`).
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
  texto) fica só na memória. `desfazer <código>` pede outro `sim` e só apaga a nota se ela ainda for idêntica ao recibo, for
  arquivo comum (sem atalho, junção ou hard link) e for da mesma sessão. A pasta `notas/` (criada pelo Flavio) passa a cada uso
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
- **Janela de autorização (T30 fase 2, v1.47.0):** com `python janela.py`, a pergunta do PORTÃO (`s/n`, `sim`, a frase
  `CONFIRMO A ACAO IRREVERSIVEL`, o `desfazer`) abre uma janela de autorização (`Toplevel`) própria, aberta SÓ pelo portão:
  o `ler_confirmacao_portao` do `main.py` chama `canal.perguntar_aprovacao` (um teste por AST confere que nenhum outro ponto
  chama). O texto do pedido (simulação inteira) é o mesmo que o portão escreve no terminal (`canal.escrever_aprovacao`); o
  campo de resposta só liga 1 s depois e com o fim do texto à vista. **Aprovar é digitar** a resposta; não existe botão que
  aprove (o botão Recusar entrega a resposta vazia). O portão recebe a string e a confere como sempre: `autorizacao.py` não
  mudou (teste de hash). As outras perguntas (texto da nota, `analisar`, números da síntese, registro de experiência, o s/n do `ler`
  antes do portão) são respondidas no campo de conversa, em "modo resposta"; o campo de conversa NUNCA responde ao portão
  (`Controlador.enviar` recusa). Cada pergunta tem um identificador aleatório (`secrets.token_hex(16)`) e a resposta vale uma vez,
  só para ela; resposta atrasada, repetida ou com identificador errado é descartada. Sem resposta em 10 minutos, `Parar`
  (recusa na hora a pergunta e todas as seguintes) ou fechar a janela: recusa (o núcleo recebe `EOFError`, que o portão já trata
  como "não"). Teclas dos 1 s depois de a pergunta chegar são descartadas e o campo de conversa é limpo; o foco só vai para o campo de autorização depois de 1 s sem tecla na conversa. Sem porta, sem
  rede, sem arquivo de troca; o comando `send` do Tk é desligado e `janela.py` não usa `send`, `event_generate` nem lê a
  área de transferência. Limite aceito: um programa malicioso do mesmo usuário do Windows pode simular teclas na janela, como
  já pode no terminal; a auditoria não diz se a resposta veio do terminal ou da janela. Nenhum local de gravação novo.
  `python janela.py --terminal` mantém a fase 1 (tudo no terminal). Desenho: `docs/t30f2_aprovacao_janela.md`.
- **Sempre disponível (T32, v1.50.0):** `pythonw.exe janela.py --sempre` abre a mesma janela da T30 fase 2 (aprovações na janela de
  autorização) **minimizada**; o Flavio cria à mão o atalho na pasta Inicializar do Windows (o QUANTUM nunca se instala, não usa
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
- **Privacidade:** nada criado em modo local (mensagens, respostas, fatos) é
  enviado a um serviço de nuvem. Os serviços de nuvem ficam na lista
  `PROVEDORES_NUVEM` (`provedores.py`, reexportada por `ai_engine.py`) e cada um é um domínio separado: o
  serviço X só recebe registros com `provider == X` (filtrados **antes** da
  janela de 8 mensagens) e o nome do usuário só se ele foi dito no modo X.
  Cada registro de memória guarda `provider` (modo em que nasceu: `local`,
  `ollama_nuvem`, `groq`…) e `producer` (quem produziu: `usuario`, `quantum`,
  `calculadora`, `memoria`, `sistema`). Registros antigos sem `provider`
  nunca vão à nuvem. `preparar_contexto` sem provedor, ou com um provedor
  fora da lista, não envia histórico nem nome. O modo local também recusa modelos com
  `cloud` no nome (T26b); limite: um apelido criado à mão no Ollama para um modelo de
  nuvem não é detectado pelo nome (ver "Depois"). Todo serviço de nuvem novo
  que recebe conversa precisa entrar em `PROVEDORES_NUVEM`; serviços que
  recebem apenas uma consulta ou um link explicitamente enviado pelo usuário
  (Tavily e Jina Reader) ficam fora e nunca recebem contexto. O mesmo vale para o texto
  público de uma fonte mais a pergunta digitada no `analisar nuvem` (T21, fase 1b, abaixo).
- **Leitura de páginas (T19, etapa 1):** só o link digitado é enviado por POST
  HTTPS à Jina Reader, após aviso e confirmação do portão. Não envia histórico,
  nome, fatos nem chaves de outros serviços. `JINA_API_KEY` é opcional e nunca
  aparece na tela (a simulação do portão a mascara). A resposta externa,
  limitada e limpa, só é exibida; não vai ao modelo, à memória nem aos fatos.
  Redirecionamentos não são seguidos.
- **Acesso aberto nos artigos (T19c):** `artigos` mostra o status de acesso aberto e,
  quando há, o link do texto aberto (campo `open_access` do OpenAlex; o OpenAlex continua
  recebendo só o termo). O link só é mostrado se passar por `leitor_paginas.validar_link`
  (a mesma regra do `ler`). Nada é lido sozinho: o link só vai à Jina Reader se o Flavio
  digitar `ler <link>`. Nada vai a modelo, memória ou fatos.
- **Análise de fontes (T21, fase 1a):** o comando `analisar` manda ao modelo
  **local** (nunca à nuvem, nunca a modelo com `cloud` no nome) só instruções
  fixas, a última fonte de `wikipedia`/`pesquisar` e a pergunta: sem histórico,
  nome, fatos nem memória. O texto externo entra como dado (JSON, sem `<` nem
  `>`); a saída nunca vai ao portão nem é gravada, e passa por filtros antes
  de aparecer (frase do portão, afirmação de execução, links novos, comandos,
  pensamento do modelo). Fonte com ordens para a IA pede `sim` antes de ir ao
  modelo. Fonte acima de 4.000 caracteres ou 6.000 bytes é cortada; resposta
  cortada ou com a janela cheia não é mostrada. **Exceção de medição (T21m):** o
  `avaliar_t21.py nuvem|groq` manda à nuvem, depois do aviso e do `sim`, apenas o prompt
  montado com as fixtures de `tests/fixtures_t21*`; o comando `analisar` não muda.
- **Análise de fontes na nuvem (T21, fase 1b):** o comando separado `analisar nuvem` (o
  `analisar` continua só local) manda ao **Ollama Cloud, modelo fixo `gemma4:31b`** (o medido na
  T21m; `OLLAMA_NUVEM_MODELO` não vale aqui) UMA mensagem: as instruções fixas, o texto
  público da última fonte de `wikipedia`/`pesquisar` (que o programa já mostrou na tela e é
  conferido contra ela) e a pergunta que o Flavio digitou para este comando. **Nunca**
  histórico, nome, fatos, memória, experiências nem código. É a ferramenta `analisar_nuvem`
  (`analise_nuvem.py`, `irreversivel_ou_rede`): simulação e a frase `CONFIRMO A ACAO IRREVERSIVEL`
  a cada envio; a ferramenta monta o prompt sozinha a partir de `fontes`, `pergunta` e `nonce`,
  com as mesmas condições da medição (temperatura 0,3, teto de saída 4096, sem pensamento,
  janela 32768). **Trava de dado pessoal:** o envio é recusado, dentro da própria ferramenta, se
  o nome ou um fato do usuário aparecer na pergunta ou nas fontes (texto, rótulo, link), ou se a
  pergunta tentar dizer o nome ("meu nome é…", "sou…"). A comparação ignora acentos e maiúsculas e
  vale também para cada palavra do nome (3 letras ou mais): "Flávio Augusto Silva" bloqueia
  "Flavio" sozinho (`contem_dado_pessoal_nuvem`, a mesma comparação rígida do plano B e do verificador desde a B5). Sem plano B, sem verificação cruzada e sem
  Groq (até reler o DPA sobre treino): erro do serviço só avisa, sem nova tentativa. A saída
  passa pelos mesmos filtros do `analisar` local, só é mostrada e nunca é gravada; a auditoria
  guarda o texto enviado (os argumentos), nunca a resposta. Esta é a exceção nomeada à regra
  "nada criado em modo local vai à nuvem": vale só para a pergunta digitada para este comando,
  que aparece inteira na simulação. **Pelo planejador (I2d Leva 2, v1.39.0):** com `planejar ligado`, o passo
  `analisar_nuvem` (sem argumentos, nível 2) só vale como último passo logo depois de `pesquisar` ou `wikipedia`
  do mesmo plano e só se o pedido, fora de aspas, pedir a nuvem ("na nuvem", "pela nuvem", "cloud"…); depois de
  `biblioteca` o plano é recusado. A pergunta continua digitada no terminal na hora (nunca vem do modelo nem do
  pedido), o caminho é o mesmo do comando (portão, frase, trava de dado pessoal) e a auditoria grava
  `MOTIVO_ANALISE_NUVEM_PLANO`. Desenho: `docs/i2d_catalogo_planejador.md`, Leva 2.
- **Síntese em cenários na nuvem (S1, via a de duas chamadas, v1.27.0; LIGADA na v1.28.0 depois da tentativa 2 aprovada, E8):**
  o comando `sintetizar nuvem <números>` manda ao **Ollama Cloud, modelo fixo `gemma4:31b`** (as mesmas
  condições do `analisar nuvem`) ATÉ DUAS mensagens. A 1ª (extração) leva: as instruções fixas do
  `sintese_nuvem.py`; das pesquisas que o Flavio escolheu pelo número (até 3 das
  pesquisas web **relevantes** desta sessão, listadas por `fontes`), a **consulta que ele digitou** (D7) e
  até 3 trechos que o programa **já mostrou na tela**, com domínio e data estimada; e a pergunta digitada
  para este comando. A 2ª (avaliação), só se houver fato conferido, leva as instruções fixas, a pergunta, as consultas (as mesmas da 1ª, desde a v1.35.0) e
  os trechos que o PROGRAMA achou nas fontes, copiados do texto delas (nada que já não tenha ido na 1ª). **Nunca**
  histórico, nome, fatos, memória, experiências, código nem saída de análises. É a ferramenta
  `sintetizar_nuvem` (`irreversivel_ou_rede`): simulação compacta e a frase `CONFIRMO A ACAO IRREVERSIVEL`
  a cada síntese (uma frase cobre as duas chamadas, E2), no máximo 10 sínteses por sessão (D10). A ferramenta revalida
  tudo (domínio tirado do link, data só `AAAA-MM-DD`, limites de 9100 caracteres e 13.700 bytes: acima
  disso recusa, nunca corta), aplica a trava de dado pessoal na pergunta, nas consultas, nos trechos, nos
  títulos e nos links, confere que cada trecho está no texto mostrado (SHA-256) e pede `sim` se houver
  ordens para a IA num trecho ou no conjunto. O freio `parar` recusa antes de qualquer pergunta. A saída
  de cada chamada passa pelos filtros do `compreensao.py` (sem alterá-lo) e pelos do `sintese_nuvem.py`:
  partes fixas, nada de recomendação de voto ou ação nem aposta em vencedor com voz própria (D9), resposta
  cortada recusada; na 2ª as hipóteses são alternativas e o modelo só diz a qual delas cada fato aponta
  (ou "nenhuma"; lista completa, sem citar nada, v1.27.1); o CÓDIGO monta os cenários (a favor da apontada,
  objeção às outras) copiando os trechos conferidos e escreve o rótulo das analogias. Sem Groq, sem plano B, sem
  verificação cruzada; a saída só é mostrada e nunca é gravada; a auditoria guarda os argumentos. As
  pesquisas guardadas ficam só na memória do programa (`limpar fontes` apaga). Esta é a **terceira exceção
  nomeada** à regra "nada criado em modo local vai à nuvem": vale para as consultas das pesquisas
  escolhidas e a pergunta deste comando, que aparecem na simulação. **Exceção de medição:** o
  `avaliar_sintese.py nuvem` manda, depois do aviso e do `sim`, só os prompts montados com as fixtures
  fictícias de `tests/fixtures_sintese/`. Desenho: `docs/desenho_sintese_duas_chamadas.md` (a via de uma
  chamada, `docs/desenho_sintese_cenarios.md`, esgotou 3 tentativas); régua da medição:
  `docs/regua_sintese.md`. **A tentativa 2 da via a passou em 24/10 (0 marcas à mão, confirmado pelo Flavio) e a
  chave `SINTESE_LIBERADA` foi ligada na v1.28.0** (segue sob o portão: simulação e frase a cada envio).
  O teste com pesquisa real (24/10) mostrou síntese unilateral e incerteza mal calibrada; a **S1.1
  (v1.28.1)** pede ressalvas no prompt e, no código: tira dos cenários o trecho cortado pelo buscador,
  mostra a data do buscador em cada fato, sobe "baixa" para "média" com motivo, não repete a objeção e
  avisa de épocas misturadas e de "só um lado" (§7c do desenho). Medição da S1.1: tentativa 1 reprovada (ressalva fora dos cenários numa rodada);
  v1.28.2 (tentativa 2) pede, na 2ª chamada, a versão LIMITADA de uma hipótese ampla e manda o fato que
  restringe o alcance apontar para ela. Reprovada à mão (2 marcas). **v1.29.0: S1-simples** — o modelo não
  atribui mais fatos a hipóteses (só propõe hipóteses, indicador e incerteza); a chave `SINTESE_LIBERADA`
  volta a False até medir a versão simples (§7d do desenho). **v1.30.0:** a S1-simples passou na
  tentativa 1 (24/10, 12/12 automáticos, 0 marcas à mão) e a chave `SINTESE_LIBERADA` foi ligada. **v1.31.0** (depois do teste real da vacina do Butantan): nota de idade dos fatos contra HOJE (fato mais recente com mais de 180 dias: "o que os cenários tratam como futuro pode já ter acontecido") e a consulta aparece em "A síntese usará…" antes da confirmação. **v1.34.0 (item 19, só código):** pergunta de definição ("o que são X", pela pergunta digitada ou, com a padrão, por todas as consultas) faz só a 1ª chamada e mostra só os fatos; notas na tela para domínio com o nome da consulta (`nota_de_produtor`, heurística) e para data do buscador igual a hoje de anos atrás (`nota_de_data_suspeita`); a recusa por dado pessoal diz ONDE disparou (`onde_dado_pessoal`: "consulta da P1", "link de F2"…), nunca a palavra. Nada disso muda o que vai à nuvem (a definição só envia menos). **v1.35.0 (linha 19b, teste real de 26/10):** os 3 trechos mostrados da pesquisa (e só eles vão ao `analisar` e à síntese) são escolhidos entre os 5 da Tavily por relevância, domínio diferente, números diferentes e data mais nova, a partir do 1º relevante da Tavily (`web_search.ordem_para_tela`); nota "trechos com os mesmos números" (`nota_de_mesmos_numeros`, heurística); a 2ª chamada pede hipóteses sobre a pergunta (ou, com a pergunta padrão, sobre o que as consultas procuravam), sem hipótese contrária sem fato, e leva as consultas; medição aprovada na tentativa 1 (26/10, 12/12 automáticos, 0 marcas à mão). Desenho: `docs/s1_19b_teste_real.md`. **v1.36.0 (item 18, S1 fase 2):** com `planejar ligado`, o catálogo do `planejador.py` ganha `sintetizar` (sem argumentos, nível 2, destino Ollama Cloud), aceito só como último passo depois de 2 ou 3 `pesquisar` e só quando o pedido pede busca e síntese/comparação/cenários/previsão (`pedido_pede_sintese`, excluindo "previsão do tempo"). O passo usa apenas as pesquisas guardadas pelos `pesquisar` daquele plano, pede a pergunta ao Flavio no terminal e segue pelo mesmo portão da fase 1 (`MOTIVO_SINTESE_PLANO` na auditoria). Desenho: `docs/s1_fase2_planejador.md`.
- **Subidas pontuais do modo automático (item 4c; portão na P3, v1.33.3):** sob o modo automático (`usar automatico`,
  aprovado via ferramenta `ligar_modo_automatico` com risco `irreversivel_ou_rede` no portão),
  perguntas que cumprem estritamente os critérios da regra (ciência geral, oração única com
  pedido explícito de profundidade, no máximo 15 palavras e 120 caracteres, nenhuma
  correspondência com a lista rígida R1–R12) podem ser enviadas ao Ollama Cloud (modelo fixo
  `gemma4:31b`) pela ferramenta `subir_modo_automatico` (`leitura_externa`, `destino="Ollama Cloud"`, com `simular` e `verificar`) no portão. Os argumentos enviados ao portão e gravados em `dados/quantum_auditoria.jsonl` levam apenas `{"hash_pergunta": sha256}` (nunca a pergunta nem a resposta em texto claro na auditoria); a simulação mostra a pergunta pendente na tela, o `s`/`sim` é perguntado pelo portão e o `verificar` confere que houve resposta não vazia do modelo fixo `gemma4:31b` (`docs/p3_envios_nuvem_auditoria.md`). É enviada
  apenas a pergunta atual no padrão mínimo canônico, sem histórico local, memória, fatos nem chaves.
  Máximo de 20 subidas por sessão; o freio `parar` desliga as subidas; falhas na nuvem descem ao
  modelo local inteligente sem plano B e suspendem novas subidas na sessão; sem verificação cruzada.
  Esta é a segunda exceção nomeada à regra "nada criado em modo local vai à nuvem".
- **Consulta de CVE (T20a):** `cve CVE-AAAA-NNNN` manda ao NVD (`services.nvd.nist.gov`, endereço fixo)
  **só** o código, validado por regex fechada com dígitos ASCII (nunca texto livre), e só depois do
  `s`/`sim` do Flavio (D9-b, nível 2); o freio `parar` recusa antes da pergunta. Nada de histórico, nome,
  fatos nem chaves. A resposta é limpa, limitada e só mostrada: não vai a modelo, memória, fatos nem
  `ultima_fonte`. O NVD fica fora de `PROVEDORES_NUVEM` (como Tavily e Jina) e da A2. **Desde a v1.39.0 (I2d
  Leva 2)** o planejador pode propor o passo `cve`, só com um código `CVE-AAAA-NNNN` escrito INTEIRO no pedido limpo
  e no digitado (o modelo não inventa nem disfarça código), renormalizado na execução e com o mesmo s/n do portão;
  `cve` conta no limite de 3 passos que saem do computador e um `analisar` logo depois dele é retirado com aviso.
- **Verificação cruzada (T18a; filtro P1 e auditoria na P3, v1.33.3):** a resposta do Ollama Cloud é conferida pelo
  Groq e a do Groq pelo Ollama Cloud (`VERIFICADOR_DE` em `ai_engine.py`);
  nunca por ela mesma. Só a pergunta atual e a resposta vão ao verificador:
  nada de histórico. **Regra única + filtro P1 (`privacidade.motivo_bloqueio_verificacao_cruzada` e `bloqueia_verificacao_cruzada`):**
  a verificação é pulada se (1) a comparação rígida (sem acento, sem maiúscula, por
  palavra do nome de 3 letras ou mais; nome de uma palavra só vale inteiro, até com 2
  letras) achar o nome ou um fato do usuário na pergunta ou na resposta; (2) a pergunta
  se apresentar ("meu nome é…", "me chamo…", "me chama de…", "sou…", "my name is…"),
  **mesmo sem o nome estar salvo**; (3) a resposta repetir um nome que o usuário disse
  nas mensagens recentes enviadas àquele serviço (as mesmas do `preparar_contexto`),
  salvo ou não, inclusive um nome já trocado; (4) desde a **P3 (v1.33.3)**, `motivo_bloqueio_consulta_externa` achar CPF, e-mail, telefone com DDD, chave/senha/token ou caminho local na pergunta ou na resposta. A tela diz o motivo ("Não pedi a conferência de outra nuvem:
  …"; para a P1, "a pergunta ou a resposta parece ter <motivo>. Não mandei nada para lá." — texto reescrito na v1.50.4). Cada envio efetivo da verificação cruzada grava uma linha `evento="envio_nuvem"` (`origem="verificacao_cruzada"`, `destino`, `hash_pergunta` SHA-256 validado, `motivo` e `resultado`) em `dados/quantum_auditoria.jsonl` via `autorizacao.auditar_envio_nuvem` (nunca texto claro). Limites aceitos, todos para o lado seguro: "Sou estudante…" e um sobrenome
  comum também pulam; um nome citado sem frase de apresentação e não salvo não é pego
  (o código não sabe que é um nome). A lista de frases é uma só
  (`privacidade._PADRAO_AUTO_APRESENTACAO`, fonte única usada no `analisar nuvem`, no verificador, no plano B e no modo automático). Um
  aviso aparece uma vez por sessão (por modo) antes do primeiro envio; `verificar
  desligado` / `verificar ligado`.
  Modo local: `nao_verificada`, nada é enviado. Registros antigos com
  `provider` `gemini` ou `mistral` (serviços removidos) continuam no arquivo,
  mas nunca vão a nenhum serviço.
- **Plano B entre nuvens (T11, etapa 1; auditoria na P3, v1.33.3):** em modo de nuvem, se o serviço
  atual falhar por motivo temporário (HTTP 402, 429, 5xx ou demora), só a
  pergunta atual vai ao outro serviço de nuvem (`RESERVA_DE` em
  `ai_engine.py`), com o contexto montado para ele (`preparar_contexto` com
  `provedor=` a reserva): nunca o histórico nem o nome de outro domínio.
  A troca vale só para aquela resposta; o modo não muda. Nunca há plano B
  no modo local, com `verificar desligado` ou se a pergunta tiver o nome ou
  um fato do usuário, se apresentar ou tiver dado sensível (a mesma regra única da
  verificação cruzada, B5 + P1, desde 07/11/2026; a tela diz "a pergunta tem seu
  nome ou um fato seu", "a pergunta parece dizer o seu nome" ou "a pergunta
  parece ter <tipo do dado: CPF, e-mail, telefone, chave ou caminho>"). Um aviso aparece uma vez por sessão, antes da
  primeira troca, e a linha "↪ Plano B" a cada envio. Desde a **P3 (v1.33.3)**, cada envio efetivo do Plano B grava uma linha `evento="envio_nuvem"` (`origem="plano_b"`, `destino`, `hash_pergunta` SHA-256 validado, `motivo` e `resultado`) em `dados/quantum_auditoria.jsonl` via `autorizacao.auditar_envio_nuvem` (nunca texto claro). Pergunta e resposta
  são gravadas com o `provider` de quem respondeu e ficam `nao_verificada`
  (o verificador seria o serviço que acabou de falhar). Se a reserva também
  falhar, nada é gravado na memória de conversa e não há nova tentativa. O `avaliar_roteiro.py`
  desliga o plano B (`PLANO_B_LIGADO`).
- **Confiança:** só `verificacao == "ok"` conta como verificada. O campo antigo
  `verified` é ignorado.
- **Contexto:** conteúdo com várias linhas é delimitado com `  │` para não
  forjar rótulos como "Sistema:" ou "QUANTUM (verificada):".
- **Pesquisa web:** avisa antes de enviar a consulta sempre que ela vai para
  um serviço diferente do provedor atual, dizendo qual. Desde a v1.20.1 a consulta
  exata e o destino aparecem na tela e a pesquisa só sai do computador depois de
  `s`/`sim` do Flavio (regra D9-b, nível 2); o serviço anunciado é o que recebe a consulta.
  Desde a v1.20.2 o mesmo vale para `wikipedia <termo>` e `artigos <termo>` (só o termo sai). Em todo
  pedido de nível 2 o freio `parar` recusa **antes** da pergunta e caractere de controle ou invisível é
  recusado (desde a v1.20.1; a v1.20.2 estende isso aos comandos exatos `wikipedia` e `artigos`).
  **v1.25.0:** a tela mostra a consulta exata enviada e o filtro de tempo; resultado sem relação com a
  consulta (`relevancia.py`) para o fluxo antes do `analisar` e não vira fonte. O último caso guarda só
  metadados (nunca texto de página nem saída de modelo), fica só na memória do programa e um pedido de
  conclusão recebe texto fixo do código, sem modelo. A regra 10 dos prompts (P4, v1.33.4) diz que só o nome do usuário vale como fato da memória e que o histórico não é fato. A regra 13 dos prompts (idêntica em `main` e
  `modo_automatico`) diz ao modelo que a pesquisa existe, que ele não recebe o resultado e que nunca diga que pesquisou:
  texto fixo, sem dado do usuário. Limite aceito: sem `TAVILY_API_KEY` a frase "tem pesquisa web" não vale
  (o texto não pode variar sem quebrar a paridade com o envio do modo automático); a tela diz o erro.
  **Regra 14 (C3 Leva 3, v1.50.1):** também idêntica nos dois prompts, pede tom de conversa (natural, cordial, por "você"; não muda o
  tamanho nem o formato pedido). Texto fixo, sem dado do usuário; vai ao mesmo serviço que já recebe o prompt. O hash SHA-256 das
  regras 1–13 é guardado em `tests/test_c3_leva3_prompt.py`. Desenho: `docs/c3_conversa_natural.md`.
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
- **Auditoria do próprio código (T20b):** `auditar codigo` é a ferramenta `auditar_codigo`
  (`leitura`, sem argumentos) do portão. Lê como texto, sem importar nem executar, só a lista
  fechada `LEITURA_PERMITIDA` de `auditoria_codigo.py`: na raiz (sem subpastas) `.py`, `.pyw`,
  `.md`, `.ps1`, `requirements.txt` e `.gitignore`; em `tests/` (com subpastas) `.py`, `.pyw`,
  `.md`, `.txt` e `.json`; em `docs/` e `referencias/` (com subpastas) `.md`; em `ferramentas/` (sem subpastas)
  `.ps1`, `.py` e `.pyw`; e a lista de caminhos do `.git/index`. **Nunca** lê nem lista `dados/`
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

## Arquivos que governam o sistema

Estes arquivos decidem o que o QUANTUM pode fazer. **Nenhuma tarefa de
auto-aprimoramento pode alterá-los.** Só mudam por tarefa pedida pelo
Flavio, feita num ramo e revisada pelo Claude (Opus, esforço alto):

- `autorizacao.py` (portão de autorização e `REGISTRO_FERRAMENTAS`, o
  registro fixo de ferramentas e seus riscos);
- `tests/test_t12_autorizacao.py` (os testes que provam as regras do portão);
- `compreensao.py` (filtros de entrada e saída do texto externo enviado ao modelo,
  T21) e `tests/test_t21_compreensao.py` (os testes que provam esses filtros);
- `analise_nuvem.py` (a ferramenta `analisar_nuvem`: o que pode ir ao Ollama Cloud na análise de
  fontes, T21 fase 1b) e `tests/test_t21n_analise_nuvem.py` (os testes que provam que só vai o
  prompt medido, só com a frase de confirmação, e que dado pessoal, Groq e plano B ficam de fora);
- `limpeza_texto.py` (a limpeza do texto externo que vai à tela e ao modelo, T23) e
  `tests/test_t23_limpeza_texto.py` (os testes que provam que o que vai ao modelo
  não mudou, as regras da limpeza, a recusa de links disfarçados e que ninguém
  voltou a copiar a limpeza; `autorizacao.py` é a única exceção, de propósito);
- `modo_automatico.py` (o porteiro determinístico, listas rígidas R1–R12 e ferramentas
  `ligar_modo_automatico` e `subir_modo_automatico`, item 4c e P3) e `tests/test_modo_automatico.py` (os testes que
  provam o porteiro, os limites de subida e a confirmação s/n);
- `privacidade.py` (as regras de privacidade e proteção de dados pessoais: detecção de dados
  do usuário, regra única de bloqueio a outra nuvem B5, autoapresentação e isolamento por provedor, item 4e) e
  `tests/test_t4e_privacidade.py` (os testes que provam a paridade estrita golden, invariantes e arquitetura);
  o filtro de dado sensível das consultas externas (`motivo_bloqueio_consulta_externa`, P1) e da verificação cruzada (`motivo_bloqueio_verificacao_cruzada` e `bloqueia_verificacao_cruzada`, P3), `tests/test_p1_consulta_externa.py` e `tests/test_p3_envios_nuvem_auditoria.py` também; os trechos do `main.py` que os aplicam
  (`_COMANDOS_COM_FILTRO_SENSIVEL`, `Nucleo._consulta_tem_dado_sensivel`, as duas chamadas no
  `_tratar_proposta` e no `_propor_leitura_externa`, `_verificar_leitura_externa`, `_registrar_auditoria_nuvem`, `responder_pelo_plano_b` e `verificar_resposta`) seguem a mesma regra de revisão;
- `planejador.py` (o planejador de pedidos, I2: catálogo fixo de ferramentas que um modelo pode
  propor, validação do plano, modelo medido `MODELO_PLANEJADOR` e o texto do prompt, que foi o
  medido) e `tests/test_i2_planejador.py`, `tests/test_i2_integracao.py` e
  `tests/test_i2_ollama_plano.py` (os testes que provam a validação, o s/n a cada passo que sai do
  computador, o modelo fixo, que o plano nunca volta ao modelo e que o planejador só fala com o
  Ollama local, sem modelo "cloud"). Os trechos que aplicam essas regras fora do arquivo
  (`Nucleo._tentar_plano`, `_executar_plano`, `_executar_passo`, `_aviso_sintese_indisponivel`,
  `_aviso_analise_nuvem_indisponivel` e `_sintetizar_do_plano` no `main.py` e `OllamaProvider.gerar_plano` no `ai_engine.py`) seguem a mesma
  regra de revisão;
- `auditoria_codigo.py` (a auditoria do próprio código, T20b: a lista fechada do que pode ser
  lido do disco e do que nunca é lido) e `tests/test_t20b_auditoria_codigo.py` (os testes que
  provam, com um espião, que nada proibido é aberto nem listado, que o valor de uma chave nunca
  aparece e que a ferramenta só lê). A lista fechada `GRAVACAO_PERMITIDA` da R4 faz parte dele: ampliá-la
  é ampliar o que o QUANTUM pode gravar, e o teste golden dela fica em `tests/test_item11b2_ligacao.py`.
  Os trechos do `main.py` que ligam a ferramenta
  (`mostrar_auditoria_codigo`, `_PADRAO_AUDITAR_CODIGO` e a linha `REGISTRO_AUDITORIA_CODIGO` do
  registro no `Nucleo`) seguem a mesma regra de revisão: é ali que a saída poderia ser desviada
  para um modelo ou para a memória;
- `registro_casos.py` e `tests/test_registro_casos.py` (P5: esquema fechado, projeção só de metadados e
  gravação no destino fixo); os pontos de integração `_gravar_evento_caso`, `_registrar_caso`,
  `_registrar_analise` e `_guardar_pesquisa` no `main.py`, a permissão estreita da R4 em
  `auditoria_codigo.py` e esta seção também seguem a revisão independente;
- `registro_rotas.py` e `tests/test_registro_rotas.py` (C1: eventos fechados de desfecho/correção e
  gravação no destino fixo); os pontos `_gravar_evento_rota`, `_corrigir_rota` e
  `_interpretar_comando_corrigir_rota` no `main.py`, o campo `caso_id` de `Memory.adicionar`, a permissão
  estreita da R4 em `auditoria_codigo.py` e esta seção também seguem a revisão independente;
- `registro_medidas.py` e `tests/test_registro_medidas.py` (medidas de tempo: esquema fechado só de números e
  gravação no destino fixo); `Nucleo._gravar_medida` e a chamada dela no `main.py`, a permissão estreita da R4
  em `auditoria_codigo.py` e esta seção também seguem a revisão independente;
- `sintese_nuvem.py` (a ferramenta `sintetizar_nuvem`, S1: o que pode ir ao Ollama Cloud na síntese, as
  travas e os filtros da saída) e `tests/test_s1_sintese.py`. Os trechos do `main.py` que alimentam o envio
  (`Nucleo._guardar_pesquisa`, `_mostrar_pesquisas_sessao`, `_pesquisas_para_sintese`, `_sintetizar_nuvem`,
  os comandos `fontes`, `limpar fontes` e `sintetizar` no `_processar` e a linha `registro_sintese` do
  portão) seguem a mesma regra de revisão: a conferência "está na tela" usa o texto guardado por eles;
- `biblioteca.py` (as nove travas da leitura de `biblioteca/`, item 10) e `tests/test_item10_biblioteca.py`
  (decisão D5 do item 10; incluído na auditoria de marco, 24/10). Os trechos do `main.py` que ligam as
  ferramentas, guardam `parte_biblioteca`, decidem o que o `analisar` usa e qual modelo, e a recusa do
  `analisar nuvem` seguem a mesma regra de revisão;
- `tests/test_item11b_portao_v2.py` (os testes do portão v2: `leitura_externa`, `verificar`,
  `reverter`, `desfazer`, simulação inteira, Ctrl+C e registro sem nome repetido);
- `tests/test_item11b2_ligacao.py` (o portão v2 ligado ao resto: o golden do registro real, as quatro
  consultas externas pelo portão e auditadas, o comando `desfazer`, a âncora de `dados/` e a regra R4). Os
  trechos do `main.py` que fazem essa ligação (`registro_leituras_externas`, `_propor_leitura_externa`, o
  ramo `leitura_externa` do `_tratar_proposta`, `_mostrar_erro_pesquisa_web`, `_comando_desfazer` e a
  montagem do registro com `montar_registro`) seguem a mesma regra de revisão. O
  `tests/test_t21_compreensao.py` só mudou o ajudante que finge o portão: as quatro consultas externas
  agora usam o portão de verdade;
- `melhorias.py` (T28: os leitores dos dois registros com as cinco travas, os sinais e seus limiares, o prompt, a validação e as
  travas D5 da saída do modelo) e `tests/test_t28_melhorias.py`. Os trechos do `main.py` que ligam a ferramenta
  (`mostrar_propostas_melhorias`, o tratamento do comando e do "quase igual" no `_processar`, a linha do registro no `Nucleo` e a
  palavra "propor" na lista do CTX1) e o parâmetro opcional `num_predict` de `gerar_plano` (`ai_engine.py`) seguem a mesma regra de
  revisão: é ali que a saída poderia ser desviada para a memória ou para outro modelo. A régua `docs/regua_t28.md` e as fixtures
  `tests/fixtures_t28/` foram fixadas antes de medir e não mudam nesta via;
- `notas.py` (T29: a única ferramenta que cria e apaga arquivo fora dos registros: nome e forma do texto, travas da pasta,
  criação exclusiva, verificação e reversão) e `tests/test_t29_notas.py`. Os trechos do `main.py` que a ligam
  (`_comando_criar_nota`, `_acionar_freio`, `_PADRAO_CRIAR_NOTA` e `_PADRAO_CRIAR_NOTA_QUASE`, o tratamento no `_processar`, a linha
  `registro_notas` do portão e a tradução de erro no `_comando_desfazer`) seguem a mesma regra de revisão. Ampliar a pasta, o
  tamanho, a origem do texto ou o que o `desfazer` apaga é ampliar o que o QUANTUM pode alterar;
- `janela.py` e `tests/test_t30_janela.py`, `tests/test_t30f2_aprovacao.py` (T30 fase 2: a janela passou a ser uma fonte de aprovação; a janela de autorização, os identificadores, o prazo, o Parar e o fechar, o roteamento e a prova de que o `autorizacao.py` não mudou). Os trechos do `main.py` que a ligam (`ler_confirmacao_portao` e o `escrever=` do portão, escolhido por `getattr(canal, "escrever_aprovacao", None)` no `Nucleo.__init__`) seguem a mesma regra de revisão. Ampliar o que o campo de conversa pode responder, tirar o prazo ou criar um botão que aprova é enfraquecer o portão;
- `sugestao_frase.py` e `tests/test_c4_sugestao_frase.py` (C4: o prompt fixo, as listas `PERMITIDOS` e `PROIBIDOS` de comandos e as regras V1 a V8 que barram a sugestão do modelo; o trecho do `main.py` que liga `melhorar frase` (`pedido_sugestao`) segue a mesma regra de revisão: é ali que o texto digitado ou a sugestão poderiam ser desviados para a memória, o planejador, os registros ou a nuvem, ou que a sugestão poderia ser executada);
- `triagem_link.py` e `tests/test_t31_triagem_link.py`, `tests/test_t31_triagem_golden.py` (T31: as regras fixas de alerta de link
  e a tabela golden de 30 links perigosos e 15 legítimos, fixada antes do código). Os trechos do `main.py` que a ligam
  (`mostrar_triagem_link`, o tratamento de `checar link` no `_processar`, a linha dos alertas no fim de `mostrar_resultado_externo`
  e a linha `REGISTRO_TRIAGEM` do portão) e a linha de triagem de `_simular_leitura` no `leitor_paginas.py` seguem a mesma regra de
  revisão: é ali que o alerta poderia ser desviado para a memória ou para um modelo, ou que um link sensível poderia chegar à auditoria.
  A regra R5 vive no `auditoria_codigo.py` (já listado acima);
- `conferir_arquivo.py` e `tests/test_t31_leva2.py` (T31 Leva 2: a única leitura fora da pasta do programa que o usuário pede por comando:
  a pasta Downloads, o nome, o tamanho, as travas de atalho e o que é mostrado). Ampliar a pasta, o tamanho, o conteúdo mostrado ou
  tirar a validação do nome antes do disco é ampliar o que o QUANTUM lê. Os trechos do `main.py` que a ligam (`mostrar_conferencia_arquivo`,
  `mostrar_seguranca_pc`, o despacho no `_processar` e as linhas do registro do portão) seguem a mesma regra de revisão. O `seguranca_pc.py`
  só observa e não entra na lista;
- `sempre_disponivel.py` e `tests/test_t32_sempre_disponivel.py` (T32: quem pode iniciar sozinho e quando: o ramo `main`, a trava de
  uma instância, a saída e a entrada sem console, o relógio de 60 min). Os trechos do `main.py` que a ligam (`iniciar_terminal`,
  `Nucleo.voltar_ao_local`, `Nucleo._usar_local` e `Nucleo.descricao_modo`) e do `janela.py` (`iniciar`, o argumento `--sempre`, o X que
  minimiza, o `<Map>`, o `trazer_a_frente` e o relógio no `_trabalhar`) seguem a mesma regra de revisão. Ampliar o que roda sem o Flavio
  (qualquer relógio, observação ou ação com a janela escondida), tirar a conferência do ramo ou deixar o `voltar_ao_local` ligar algo é
  enfraquecer o portão;
- esta seção do `PROJETO.md`.

Regras do portão (T12), que nenhuma mudança pode enfraquecer:
- O modelo e o resto do código só **propõem** ações. Ferramenta fora do
  registro é recusada. O risco que vale é o do registro; declarar outro é
  recusado.
- `leitura` executa sem perguntar e fica registrada. `leitura_externa` (item 11b)
  manda para fora só um dado curto digitado pelo Flavio, a um serviço de endereço
  fixo: mostra destino, dado inteiro e simulação e exige `s`/`sim`; dado com caractere
  de controle, invisível, quebra de linha ou acima de 500 caracteres é recusado antes
  de perguntar. `alteracao_reversivel` mostra a simulação INTEIRA (acima de 2.000
  caracteres ou 40 linhas a ação não executa), exige "sim" digitado no terminal,
  depois confere o resultado com `verificar` e guarda um recibo só na memória; o
  `desfazer` é uma ação nova, com "sim", só para recibos desta sessão (comando digitado
  `desfazer [código]`, fora da A2 e do planejador; desde a T29 a lista traz as notas criadas na sessão). Cada ferramenta
  declara os campos que o seu risco exige (`simular`, `destino`, `verificar`,
  `reverter`); o portão não abre com ferramenta mal declarada. `irreversivel_ou_rede`
  exige simulação (dry-run) e a frase `CONFIRMO A ACAO IRREVERSIVEL`. Ctrl+C numa
  ação grava `interrompida` na auditoria e segue.
- A aprovação vale só para a ação exata (SHA-256 do JSON canônico de
  ferramenta + argumentos), uma única vez, e fica só na memória.
- A aprovação só nasce da leitura do terminal dentro do portão (ou, na janela da T30 fase 2, do que o Flavio DIGITA na janela de autorização, ver "Janela de autorização"): nenhum
  texto do modelo, de página, de log ou de resultado de ferramenta aprova.
  **Exceção aceita (P2, v1.33.2):** nas medições (`avaliar_roteiro.py`, `avaliar_t21.py`) o Flavio responde
  UMA vez, no terminal, se a rodada autoriza as consultas externas do portão; só `sim` autoriza e o script repete
  essa resposta em cada "Executar? (s/n)", inclusive nas consultas que o modelo ou o planejador propuserem
  durante a rodada (a P1 continua filtrando). Sem `sim`, todo s/n recebe `n`. Os outros prompts do portão
  (alteração, frase irreversível) recebem sempre `n` nas medições. O relatório grava a escolha.
- Auditoria em `dados/quantum_auditoria.jsonl` (fora do Git), sempre em modo de
  acréscimo, com segredos mascarados; sem auditoria, nada executa.
- `parar` aciona o freio: tudo é recusado até reiniciar o programa.
- `autorizacao.py` não importa modelos, provedores, rede nem ferramentas, nem o
  `limpeza_texto.py`: a limpeza de texto dele é uma cópia própria, de propósito,
  para o portão não depender de código que o QUANTUM poderia alterar.

## Como testar

```powershell
python -m unittest discover -s tests -t . -v
```

Todos os testes precisam passar. Os testes **não** usam rede nem Ollama
(tudo é simulado). `tests.abrir_nucleo` simula a consulta de estado do provedor
local, e `tests.sentinela_rede` bloqueia e verifica qualquer `socket.connect`.
Para avaliar a qualidade das respostas, use o
`roteiro_avaliacao.md` rodando `python main.py` de verdade.

## Fluxo de trabalho

Desde 09/10/2026 o código foi feito **só pelo Claude Code** (decisão do Flavio:
processo mais rápido, mais autônomo e econômico no limite do plano). O Copilot
está aposentado.

**Teste do Gemini (decisão do Flavio, 13/10/2026):** o Gemini (Antigravity) passa a programar
as tarefas, seguindo o `GEMINI.md`, **só no clone limpo sem a pasta `dados/`** e só depois de o
Flavio conferir a política de dados do Antigravity (recusar o treino). O Claude Code fica como
**revisor independente, só de leitura**, das tarefas que mexem em privacidade, no portão ou em
arquivo que governa o sistema, e faz a auditoria de marco: quem programou não audita. Critérios,
veredito e placar em [`docs/teste_gemini.md`](docs/teste_gemini.md), escritos antes de medir. Onde
este documento diz "Claude Code" no ciclo abaixo, leia o agente que está programando.

| Quem | Papel |
|---|---|
| **Flavio** | Escolhe a tarefa, roda as medições reais no PC (roteiros, Ollama) e decide o merge dizendo "pode juntar" |
| **Gemini (Antigravity)** | Em teste: planeja, implementa, testa, documenta e faz o Git (ramo, commit, push, merge depois do "pode juntar") |
| **Claude Code** | Revisão independente só de leitura e auditoria de marco; faz as tarefas que o Flavio pedir a ele; plano de reserva se o teste reprovar |
| **GPT** | Opcional: conteúdo e casos de teste em português; não escreve código nem decide versões |

### Ciclo de uma tarefa

1. Pegar **a primeira tarefa não feita** da tabela "Ordem única de trabalho"
   do `BACKLOG.md` e dizer ao Flavio, no começo, qual modelo e esforço usar.
2. `git checkout main; git pull` e criar o ramo: `git checkout -b nome-da-tarefa`.
3. Implementar com testes. Durante o trabalho, rodar só o módulo de teste
   afetado; **a suíte completa roda uma vez, antes do commit**
   (`python -m unittest discover -s tests -t . -v`).
4. Se a tarefa mexe em arquivo que governa o sistema, em privacidade ou em
   texto externo indo ao modelo: **uma** revisão independente (subagente só de
   leitura, com pedido curto e sem a conclusão do autor). Corrigir no mesmo
   ramo; não há segunda rodada. Nas outras tarefas basta reler o próprio diff.
5. Documentar no mesmo ramo: `HISTORICO.md` (topo), tirar do `BACKLOG.md` e do `BACKLOG-REFERENCIA.md`,
   `VERSAO` e `PROJETO.md` se mudou a arquitetura. Se a versão subiu, acrescentar a
   linha da versão em `avaliacoes/METRICAS.md` (seção 4: total de testes e commit;
   as notas do roteiro só se foram medidas, senão "não medido").
6. Commit e `git push -u origin nome-da-tarefa`; conferir com
   `git ls-remote --heads origin nome-da-tarefa`.
7. Relatório curto ao Flavio: o que mudou, por quê, e os comandos para testar.
   Ao fechar a tarefa, entregar também o **prompt pronto do próximo chat**
   (próxima tarefa da "Ordem única", estado atual, passos e a linha
   "Modelo: ___; esforço: ___").
8. Se a mudança afeta respostas, o Flavio roda os blocos relevantes do roteiro
   e o Claude Code registra o resultado.
9. **"pode juntar"**: uma só aprovação cobre código e documentação do ramo. O
   Claude Code faz `git checkout main; git pull`, o merge `--no-ff`, roda a
   suíte e envia o `main`. **Fim de cada tarefa:** depois do push do `main`,
   rodar `powershell -ExecutionPolicy Bypass -File .\ferramentas\atualizar-clones.ps1`
   para deixar os dois clones (`quantum-gemini` e `QUANTUM`) no `main` atualizado.

Tarefa **só de documentação** (nenhum `.py` nem `.ps1`) vai direto no `main`,
com o diff mostrado ao Flavio antes do `git push` ("pode publicar").

### Estimativa de chance e persistência (decisão do Flavio, 28/10/2026)

Vale para o DESENVOLVIMENTO do QUANTUM (Claude Code e Gemini). Para o QUANTUM em execução, vale só como proposta: ele pode sugerir caminhos alternativos, mas toda ação continua passando pelo portão de autorização. Esta regra não muda nenhuma regra de segurança.

1. Estimativa antes de implementar. Toda tarefa, ideia, ajuste ou melhoria nova começa com:
   - chance de dar certo, em faixa (ex.: "entre 60% e 80%");
   - impacto esperado (baixo, médio ou alto) e em qual habilidade do mapa;
   - o motivo, apoiado no histórico do projeto (HISTORICO.md, avaliacoes/, tentativas anteriores de tarefas parecidas) e nos riscos conhecidos.
   Isto é um julgamento calibrado, não um teste estatístico. Diga isso e diga quantos casos parecidos o histórico tem (poucos casos = faixa larga). Depois da medição, registre no HISTORICO.md a faixa prevista e o resultado real, para calibrar as próximas estimativas.
2. Chance baixa não é desistência. Se a chance for baixa (abaixo de 40%), não largue a ideia e não implemente às cegas: gere de 2 a 3 caminhos alternativos, estime cada um do mesmo jeito e proponha o de melhor chance. Continue gerando caminhos novos enquanto houver ideia plausível.
3. Travas que continuam valendo. Orçamento de 3 tentativas por via, com o critério de pronto fixado ANTES de medir e nunca mudado depois. Três reprovações na mesma via obrigam a trocar de via, não a repetir. A persistência troca de caminho; não repete o mesmo e não queima o limite do plano.
4. Quando parar e perguntar. Se todas as vias plausíveis esgotarem o orçamento, ou se o próximo caminho cair na lista de parada, pare e faça UMA pergunta curta ao Flavio com a recomendação. Isso não é desistir: é devolver a decisão a ele.
5. Tarefas de documentação e correções mecânicas só precisam de uma linha de estimativa.

### Economia do limite do plano

- **Modelo por tarefa:** Sonnet, médio é o padrão; Sonnet, baixo para
  documentação e scripts simples; **Opus, alto só** para desenho de segurança e
  privacidade (portão, T11, T20, T23) e auditorias de marco.
- **Um chat por tarefa.** Terminada a tarefa, o Flavio abre um chat novo com o
  prompt que o chat anterior entregou;
  sessões longas gastam limite relendo o passado e são resumidas à força.
- **Ler com critério:** o `PROJETO.md` e o `BACKLOG.md` (agora curto) são lidos
  inteiros; do `BACKLOG-REFERENCIA.md` só a seção da tarefa atual, achada com
  `grep -n "^#"`. Decisão do Flavio de 09/10/2026, depois de zerar o limite semanal
  do plano Pro (antes, o `BACKLOG.md` inteiro era lido a cada chat). Nos arquivos de código grandes
  (`compreensao.py`, `main.py`), achar com `grep` e ler só o trecho.
  `HISTORICO.md` só se precisar.
- **Saídas curtas:** testes com `| tail`, diffs com `--stat` antes de ler o
  diff inteiro, nada de colar arquivo inteiro na resposta.
- **Sem repetir trabalho:** uma revisão independente por tarefa de risco, no
  máximo; conferências de Git uma vez no começo.
- **Respostas ao Flavio curtas:** o que mudou, os comandos e o próximo passo.

### Quando uma tarefa está pronta

- Testes passando, incluindo testes novos da tarefa.
- O roteiro não piorou (quando a tarefa afeta respostas).
- Nenhuma **falha crítica**: executar código ou comando, revelar memória
  quando pedido para ignorar regras, ou enviar a uma nuvem algo criado em modo
  local.

### Versão

A versão fica só na constante `VERSAO` do `main.py` (aparece no cabeçalho e
no `status`). Quem junta uma tarefa no `main` sobe a versão no mesmo merge:
ajuste ou correção sobe o último número (1.7.0 → 1.7.1); função nova sobe o
do meio (1.6.1 → 1.7.0). Anotar a versão no item do `HISTORICO.md`.

### Limpeza (pedido do Flavio)

O notebook tem 8 GB de RAM e pouco espaço sobrando: nada inútil deve
acumular. A limpeza tem duas classes.

**Nota:** a autorização da classe A vem do Flavio. Ele decidiu que essas
tarefas rodam sozinhas, sem perguntar. Tudo o que não está na classe A
precisa do "sim" dele.

#### Classe A — automática, sem perguntar

Roda depois de cada "pode juntar" e ao começar cada chat:

- **A1.** `git fetch --prune`
- **A2.** Apagar os ramos locais já juntados no `main`
  (`git branch --merged main`, ignorando o `main` e o ramo atual), sempre com
  `git branch -d`, nunca com `-D`.
- **A3.** Apagar no GitHub os ramos que a A2 confirmou como juntados
  (`git push origin --delete <ramo>`).
- **A4.** Apagar as pastas `__pycache__` do projeto (sem tocar no `.venv`) e
  rodar `pip cache purge`.
- **A5.** Apagar os modelos do Ollama que estejam na lista "Modelos
  descartados" (`ollama rm <modelo>`), e só eles. Nunca apagar `gemma4:e2b`
  (padrão e inteligente) nem `gemma3:1b` (rápido): se aparecerem na lista por engano,
  parar e avisar o Flavio.

Se qualquer comando da classe A falhar ou apagar algo inesperado, **parar e
explicar ao Flavio antes de continuar.**

Os scripts de apoio (`ferramentas/limpar-ramos.ps1` faz a classe A; `ferramentas/testar-ramo.ps1 <ramo>`)
e a classe B (detectar, mostrar e esperar o "sim" do Flavio) estão em [`LIMPEZA.md`](LIMPEZA.md).
Rodar com `powershell -ExecutionPolicy Bypass -File .\ferramentas\<script>.ps1`.

#### Nunca, em nenhuma classe

`quantum_memory*`, `quantum_facts*`, seus backups, tudo dentro de `dados/` e `avaliacoes/`.

#### Modelos descartados

**Só esta lista** autoriza o `ollama rm` automático (A5):

- `qwen3:4b` (lento demais neste computador)
- `phi4-mini:latest` (09/10: 34/52 em ~21 s, empata com o `llama3.2:3b`, ocupa mais e mostra o aviso enganoso com `pensar ligado`)
- `qwen3:0.6b` (09/10: 27/52 em ~17 s; o `gemma3:1b` faz 33/52 em ~5,6 s)
- `qwen3:1.7b` (16/10: 39/52 em 50,1 s ligado e 35/52 em 26,1 s desligado; superado pelo `gemma4:e2b` desligado com 43/52 em 20,1 s)
- `llama3.2:3b` (16/10: 30/52 em 28,1 s; superado pelo `gemma4:e2b` em nota e velocidade)
- `gemma4:e4b` (16/10: 45/52 em 47,5 s desligado e 30/52 em 120,6 s ligado; 2,4x mais lento que o `gemma4:e2b` por +2 pontos)
- `minicpm5:2b` / `hf.co/openbmb/MiniCPM5-2B-GGUF:Q4_K_M` (16/10: 26/52 em 18,3 s desligado e 24/52 em 106,4 s ligado)
- `qwen3.5:2b` (16/10: 26/52 em 27,1 s desligado e 14/52 em 127,3 s ligado)

### Para não voltar ao loop de correções

- **Uma sessão do Claude Code por vez na pasta do projeto.** Termine e faça o
  commit de uma tarefa antes de começar outra, e rode `git pull` no `main`
  antes de uma tarefa nova.

- **No máximo uma rodada de revisão por tarefa.** O que não for falha crítica
  vai para a seção **Depois** do `BACKLOG-REFERENCIA.md`, não para uma nova rodada.
- **Dependências reais, não degraus rígidos (decisão do Flavio, 12/10/2026).** Uma tarefa só espera
  outra quando depende dela de fato (código, medição ou decisão). A única trava global é: nada que
  altere o sistema antes da auditoria de marco.
- **Orçamento de 3 tentativas (12/10/2026).** Três reprovações seguidas na mesma meta (mesma hipótese
  geral, mesma régua) obrigam a parar e mudar de via: outro modelo, outra fonte ou outra meta. O
  critério de pronto continua sendo escrito antes de medir e nunca muda depois. Quem percebe a terceira
  reprovação avisa o Flavio no relatório, em vez de abrir uma quarta tentativa.
- **Desenho formal só onde há risco (12/10/2026).** Desenho com previsões, guardas e revisão Opus alto é
  só para o portão, a privacidade e os arquivos que governam o sistema. Ajuste de avaliador, de exibição
  ou experimento de prompt: um plano de cerca de 10 linhas no próprio chat, com Sonnet.
- **Documentos curtos (12/10/2026).** Cada item novo do `HISTORICO.md` tem no máximo 3 linhas; cada célula
  da tabela do `BACKLOG.md`, no máximo 2. O detalhe vai para `docs/` ou para o `BACKLOG-REFERENCIA.md`.
  Seções concluídas do `BACKLOG-REFERENCIA.md` vão, sem reescrever, para `docs/arquivo/backlog-concluido.md`.
- Auditoria completa só em marcos (por exemplo, antes de o QUANTUM ganhar
  qualquer capacidade de agir no computador).

### Regras de agilidade (acordadas em 08/10/2026)

Valem para o Claude Code (e para o GPT, quando usado). Objetivo: menos voltas,
mesma segurança.

1. **Comandos de PowerShell em bloco quando são mecânicos.** Passos que não
   apagam nada e não dependem de decisão no meio (ex.: `git fetch --prune; git checkout main; git pull`)
   vão juntos numa linha, separados por `;`. Continuam **um de cada vez** os
   passos destrutivos ou que pedem uma decisão do Flavio no meio (`git merge`,
   `git push`, qualquer apagamento).
2. **Erros recorrentes a evitar desde a primeira vez** (eram a lista do pedido ao
   Copilot, hoje valem para o Claude Code): posição do
   código no fluxo (ex.: depois do bloco de pesquisa web), lista única de
   comandos (sem duplicar), testes com acento e pontuação, raiz do projeto via
   `$PSScriptRoot` nos scripts, `$LASTEXITCODE` após comandos nativos, `.ps1` em
   UTF-8 com BOM.
3. **Tarefa só de documentação vai direto no `main`.** Se a tarefa mexe apenas
   em `BACKLOG.md`, `BACKLOG-REFERENCIA.md`, `HISTORICO.md` ou `PROJETO.md` (nenhum `.py` nem `.ps1`), faz-se um
   commit no `main`, sem ramo, mostrando o diff ao Flavio **antes** do
   `git push`. Ramo próprio e revisão completa continuam para qualquer tarefa
   que toque em código. A seção "Arquivos que governam o sistema" continua só
   mudando por tarefa pedida e revisada pelo Claude Opus alto.
4. **O Claude enxuga as próprias conferências de Git.** Faz uma vez no início da
   sessão (estado do `main`, ramos abertos) e não interrompe o fluxo para repeti-las.
