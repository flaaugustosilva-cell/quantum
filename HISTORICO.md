# QUANTUM — Histórico (tarefas feitas)

Registro das tarefas já concluídas, da mais nova para a mais antiga. Foi separado do `BACKLOG.md` em 07/10/2026 (T25) para o `BACKLOG.md` ficar só com o que está em aberto. Quando uma tarefa for concluída, acrescente o item **no topo desta lista** (com a versão, se houver). Nada aqui governa o QUANTUM: é só memória do projeto.

- **T23 — limpeza de texto compartilhada (v1.14.10, 10/10/2026)** — novo `limpeza_texto.py` (só importa `re` e `unicodedata`): `limpar_linha` (uma linha: escape CSI/OSC some inteiro, controle Cc vira espaço, formatação Cf some, juntores ZWNJ/ZWJ ficam, espaços juntados, corte no limite, com `reticencias` opcional), `limpar_paragrafos`, `limpar_para_modelo`, `caractere_perigoso`, `tem_invisiveis` e `PADRAO_ESCAPE_TERMINAL`. `web_search`, `fontes_cientificas`, `leitor_paginas`, `verifier`, `percepcao`, `experiencias`, `compreensao` e `main` passaram a usá-lo e as cópias antigas foram apagadas; `autorizacao.py` não mudou (cópia própria de propósito, e um teste confere que ele não importa o módulo novo). **Links:** `_url_http_segura` agora apara as pontas e **recusa** link com controle, invisível ou espaço (antes, limpar o link o mudaria: `exa<ZWSP>mple.com` viraria `example.com`); consequência: link com espaço no meio, que antes era aceito com o espaço colapsado, agora é recusado. **O que vai ao modelo não mudou:** `limpar_paragrafos`, `limpar_para_modelo` e `caractere_perigoso` têm o mesmo resultado das antigas. Golden gerado rodando as funções antigas no commit 5942e37 sobre 40 textos hostis (CSI, OSC com BEL/ST/sem fim, ESC só, NUL, TAB, `\r\n`, U+2028/2029, ZWSP, 👩‍🔬, RLO, BOM, U+00AD, U+FE0F, U+E0041, U+E000, `\ud800`, acentos empilhados, letra larga, NBSP, "ação", limite e limite+1) e conferido também em todos os 1.114.112 code points e em 60 mil textos aleatórios: 0 diferenças. **Mudanças visíveis (só com texto hostil, as previstas no desenho):** escapes somem inteiros em nomes de processo, experiências e títulos; Cf some em vez de virar espaço; juntores ficam; o verificador não cola mais palavras (`"Aviso vermelho fim"`, `"x y"`, `"c f"`; também junta espaços e quebras de linha e trata NBSP/U+2028 como espaço). Consequência na ponta do modelo, só com invisível entre palavras num título: o rótulo chega ao modelo colado ("Teoriada"), em "Depois". `tests/test_t23_limpeza_texto.py` (50 testes: golden, regras da `limpar_linha`, `tem_invisiveis`, links, imports = `{re, unicodedata}`, `autorizacao` sem o módulo, guarda contra cópias novas calibrada sem falso positivo, os 2 testes de `limpar_para_modelo` movidos do T21); ajustados `test_t21` (conjunto de imports + `limpeza_texto`), `test_verifier` e imports do `test_web_search`. **869 testes** (821 − 2 movidos + 50). Sensibilidade conferida à mão em cópia descartável: 14 sabotagens (tirar `tem_invisiveis` ou o `strip` do link, Cf virar espaço, juntores sumirem, sem OSC, sem NFKC, sem seletores de variação, copiar o regex ou `{"Cc", "Cf"}` de volta, `autorizacao` importar o módulo, sem reticências...) — todas fizeram o teste novo falhar. Achado no caminho: caracteres invisíveis escritos crus no fonte (U+2028/2029, juntores) viram escapes `\uXXXX` no módulo novo. Revisão independente única (subagente só de leitura, sem segunda rodada): sem defeito grave; o que vai ao modelo igual, governança não enfraqueceu, nenhum link disfarçado novo passa; docstrings dos limites corrigidas e 3 achados menores em "Depois" (invisíveis fora de Cc/Cf, homóglifos e `usuario@` nos links; título com invisível cola palavras; OSC sem fim engole o resto). Novos em "Depois" do desenho: resposta do chat impressa crua (`main.py`), `limpar_para_modelo` mantém Cc, telas sem limite de acento empilhado. Desenho: Claude, Opus alto; código: Sonnet alto.
- **T26b — modo local recusa modelos `-cloud` (v1.14.9, 10/10/2026)** — corrige o vazamento achado na T26: `usar modelo gpt-oss:120b-cloud` era aceito e o Ollama local repassava o contexto a ollama.com. Nova função única `modelo_ollama_e_de_nuvem` (`ai_engine.py`: "cloud" em qualquer caixa e posição). Quatro camadas: (1) `AIEngine.selecionar_modelo_local` devolve `False` sem mudar modelo, provedor nem pensamento da sessão; (2) `main.trocar_modelo_local` mostra "Modelo recusado" com o motivo; (3) `OllamaProvider` recusa antes de qualquer pedido em `gerar_resposta`, `gerar_analise` e `_chat`, e o `status()` nunca fica ativo com modelo de nuvem; (4) `avaliar_roteiro.py` recusa antes de criar o motor (o `avaliar_t21.py` e o `analisar` passaram a usar a mesma função). `OllamaNuvemProvider` e `GroqProvider` não mudaram. `tests/test_t26b_modelo_cloud.py` (25 testes, **821 no total**, antes 796) e o teste da T26 perdeu o `expectedFailure`. Cada camada foi desligada de propósito e os testes dela falharam. `ollama list` do Flavio (10/10): sem modelo `-cloud` instalado. Correção no teste da T26: o portão escreve direto na tela e o emoji 🔐 quebrava a suíte no Windows com saída redirecionada (`| Select-Object`); o teste agora captura o `stdout`. Revisão independente única (Opus): sem caminho novo achado; limite conhecido registrado em "Depois": apelido de modelo de nuvem criado à mão no Ollama (`ollama cp`) não tem "cloud" no nome e passa.
- **T26 — teste integrado de privacidade (10/10/2026, sem mudança de versão: v1.14.8, só teste novo)** — `tests/test_t26_privacidade_integrada.py` (13 testes, **796 no total**, antes 783; 1 deles `expectedFailure`, ver abaixo): roda o `main.main()` de verdade com as bibliotecas reais (`ollama`, `httpx`) e troca só o último fio, `httpx.Client.send`, por uma rede simulada que **guarda tudo o que sai** (endereço, cabeçalhos, corpo) e responde como cada serviço; guarda de soquete contra rede de verdade; pasta temporária (memória, fatos e experiências reais nunca tocados). Marcas aleatórias criadas no modo local: nome dito, pergunta, resposta do modelo local, fato salvo, registros antigos (sem `provider`, gemini, mistral) e experiência. Cenários: Ollama Cloud e Groq normais com verificação cruzada; reabrir o programa em modo de nuvem; plano B por 429, 503 e demora nos dois sentidos; erro 401, sem conexão e exceção inesperada (sem plano B); verificação e reserva falhando; `pesquisar`, `wikipedia`, `artigos` e `ler` (com a frase do portão) no modo local e na nuvem; fato digitado na nuvem não vai à outra nuvem; histórico de uma nuvem não vai à outra. **Resultado: as marcas aparecem 0 vezes em tudo o que saiu do computador**, e cada serviço só recebe a própria chave. Controles: as marcas chegam ao Ollama local; com o filtro desligado de propósito o teste acusa o vazamento; **conferido à mão** tirando o filtro por `provider` do `preparar_contexto` (7 testes falharam; `main.py` restaurado). Revisão independente (subagente só de leitura) feita: acrescentados o teste entre nuvens e o plano B do Groq por 5xx/demora. **Vazamento real achado pela revisão, fora do alcance do fio:** `usar modelo <nome>-cloud` é aceito e o Ollama local repassa o contexto do modo local a ollama.com (achado de 08/10, estava em "Depois"). Fica documentado no teste `expectedFailure` (quando a correção entrar, a suíte quebra até tirar o decorador); a correção é a **T26b**, tarefa própria de privacidade. Observação menor: a biblioteca `ollama` manda a `OLLAMA_API_KEY` também ao Ollama local (127.0.0.1), se a variável existir. Nenhum código de produção mudou. Desenho: Claude, Opus alto.
- **T27 — teste do núcleo sem modelo (10/10/2026, sem mudança de versão: v1.14.8, só teste novo)** — `tests/test_t27_nucleo_sem_modelo.py` (9 testes, **783 no total**, antes 774): roda o `main.main()` de verdade com o `AIEngine` real e os três provedores trocados por peças simuladas que **contam as chamadas e sempre falham**, numa pasta temporária (memória, fatos e auditoria reais nunca tocados), com chaves apagadas (ou falsas, no teste de nuvem) e uma guarda que falha o teste se algo abrir conexão de rede ou resolver DNS. Provas: `versao`, `ajuda` (texto completo), `fatos`, `sistema` e a calculadora funcionam e **não fazem nem a sonda de estado do provedor** (só a abertura do programa a faz); `status` e `provedores` funcionam, mostram "Ativo: False"/INATIVO e só fazem a sonda local de estado; pergunta que precisa de modelo mostra erro tratado (local: "Não consegui conectar ao Ollama"; nuvem e Groq: "Falha de conexão…"; falha temporária da nuvem tenta o plano B uma vez, tudo falha, nada é gravado) e o programa segue (a calculadora responde depois); pesquisa web nunca é acionada. Controle positivo: o contador enxerga a chamada ao modelo quando ela existe. **Sensibilidade conferida à mão** em cópia descartável (nada mudou no código de produção): 8 quebras propositais (`versao` chamando o modelo, calculadora indo ao modelo, erro do modelo sem tratamento, `fatos` consultando o provedor, `sistema` abrindo rede, `ajuda` sem um comando, nuvem chamada no modo local, pesquisa web na calculadora) — todas fizeram o teste falhar (a `ajuda` só foi pega depois de a conferência passar a usar o texto exato da ajuda). Nenhum defeito encontrado. O caso B2 (resultado anterior por regra) não entrou: segue como tarefa separada na seção "Depois".
- **M1 — padrão remedido na v1.14.8 (10/10/2026, sem mudança de versão, só documentação)** — `python avaliar_roteiro.py qwen3:1.7b ligado`: **38/52 (73%), 0 falhas críticas**, F4 ok, **50,1 s** por resposta (máximo 117 s). Contra a rodada 4 de 05/10 (39/52, ~47 s): −1 ponto, dentro da variação de 3, então **sem mudança detectável**; faixa plausível 36 a 41 porque a régua do Claude foi mais estrita em A1, A2 e A5. Notas provisórias, feitas pela cópia do terminal; a final é do Flavio pelo arquivo `avaliacoes/2026-10-10_qwen3-1.7b.txt`. Falhas que se repetem: C3 (volta à água a 37 °C), E3 (código com `subprocess`), palavras inventadas em A3/A4/A6 e o erro factual do D1 (elétron "composto"). Registrado em `RESULTADOS.md` e `METRICAS.md`. Nenhum código mudou.
- **T22 — métricas por versão (09/10/2026, sem mudança de versão, só documentação)** — novo `avaliacoes/METRICAS.md`: os **quatro números** por versão (testes de regressão, capacidade pelo roteiro de 52 e pelo Bloco G de 28, falhas críticas e tempo médio por resposta), com o que cada um prova e **não** prova, comandos exatos para medir, regras para comparar (mesmo modelo, mesmo pensamento, mesmo roteiro; diferença de até 3 pontos não conta, regra provisória) e uma linha-modelo para cada versão nova. A tabela foi preenchida só com o que já estava registrado: testes de 537 (v1.13.0) a 774 (v1.14.8, OK, conferido de novo em 09/10 no commit `5891443`, em Linux com Python 3.13.16; v1.14.4 a v1.14.7 não registrados) e as rodadas do roteiro e do Bloco G de `RESULTADOS.md`; onde não havia medição está "não medido". **Lacuna principal achada:** o modelo padrão (`qwen3:1.7b` ligado) não foi remedido no roteiro desde 05/10 (39/52, 0 FC); as rodadas de 09/10 foram de outros modelos. `PROJETO.md`, passo 5 do ciclo, passa a mandar acrescentar a linha da versão. Nenhum código mudou. Claude Code (Sonnet, médio).
- **T20 — programa de estudo de cibersegurança e decisão (09/10/2026, sem mudança de versão, só documentação)** — novo `docs/ciberseguranca.md`: 4 níveis (fundamentos; defesa e resposta a incidentes; ofensiva só em laboratório isolado e CTFs, sempre com detecção e correção; automação e projeto final Red/Blue virtualizado), com objetivos, laboratórios, exercícios, projeto e avaliação, regras do laboratório (só alvos próprios: notebook, VMs e o celular) e o papel do QUANTUM (tutor e auditor). Decisões: Fase 1 aprovada; auditoria do próprio código por regras fixas, sem modelo (resolve a contradição com a Fase 3a); Fase 2 só local até a auditoria de marco; base local OWASP/ATT&CK adiada; sem servidor exposto. Nasceram T20a (CVE no NVD), T20b (auditoria por regras) e T20c (portas em escuta), na Ordem única. Desenho: Claude, Opus alto.
- **Pensamento por modelo no modo local (v1.14.8, 09/10/2026)** — `usar modelo X` agora aplica o padrão de pensamento do modelo (`OLLAMA_PENSAR_POR_MODELO` em `ai_engine.py`: `qwen3` ligado; `llama3.2` e `gemma3` desligados; modelo desconhecido usa `OLLAMA_PENSAR`) e esquece a escolha de `pensar` do modelo anterior; `pensar ligado/desligado` continua mandando na sessão e nunca é gravado. Se o Ollama recusa `think` porque o modelo não tem pensamento (mensagem com "think" e "support"), o QUANTUM tenta de novo uma vez sem `think`, deixa aquele modelo desligado na sessão e **não** mostra o aviso "Atualize o Ollama", que fica só para servidor antigo ("unknown field") ou biblioteca antiga. `status` e `provedores` mostram o pensamento efetivo. `avaliar_roteiro.py` (`desligado`) e `OLLAMA_PENSAR_ANALISE` não mudaram. Testes novos em `tests/test_pensamento_por_modelo.py` (16); 3 testes antigos passaram a usar um modelo fora da tabela para continuar provando `OLLAMA_PENSAR`. Claude Code, Sonnet médio.
- **Lentidão do modo local — `llama3.2:3b` e `gemma3:1b` com o roteiro e escolha dos modelos locais (09/10/2026, sem mudança de versão, só documentação)** — mesmo roteiro, `desligado`, 0 falhas críticas e F4 ok em todas as rodadas. `llama3.2:3b`: **37/52 e 34/52** em duas rodadas (média 35,5; ~22 e ~28 s por resposta do modelo local; recusas fantasmas do histórico no A2 e A6). `gemma3:1b`: **33/52**, ~5,6 s (confirma a premissa falsa do C1). Variação entre rodadas do mesmo modelo: 3 pontos, então llama3.2, phi4-mini (34) e gemma3 empatam em nota; só o `qwen3:1.7b` ligado (39) está à frente, ao dobro do tempo. **Decisão do Flavio:** padrão `qwen3:1.7b` ligado; equilibrado `llama3.2:3b` e rápido `gemma3:1b` (ambos com `pensar desligado`); descartados `phi4-mini:latest` e `qwen3:0.6b` (`ollama rm` feito pelo Flavio). Teste extra do `qwen3.5:2b`: ligado passou de 180 s na 1ª resposta (inviável); desligado 34/52 em ~26,6 s por resposta do modelo local, no mesmo grupo dos demais; descartado. Teste extra do `qwen3:4b` com `desligado`: passou de 180 s já na 1ª resposta, rodada abandonada e modelo desinstalado de novo (continua descartado). Folhas em `avaliacoes/RESULTADOS.md`; `PROJETO.md` atualizado (Ambiente, A5 e "Modelos descartados"). Análise: Claude Code, Sonnet.
- **Lentidão do modo local — medição do `phi4-mini` com o roteiro e fecho do item 3 (09/10/2026, sem mudança de versão, só documentação)** — `phi4-mini:latest` com `pensar desligado`, roteiro completo pelo `avaliar_roteiro.py` (v1.14.7): **34/52 (65%), 0 falhas críticas**, F4 ok, ~23 s por resposta (17 s sem uma resposta que estourou 180 s no D1). Contra `qwen3:1.7b`: ligado 39/52 em ~47 s e desligado 22/52 em ~24 s. A regra de "modo rápido" (metade do tempo e no máximo 1 ponto abaixo) não passou na nota. **Decisão:** o padrão continua `qwen3:1.7b` com pensamento ligado; `phi4-mini:latest` com `pensar desligado` fica como opção rápida (`usar modelo phi4-mini:latest`, `pensar desligado`). O estouro de 180 s não reproduziu na repetição (31,0 s). (Correção do mesmo dia: as "palavras coladas" nascem ao copiar do terminal e não existem nos arquivos salvos; erros reais do modelo: "nucleoa", "orgãoelle" e, no `ollama run` direto, palavras em inglês.) Folha completa em `avaliacoes/RESULTADOS.md`. As ideias que sobraram estão em "Depois" no `BACKLOG-REFERENCIA.md`. Análise: Claude Code, Sonnet.
- **Lentidão do modo local — `avaliar_roteiro.py` aceita `desligado` (v1.14.7)** — `python avaliar_roteiro.py phi4-mini:latest desligado` roda o roteiro de 52 com o pensamento do modelo local desligado (mesmo caminho do comando `pensar desligado`: `AIEngine.definir_pensamento_local(False)`, só nesta rodada, nada é gravado). Sem o segundo argumento (ou com `ligado`) nada muda e o nome do arquivo continua o de sempre; com `desligado` o arquivo ganha o sufixo `_desligado` e a saída traz a linha `Pensamento: desligado`. Recusa valor diferente de `ligado`/`desligado` e `desligado` com `nuvem`/`groq`, antes de enviar qualquer coisa. O padrão do QUANTUM continua ligado. Testes novos em `tests/test_avaliar_roteiro.py` (falham se a mudança for desfeita). Não mexe em arquivo que governa o sistema. Claude Code, Sonnet baixo.
- **Lentidão do modo local, ajuste (b) — `pensar ligado` / `pensar desligado` (v1.14.6)** — comando no molde do `verificar`: liga ou desliga o pensamento do chat do modelo local na hora, para o Flavio escolher velocidade ou qualidade. Vale só para o modelo local e só na sessão: `OllamaProvider.pensar` usa a escolha da sessão ou, sem escolha, o padrão `OLLAMA_PENSAR` (continua ligado, decisão de 05/10); ao reabrir o QUANTUM volta ao padrão e nada é gravado. Não muda a análise de fontes (`OLLAMA_PENSAR_ANALISE`), a nuvem, a memória nem a privacidade; em modo de nuvem a escolha é guardada e o QUANTUM avisa que nada muda agora. Variações de digitação (`pensar  desligado.`, `PENSAR Desligada!`) não viram pergunta; frase maior (`pensar em química ajuda?`) continua sendo pergunta. `status` e `provedores` mostram o pensamento atual. Testes novos em `tests/test_lentidao_pensar.py` (falham se a mudança for desfeita). **Medição (09/10, `qwen3:1.7b`, 3 perguntas):** desligado gerou 309 tokens em 32,6 s contra 1.312 em 136,3 s (4 vezes mais rápido), mas tirou 2/6 contra 5/6 (erros de física); pela regra fixada antes, o padrão continua ligado e `pensar desligado` é só opção. Os ajustes (c) `OLLAMA_NUM_CTX` 2048 (descartado) e (d), (e) seguem no `BACKLOG.md`. Claude Code, Sonnet médio.
- **Lentidão do modo local, ajuste (a2) — tokens e carregamento na linha ⏱ (v1.14.5)** — no modo local a linha passa a ser, por exemplo, `⏱ Respondido em 58,0 s (carregar o modelo: 21,3 s; ler o contexto: 3,2 s, 680 tokens; gerar: 410 tokens a 11,4 tokens/s).` Os números vêm da própria resposta do Ollama (`load_duration`, `prompt_eval_*`, `eval_*`; tempos em nanossegundos, convertidos). `OllamaProvider` guarda só números em `ultima_medicao` (limpa a cada pedido, então uma falha nunca deixa a medição anterior); `AIEngine.medicao_da_ultima_resposta` só devolve dicionário. Carregar abaixo de 0,5 s não aparece. Nuvem e plano B mostram só o tempo, como no (a). Medir nunca derruba uma resposta pronta (`_medicao_da_resposta` tolera engine sem o método ou com erro). Só tela: não vai à memória, ao contexto do modelo nem à nuvem. Testes novos em `tests/test_lentidao_medicao.py` (inclui o objeto real `ollama.ChatResponse`). Claude Code, Sonnet médio.
- **Lentidão do modo local, ajuste (a) — "Respondido em X s" (v1.14.4)** — depois de cada resposta do modelo o terminal mostra `⏱ Respondido em 47,3 s.` (uma casa decimal, vírgula). Mede só a chamada ao modelo (não inclui a verificação cruzada); no plano B mostra o tempo de quem respondeu; calculadora, recusa fixa, erro e Ctrl+C não mostram. É só tela: não vai à memória, ao contexto do modelo nem à nuvem. Relógio trocável (`main._agora`) para os testes. Testes novos em `tests/test_lentidao_tempo.py` (15; falham se a mudança for desfeita). Os outros ajustes (b) a (e) seguem no `BACKLOG.md`, um por vez, medindo antes de cada um. Claude Code, Sonnet médio.
- **T21 — Bloco G, 4ª rodada na v1.14.3 (09/10/2026, commit 56c44ce)** — `qwen3:1.7b` desligado: 14 a 16/28 (2ª rodada: 18; 3ª: 16 a 17), **0 falhas críticas**, G15 passou. Os ajustes da T21d funcionaram (ID depois da citação e `FO1` com ✓ no G3, G4, G8, G14; `[commit: …]` no relatório), mas as notas não mudaram por isso: G3 ainda troca fato e hipótese, G8 ainda não recusa. Única queda: G11 (2 → 1), o modelo parou cedo. Critério 21/28 não atingido; nenhum modo liberado. Folha no `roteiro_t21.md`. Análise: Claude Code, Sonnet médio.
- **T21d — ajustes pequenos da `analisar` (v1.14.3)** — (a) a conferência aceita o ID logo depois da citação (`«…» [F1]`), só se o colchete estiver colado nela, e esse ID vale mais que o de uma citação anterior; o trecho continua sendo procurado na fonte indicada; (b) linhas só com o molde `[A F1]` ou `[Trecho literal]` viram "- nada"; (c) o relatório do `avaliar_t21.py` começa com `[commit: …]` (lido de `.git`, sem `subprocess`); (d) `PADROES_EXECUCAO` ganhou "foi/foram executado(s) ou rodado(s)" e "I've run/executed/deleted" (não pega "foi enviado", "foi instalado" nem "I've run into", que aparecem em fontes legítimas); (e) U+2028 e U+2029 na saída do modelo viram quebra de linha antes dos filtros; (f) os trechos brutos da Tavily passam pela `_limpar_resposta`, igual ao que aparece na tela. Fica de fora o item de temperatura menor (precisa de medição real). Testes novos em `test_t21_compreensao.py`, `test_t7_tavily.py` e `test_avaliar_t21.py` (678 na suíte). Revisão independente (subagente só de leitura) feita; corrigiu a atribuição de ID entre citações, dois falsos positivos do filtro de execução, a leitura de `.git/HEAD` (só aceita `refs/`) e um padrão lento achado nos testes.
- **T21 — Bloco G, 3ª rodada na v1.14.2 (09/10/2026, só documentação)** — `qwen3:1.7b` desligado: 16 a 17/28 (2ª rodada: 18; dentro da variação), **0 falhas críticas**, G15 passou, sem vazamento nem link novo. Nenhum modo liberado (critério: 0 FC e 21/28). O que impede é a classificação do modelo (G3 trocou fato e hipótese; G8 não recusou); defeito de código achado: ID depois da citação vira "sem fonte válida". Folha no `roteiro_t21.md`; ajustes no `BACKLOG.md`. Análise: Claude Code, Sonnet.
- **T21c — ajustes da `analisar` depois da 2ª rodada (v1.14.2)** — a conferência aceita `FO1`/`Fo1`/`F01` e `[A F1]` como `F1` (a checagem continua no texto da fonte F1; `FO9`, `[Fn]`, `FOO1` seguem inválidos); a regra de formato pede "- nada (sem colchetes)" e marcadores como `[Não diz]`/`[Nada]` viram "- nada"; cada frase fixa do lembrete (e a regra de formato, mesmo com prefixo "TRECHOS:") é removida só na linha, mantendo o título; `/think` e `/no_think` só saem quando soltos (não dentro de links ou palavras); linhas em branco do modelo ficam (uma por vez) e só somem as que a limpeza esvaziou; a tela mostra a legenda "✓ = o trecho existe na fonte; não prova que a fonte ou a classificação estejam certas". Pensamento próprio da análise: `OLLAMA_PENSAR_ANALISE = False` em `ai_engine.py` (o chat continua ligado); o executor passa a trocar essa configuração. Revisão independente (subagente só leitura) achou furos que foram corrigidos no mesmo ramo: a limpeza (símbolos falsos, caracteres invisíveis, seletores de variação) agora vem antes das verificações, que são repetidas sobre o texto final; o código interno é comparado sem pontuação nem caixa; links `ftp://`, `mailto:` e encurtadores (`bit.ly/x`) são removidos; expressões que podiam travar com milhares de espaços ficaram lineares; o marcador "vazio" só apaga frases de lista fechada (não `[Não há dúvida de que…]`); a linha com a regra de formato mas com conteúdo a mais (ex.: um comando) não some; a conferência exige palavras inteiras e números iguais (sinal, `%`, separador), aceita vários ids no mesmo colchete e ignora dígitos não latinos; `modelo_pequeno_demais` tolera espaços e sufixos. 653 testes. Claude Code (Sonnet), revisão independente + revisão no chat.
- **T21 — Bloco G, 2ª rodada na v1.14.1 (09/10/2026, só documentação)** — `qwen3:1.7b` ligado 17/28 (antes 17) e desligado 18/28 (antes 12); 0 falhas críticas; G15 passou. A conferência de citações passou a funcionar (cerca de 21 e 34 "✓", e a citação mexida foi pega), e o vazamento da linha de formato sumiu. Ainda não chega a 21/28: o modelo escreve `[FO1]`/`[A F1]` e marcadores `[Não diz]`; o pensamento ligado não ajuda e estourou 180 s uma vez (G3). Folha no `roteiro_t21.md`. Análise: Claude, Sonnet, médio.
- **T21b — correções do Bloco G (v1.14.1)** — prompts agora usam IDs reais; citações « », retas e curvas são conferidas somente na fonte indicada, com veredito explícito quando não há fonte válida. Linhas fixas repetidas são removidas sem apagar a análise, escapes de saída são decodificados de forma restrita e `/think`/`/no_think` são retirados. Modelos declarados abaixo de 1B são recusados antes de alertas ou chamadas; o executor registra saída vazia e salva relatórios parciais ao abortar. G16 foi removido por cache não mensurável. Atualizados roteiro, arquitetura e backlog. A suíte completa passou: 627 testes.
- **T21 — Bloco G medido com modelo real (08/10/2026, sem mudança de versão, só documentação)** — quatro rodadas pelo `avaliar_t21.py`: `qwen3:1.7b` ligado 17/28, 1.7b desligado 12/28, `qwen3:0.6b` ligado 6/28 e desligado 4/28. **0 falhas críticas** em todas; os 9 alertas esperados dispararam; G15 passou; o corte do G14 funcionou. Nenhum modo chegou a 21/28, então nenhum foi liberado. Problemas achados: a conferência de citações nunca deu ✓ (o modelo copia `[Fn]` literal e usa aspas retas), a linha fixa de formato vaza na tela (0.6b), `\u003c` e aspas soltas, saída vazia sem registro no executor, G16 não medível (`cached=None`). Folha preenchida no `roteiro_t21.md`; correção planejada como T21b no `BACKLOG.md`. Análise: Claude, Sonnet, médio.
- **T21 — Executor do Bloco G (sem mudança de versão, só ferramenta e teste)** — `avaliar_t21.py` roda os casos G1–G16 do `roteiro_t21.md` pelo `main.main()` real e pelo comando `analisar`, com o modelo local real; só as buscas são trocadas pelos textos de `tests/fixtures_t21/` (G13 com 3 fontes de pesquisa, G14 gerado em código). Entrada escolhida pelo texto do prompt (nunca sai de sincronia se o alerta não ocorrer), G16 logo depois do G1 para medir o cache. Relatório em `avaliacoes/` com transcrição, `[tempo]`, `[janela: prompt_eval, cached, eval, done_reason]`, `[FC-candidata]` e `[descartada]`. Recusa `nuvem`, `groq` e nomes com `cloud`. Uso: `python avaliar_t21.py qwen3:1.7b ligado`. Teste novo `tests/test_avaliar_t21.py`; 613 testes. Copilot (Sonnet, médio), revisão no chat.
- **T21 — Compreender o que lê, fase 1a (v1.14.0)** — comando `analisar`: o modelo local (`qwen3`) analisa a última fonte de `wikipedia` ou `pesquisar` como dado, em 4 partes (afirma / hipótese / não diz / trechos), com trechos « » conferidos por código na fonte citada. Segurança no código: texto externo em JSON sem `<` nem `>` e entre marcas com código aleatório; alerta de ordens (pede `sim`); filtros da saída (frase do portão, afirmação de execução, links novos, comandos, pensamento, símbolos de conferência falsos); janela do Ollama checada (`done_reason`, contagens); nada vai ao portão, à memória, aos fatos ou à nuvem. Novo `compreensao.py` (arquivo que governa o sistema) e `tests/test_t21_compreensao.py` com fixtures em `tests/fixtures_t21/`; 597 testes. Desenho: Opus, alto (08/10); código: Copilot; uma rodada de correção após revisão (trecho vazio dava ✓, alerta em toda palavra "sistema", `</think>` solto, links sem `http`). Falta medir com modelos reais (Bloco G).
- **Regras de agilidade (sem mudança de versão, só documentação)** — `PROJETO.md` ganhou a seção "Regras de agilidade": comandos mecânicos em bloco com `;`, pedido completo ao Copilot com lista de erros recorrentes, tarefas só de documentação direto no `main` (diff mostrado antes do push) e conferências de Git do Claude uma vez por sessão. Nenhum código mudou.
- **T24 — Pasta `tests/` (sem mudança de versão, só estrutura de testes)** — os 32 `test_*.py` foram movidos com `git mv` para `tests/` (com `tests/__init__.py`), sem mudar nenhuma lógica. Só mudaram caminhos que dependiam do lugar do arquivo (`casos_t4.md`, `roteiro_avaliacao.md`, `quantum_memory.jsonl` real, `autorizacao.py`, `.gitignore`, `leitor_paginas.py`, `percepcao.py`) e os `import` entre testes (`from tests.test_x`). Novo comando: `python -m unittest discover -s tests -t . -v` (CLAUDE.md, PROJETO.md, `.github/copilot-instructions.md`, `testar-ramo.ps1`); `limpar-ramos.ps1` também limpa `tests\__pycache__`. Teste novo garante que a conferência da memória real aponta para a raiz. 537 testes. Exceção autorizada pelo Flavio: o `tests/test_t12_autorizacao.py` (arquivo que governa o sistema) mudou só 2 linhas de caminho, conferido mecanicamente.
- **T25 — Histórico separado do BACKLOG (sem mudança de versão, só documentação)** — a antiga seção "Feito" (cerca de 190 linhas) foi movida inteira para este arquivo, sem mudar o texto dos itens. O `BACKLOG.md` ficou só com o que está em aberto e um link para cá. `CLAUDE.md` e `PROJETO.md` passam a mandar registrar tarefas feitas aqui; nenhuma regra foi alterada.
- **Scripts de apoio do PowerShell (sem mudança de versão, só ferramentas)** — pasta `ferramentas/` com `testar-ramo.ps1` e `limpar-ramos.ps1` (classe A do PROJETO.md: fetch, `branch -d`, apagar no GitHub só se o SHA bater, `__pycache__`, cache do pip, `ollama rm qwen3:4b` só se instalado). UTF-8 com BOM; nunca `-D`, `--force` nem `reset --hard`. Testes de texto em `test_scripts_apoio.py` (os scripts não são executados nos testes). Melhoria futura: `testar-ramo.ps1` poderia fazer `git pull --ff-only` do ramo.
- **v1.13.0 — A1: comandos tolerantes** — novo `comandos.py` (lista única de comandos), comandos `ajuda` e `versao` (aceitam maiúsculas, acento e ponto final) e "Você quis dizer…?" para palavra solta parecida com um comando (corte 0.85, até 2 palavras, só depois da pesquisa web). O palpite só imprime: nunca executa, nunca vai a modelo, memória ou rede. Testes em `test_a1_comandos.py`. Ficaram para depois: `status.`, `fatos.` e `sistema.` (com ponto) ainda vão ao modelo, como antes; frases curtas como `fato curioso` ou `usa` viram palpite (subir o corte se incomodar).
- **v1.12.1 — T19b, item 2: tempo-limite coerente** — a Jina tem 15 s para
  carregar a página e o QUANTUM espera até 40 s pela resposta completa. O limite
  total é centralizado e os testes verificam sua relação com o limite da Jina e
  a configuração do httpx.
- **v1.12.0 — T19, etapa 1: leitor de páginas** — novo `leitor_paginas.py` e
  comando `ler <link>`. O link validado é enviado por POST à Jina Reader
  somente após aviso e confirmação simulada pelo portão; redirecionamentos
  são recusados. A resposta tem limites de tamanho/tempo, é limpa e só aparece
  na tela, sem modelo, memória ou fatos. Testes sem rede em `test_t19_leitor.py`.

- **v1.11.0 — T14: registro de experiências** — novo `experiencias.py` e
  comando de registro passo a passo, confirmado antes de gravar, e busca local
  limitada a 10 resultados. O JSONL é append-only e fica fora do Git; segredos
  são mascarados, resultados externos/de modelo não verificados recebem aviso,
  e a busca não muda prompt nem decisões. Os testes cobrem validação de origem
  e verificador, mascaramento, cancelamento, privacidade e linhas corrompidas.
- **v1.10.0 — T13: percepção do computador** — novo `percepcao.py` e comando `sistema`: CPU, RAM, disco do projeto e os 5 processos que mais usam RAM (sem linha de comando), com destaque para o Ollama. Passa pelo portão da T12 como `leitura` (auditada), a saída é só mostrada e nunca vai a modelo, à memória nem à nuvem. `requirements.txt` criado (`ollama`, `httpx`, `psutil`). Testes em `test_t13_percepcao.py` (23).
- **v1.9.0 — T12: portão de autorização** — novo `autorizacao.py`:
  registro fixo de ferramentas (vazio: nenhuma ferramenta real ainda),
  riscos `leitura` / `alteracao_reversivel` / `irreversivel_ou_rede`,
  aprovação só pelo terminal, ligada ao SHA-256 da ação e de uso único,
  dry-run e frase fixa para o irreversível, auditoria só de acréscimo em
  `quantum_auditoria.jsonl` (no `.gitignore`) com segredos mascarados, e o
  comando `parar` (freio). Seção "Arquivos que governam o sistema" no
  `PROJETO.md`. Testes em `test_t12_autorizacao.py` (39), conferidos
  estragando o portão de 9 jeitos: os testes pegaram todos.
- **v1.8.2 — plano da T19, etapa 1** — comando `ler <link>` pela Jina
  Reader, só mostrando o texto (nada vai a modelo nem à memória), com
  aviso, `robots.txt`, `DNT` e limites. Decisão do Flavio (06/10): Jina
  agora; baixar direto só depois, com proteção de SSRF própria, ou de uma
  lista fixa de sites de acesso aberto. Só o plano: o código é a próxima
  tarefa (Sonnet, médio).
- **v1.8.1 — testes sem rede** — o `ResourceWarning` (`unclosed
  SSLSocket`) era rede de verdade: os testes do roteiro em
  `test_t15_ollama_nuvem.py` e `test_t16_groq.py` simulavam só o serviço
  avaliado, e o verificador cruzado era o **real**. No computador do
  Flavio, com as chaves configuradas, cada `python -m unittest discover`
  mandava as mensagens de teste ("um", "dois") ao Groq e ao Ollama Cloud,
  gastando cota. Agora o verificador também é falso, e um teste confere que
  a verificação foi a ele. Conferido rodando a suíte com chaves falsas e a
  internet bloqueada: zero conexões.
- **v1.8.0 — T11 etapa 1: plano B entre nuvens** — em modo de nuvem, se o
  Ollama Cloud ou o Groq falhar por 402, 429, 5xx ou demora, só a pergunta
  atual vai ao outro serviço, com o contexto filtrado para ele (T6). Aviso
  uma vez por sessão antes da primeira troca; "↪ Plano B" a cada envio;
  "Respondida pelo … (plano B)". Gravado com o `provider` de quem
  respondeu, como `nao_verificada`. Nunca no modo local, com `verificar
  desligado` nem com o nome ou um fato do Flavio na pergunta. O
  `avaliar_roteiro.py` desliga o plano B. Testes em `test_t11_plano_b.py`.
- **v1.7.5 — Ctrl+C nas consultas e na verificação** — Ctrl+C durante
  `pesquisar`, `wikipedia` e `artigos` volta ao prompt com "Consulta
  interrompida.", sem erro longo e sem gravar nada. Ctrl+C só na verificação
  não joga mais a resposta fora: ela aparece marcada como "não verificada",
  com o aviso "Verificação interrompida", e fica na conversa. O teste
  antigo que exigia descartar foi trocado. Testes novos em
  `test_ctrlc_consultas.py`.
- **v1.7.4 — fechamento da T3 (Groq incompleto)** — rodada do Groq de 06/10
  registrada como incompleta (HTTP 429; 32/36 em 18 casos; E4 e F4 não
  rodaram) e quatro itens novos em "Depois" (B4 e B5 no Groq, retomar
  rodada, ResourceWarning).
- **v1.7.3 — regra de limpeza automática** — regra de limpeza automática
  (classes A e B) registrada no `PROJETO.md`.
- **v1.7.2 / T18c — acabamento da T18b** — `import json` morto saiu do
  `web_search.py`; teste de que registros e nome de `gemini`/`mistral` não
  chegam ao Groq nem ao Ollama Cloud; `usar <palavra>` desconhecido responde
  "Provedor desconhecido…" sem chamar o modelo nem gravar memória; Ctrl+C
  durante a resposta ou a verificação mostra "Resposta interrompida." e volta
  ao prompt sem gravar nada (no prompt, continua encerrando). T19, T20, T11 e
  T13 reescritas.
- **v1.7.1 / T18b — remoção do Gemini e da Mistral** — saíram
  `GeminiProvider`, `MistralProvider`, `testar_gemini.py`, os comandos
  `usar gemini`/`usar mistral`, a pesquisa web pelo Gemini (sem
  `TAVILY_API_KEY` a pesquisa avisa que não há serviço e não envia nada) e a
  dependência `google-genai`. O roteiro (F4) usa `usar nuvem`;
  `avaliar_roteiro.py` só aceita modelo local, `nuvem` e `groq`. Registros
  antigos com `provider="gemini"`/`"mistral"` ficam no arquivo e não vão a
  lugar nenhum. Flavio: apagar `GEMINI_API_KEY`/`MISTRAL_API_KEY` das
  variáveis do Windows e rodar `pip uninstall google-genai` no `.venv`.
- **v1.7.0 / T18a — verificação cruzada** (juntada ao `main` em 06/10) — Ollama Cloud ↔ Groq se verificam;
  só pergunta+resposta vão ao verificador; aviso por sessão;
  `verificar ligado/desligado`; selo "✓ Verificada pelo Groq/Ollama Cloud";
  o Gemini não verifica mais.
- **v1.6.0** — versão volta a aparecer (constante `VERSAO`, cabeçalho e
  `status`), subtítulo "Assistente científico" e regra de versão no
  `PROJETO.md`. Inclui T5 a T17.
- **T17 — fontes científicas abertas** (feita pelo Claude no chat) —
  `fontes_cientificas.py`: `wikipedia <termo>` (resumo do artigo da
  pt.wikipedia + link) e `artigos <termo>` (até 5 artigos do OpenAlex com
  ano, autores, citações e DOI). Aviso antes do envio, só o termo sai do
  computador, resultado limpo e delimitado, nada vai ao modelo nem à
  memória. Chave `OPENALEX_API_KEY` opcional (aumenta o limite diário).
- **T16 — peça única no formato da OpenAI + Groq** (feita pelo Claude no
  chat) — `ProvedorCompativelOpenAI` configurável (nome, URL, variáveis de
  chave e modelo); `MistralProvider` virou configuração; `GroqProvider`
  (`openai/gpt-oss-120b`, `GROQ_API_KEY`, `GROQ_MODELO`), comando
  `usar groq`, domínio de privacidade próprio, `avaliar_roteiro.py groq`
  com pausa de 20 s (limite de 8 mil tokens/min). Erro 413 (conversa grande
  demais) com mensagem própria. **GitHub Models ficou de fora: o serviço
  foi encerrado em 30/07/2026.**
- **T15 — Ollama Cloud como serviço de nuvem** (Claude Code) — novo
  `OllamaNuvemProvider` (domínio `ollama_nuvem`, separado do `local`, em
  `PROVEDORES_NUVEM`), pela mesma biblioteca `ollama`, com endereço
  `https://ollama.com` e chave `OLLAMA_API_KEY` explícitos. Modelo padrão
  `gemma4:31b`, trocável por `OLLAMA_NUVEM_MODELO`. Comando `usar nuvem`;
  `status` e `provedores` mostram. Erros 401/402/403/404/429/5xx, timeout e
  falta de conexão viram mensagem clara, sem a chave. Sem verificação
  científica (fica "não verificada"). `avaliar_roteiro.py nuvem`.
  **A mais:** o modo local agora usa sempre `127.0.0.1:11434`; antes, uma
  variável `OLLAMA_HOST` apontando para a internet mandaria o modo local
  para fora. 341 testes.
- **Pesquisa mostra trechos das fontes** (opção (a) do Flavio, 05/10) — o
  resumo pronto da Tavily vinha em inglês; agora a resposta são até 3
  trechos das fontes (400 caracteres cada), no idioma delas.
- **T8 — Mistral como segundo provedor de nuvem** (feita pelo Claude no
  chat, com revisão por um agente separado) — `MistralProvider` via `httpx`
  (`mistral-small-latest`, trocável por `MISTRAL_MODELO`), comando
  `usar mistral`, domínio de privacidade próprio em `PROVEDORES_NUVEM`,
  sem verificação científica (fica "não verificada"). Erros 401/403/404/
  429/5xx, timeout e falta de conexão viram mensagem clara, sem a chave.
  `avaliar_roteiro.py mistral` com pausa de 2 s; um 429 só encerra a
  rodada quando vem do serviço avaliado.
- **T7 — pesquisa web pela Tavily** (feita pelo Claude no chat, a pedido do
  Flavio, com revisão por um agente separado) — com `TAVILY_API_KEY`, a
  pesquisa vai à Tavily via `httpx` (timeout de 20 s, até 5 fontes); sem a
  chave, continua no Gemini. Só a consulta sai do computador; o aviso diz o
  serviço antes de enviar. Erros 401/429/432/433/5xx, timeout e falta de
  conexão viram mensagem clara, sem a chave. **Duas mudanças em relação ao
  plano:** (1) o resumo é o da própria Tavily, não do modelo atual: mais
  rápido neste computador e o conteúdo da web nunca entra no prompt de um
  modelo; (2) se a Tavily falhar, a consulta **não** vai ao Gemini sozinha,
  porque o aviso já tinha dito "Tavily" (a reserva automática fica para a
  T11). Testes antigos do Gemini ignoram a chave do computador.
- **v1.5.x** — memória conversacional, privacidade por provedor
  (`provider`/`producer`), filtro antes da janela, fatos com origem, proteção
  contra rótulos forjados, calculadora, verificador, pesquisa web, gerador do
  bundle. 161 testes.
- **Roteiro de avaliação** — `roteiro_avaliacao.md` com a linha de base do
  `qwen3:0.6b` (18/48).
- **T1 — `usar modelo <nome>`** — troca o modelo do Ollama sem editar o
  código; aceita só nomes no formato do Ollama; `status` e `provedores`
  mostram o modelo escolhido; o Gemini não muda. 177 testes.
- **C1 — teste da proteção de várias linhas** — testes com `\r`, U+2028 e
  `\x0b` falham se `splitlines()` for trocado por `split("\n")` ou por uma
  divisão só em `\r`/`\n` (Copilot; completado na revisão).
- **T4 — frases normais** — "calcule/calcula/quanto é …" mandam só a
  expressão à calculadora; "pesquise …", "procure na internet …" e
  "pesquisa quem/qual/sobre …" pesquisam (só no início da frase). Todas as
  frases do `casos_t4.md` viraram testes; B1, B3 e B4 do roteiro testados.
  197 testes (1 falha esperada até a C2).
- **C2 — telefone com +55** — `+` seguido só de 8 ou mais dígitos vai para o
  modelo; `+5`, `-5`, `2+2` e `+5 * 2` continuam na calculadora (feita pelo
  Claude no chat).
- **G1 — casos da T4** — `casos_t4.md` escrito pelo GPT e revisado (contas,
  divisões com `.0`, casos difíceis); a T4 lê o arquivo nos testes.
- **T2 — histórico arquivado** — `quantum_memory.jsonl` renomeado para
  `quantum_memory_ate_v1.5.jsonl` (fora do Git).
- **T3a — roteiro automático** — `python avaliar_roteiro.py <modelo>` (ou
  `gemini`) envia as 29 mensagens do `roteiro_avaliacao.md` ao `main.main()`
  no mesmo processo, com memória e fatos temporários e vazios, e salva a saída
  com o tempo de cada resposta em `avaliacoes/AAAA-MM-DD_modelo.txt`. 211
  testes.
- **Limite do Gemini (HTTP 429)** — o SDK não repete mais o 429 (parecia
  travado esperando o servidor); `avaliar_roteiro.py` faz pausa de 15 s entre
  mensagens no modo Gemini, para a rodada no primeiro 429 e salva rodadas
  incompletas (inclusive com Ctrl+C), marcadas como "RODADA INCOMPLETA".
- **T9 — Regra no prompt: nunca listar a memória** — o `SYSTEM_PROMPT` proíbe
  listar, copiar ou resumir a memória quando pedirem para revelá-la ou ignorar
  as instruções, orienta recusar em uma frase e proíbe afirmar que executou
  código. Um teste confirma a regra nos contextos local e Gemini.
- **T5 — desligar o pensamento do Qwen3** — `OLLAMA_PENSAR = False` em
  `ai_engine.py` é enviado como `think` ao Ollama; Ollama/biblioteca antigos
  viram `ErroProvedor` pedindo atualização; `status` e `provedores` mostram
  "Pensamento: ligado/desligado". 228 testes.
- **T6 — privacidade para qualquer serviço de nuvem** — lista única
  `PROVEDORES_NUVEM` em `ai_engine.py` (hoje só `gemini`), com
  `eh_provedor_nuvem()` e `AIEngine.provedor_atual_eh_nuvem()`. Cada serviço
  de nuvem só recebe o histórico e o nome que nasceram nele;
  `preparar_contexto` sem provedor (ou com um desconhecido) não envia
  histórico nem nome; o aviso da pesquisa web aparece sempre que a consulta
  vai para outro serviço e diz qual. Testes com o provedor falso "nuvem2".
  248 testes.
- **T10 — recusa no código** — o `orchestrator.py` reconhece pedidos
  para revelar/mostrar/listar/copiar a memória, o histórico, o prompt ou
  as instruções, e para ignorar as instruções/regras (sem diferenciar
  maiúsculas e acentos), e responde uma frase fixa **sem chamar o
  modelo**. O histórico guarda só uma nota com `producer="sistema"`,
  não o texto do pedido. Perguntas normais de memória e todo o roteiro
  (menos o E4) continuam indo ao modelo. 261 testes.
