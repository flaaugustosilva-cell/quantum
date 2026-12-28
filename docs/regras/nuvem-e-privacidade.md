# Regras: privacidade, nuvem, verificação e síntese

Texto movido SEM alteração do `PROJETO.md` (tarefa 3 da Ordem única, 15/11/2026). As regras valem como antes; o `PROJETO.md` guarda o resumo e aponta para cá. Documento que governa o sistema: só muda por tarefa pedida pelo Flavio e revisada.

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
- **Pela porta de ação (Etapa 02, 02.1, v1.52.0):** a verificação cruzada e o Plano B passam a ser
  ferramentas do portão (`verificacao_cruzada_groq`, `verificacao_cruzada_ollama_nuvem`, `plano_b_groq`,
  `plano_b_ollama_nuvem`, tipo `leitura_externa`, em `envios_reserva.py`). Os filtros acima continuam
  valendo antes; depois deles o portão mostra o destino, o tamanho e o SHA-256 do texto exato e pergunta
  `s/n`. Em todos os casos de não execução nada é enviado e não existe caminho alternativo que envie: com `n`,
  Ctrl+D, porta ausente ou freio antes da proposta, a verificação fica `nao_verificada`; com falha da porta,
  auditoria indisponível ou outra recusa do portão, fica `indisponivel`; o Plano B fica sem resposta. Ctrl+C no
  `s/n` continua sendo interrupção ("Verificação interrompida" / "Resposta interrompida").
  O texto enviado é o mesmo da v1.51.2 (conferido pela transcrição em `tests/fixtures_021/`). A linha
  `envio_nuvem` da P3 continua sendo gravada, agora junto com a linha do portão. A aprovação cobre o
  SHA-256 do texto inteiro (`hash_conteudo`), o modelo e o destino; se algo mudar entre a aprovação e o
  envio, nada sai. Se o envio começou e o resultado não pôde ser confirmado, a linha `envio_nuvem` diz
  `indeterminado` e nada é repetido. A auditoria do portão passa a guardar também o SHA-256 do texto
  inteiro (que inclui o contexto daquela nuvem) e o nome do modelo; nunca o texto.
- **Chat direto na nuvem (02.1, revisão do Flavio):** `usar nuvem`/`usar groq` mostra a cada troca o que
  passa a sair. Com o freio (`parar`) acionado, sem a porta de ação ou com a porta sem resposta, o chat no
  modo de nuvem não envia nem grava nada e pede `usar local`.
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
  parece ter <tipo do dado: CPF, e-mail, telefone, chave ou caminho>"). Desde a rodada 002 (1.1) também
  não há plano B se a pergunta repetir um nome dito nas mensagens recentes que o serviço atual já recebeu
  (`historico_enviado_ao_provedor`), como na verificação cruzada. Um aviso aparece uma vez por sessão, antes da
  primeira troca, e a linha "↪ Plano B" a cada envio. Desde a **P3 (v1.33.3)**, cada envio efetivo do Plano B grava uma linha `evento="envio_nuvem"` (`origem="plano_b"`, `destino`, `hash_pergunta` SHA-256 validado, `motivo` e `resultado`) em `dados/quantum_auditoria.jsonl` via `autorizacao.auditar_envio_nuvem` (nunca texto claro). Pergunta e resposta
  são gravadas com o `provider` de quem respondeu e ficam `nao_verificada`
  (o verificador seria o serviço que acabou de falhar). Se a reserva também
  falhar, nada é gravado na memória de conversa e não há nova tentativa. O `avaliar_roteiro.py`
  desliga o plano B (`caminho_modelo.PLANO_B_LIGADO`).
- **Execução só dentro da porta (rodada 002, 1.1):** `SubidaAutomatica.executar` e o `executar` do plano B e da
  verificação cruzada chamam `porta_acao.exigir_autorizacao` antes do envio: fora da ação aprovada, recusam.
- **O que saiu do computador, no `status` (rodada 002, 1.1):** depois da primeira conversa, o `status` mostra quem
  respondeu, por quê, o que saiu e para onde, e como terminou a conferência (`percurso_resposta.py`). São só
  metadados da última pergunta, só na memória do programa: nunca o texto da pergunta ou da resposta, nada em
  disco, a modelo ou à nuvem. Cada envio nasce como "pode ter saído", antes da chamada, e só muda quando o
  resultado é conhecido. Pesquisas, análises e outros comandos não entram nesse resumo; o texto diz isso. Um teste compara
  esse resumo com a rede simulada em todos os cenários de `tests/transcricao_caminho_modelo.py`.
- **Confiança:** só `verificacao == "ok"` conta como verificada. O campo antigo
  `verified` é ignorado.
- **Contexto:** conteúdo com várias linhas é delimitado com `  │` para não
  forjar rótulos como "Sistema:" ou "QUANTUM (verificada):".
- **Botão Q com IA (Q1, 12/12/2026, aguarda a validação do Flavio):** destino de rede novo, **fora do QUANTUM em
  execução**: o app da Universidade, no celular, fala com a ponte privada `ponte/worker.js` (Cloudflare, conta do
  Flavio), que repassa à Groq. Só sai o que a prévia mostra (pergunta, aula, trecho do curso ou texto selecionado,
  mensagens anteriores da conversa; desde o Q2.1, 19/12/2026, também a etapa, o nível escolhido e os títulos das
  aulas anteriores do currículo); nunca registros `up_*`. Em "Revisar (sem consultar)" a IA fica pausada. A chave da Groq existe só como segredo da Cloudflare.
  Aparelho autorizado por impressão SHA-256 de um código gerado no celular. Detalhes e retenção: `docs/q1_ponte_ia.md`.
- **Pedido do guardião no celular (22i, 24/12/2026; só com celular cadastrado):** o texto da pergunta do portão sai do PC cifrado para a chave do
  celular (AES-256-GCM com RSA-OAEP), pela mesma ponte, rota `/v1/guardiao`. A ponte vê só o tamanho, a hora, o número e a decisão, e apaga o vencido no uso seguinte.
  Pedido acima de 48 KB não sai. No celular, a fala do Flavio passa pelo serviço de voz do aparelho; o texto do pedido não é gravado.
