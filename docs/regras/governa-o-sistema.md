# Regras: arquivos que governam o sistema e regras do portão

Texto originário do `PROJETO.md` (tarefa 3 da Ordem única, 15/11/2026). As regras valem como antes; o `PROJETO.md` guarda o resumo e aponta para cá. Documento que governa o sistema: só muda por tarefa pedida pelo Flavio e revisada.

## Arquivos que governam o sistema

Estes arquivos decidem o que o QUANTUM pode fazer. **Nenhuma tarefa de
auto-aprimoramento pode alterá-los.** Só mudam por tarefa pedida pelo
Flavio, feita num ramo e revisada pelo Claude (Opus, esforço alto):

- `main.py` (inclui a seleção dos comandos digitados antes da conversa), `comandos.py` (ajuda, catálogo do planejamento e conferência dos nomes e riscos do portão),
  `tests/test_fichas.py` (referência da 002),
  `tests/test_comandos_diretos.py` e `tests/test_rodadas.py` (passagem e alternância);
- o caminho do modelo (prioridade 5c, rodada 002; antes eram trechos do `main.py`): `caminho_modelo.py` (escolha da
  rota, subida automática, plano B, verificação cruzada, apresentação e gravação da resposta), `contexto_modelo.py`
  (`preparar_contexto`: o que cada provedor vê), `percurso_resposta.py`
  (o que o `status` diz que saiu do computador) e `canal.py` (único lugar do núcleo com `print` e `input`). Provas:
  `tests/test_caminho_modelo.py`, `tests/transcricao_caminho_modelo.py` e a gravação de antes da separação em
  `tests/fixtures_5c/`, que nunca é regravada: mudança de comportamento entra em `MUDANCAS_INTENCIONAIS`, com o motivo;
- `autorizacao.py` (portão de autorização e `REGISTRO_FERRAMENTAS`, o
  registro fixo de ferramentas e seus riscos);
- `tests/test_t12_autorizacao.py` (os testes que provam as regras do portão);
- `compreensao.py` (filtros de entrada e saída do texto externo enviado ao modelo,
  T21) e `tests/test_t21_compreensao.py` (os testes que provam esses filtros);
- `analise_nuvem.py` (a ferramenta `analisar_nuvem`: o que pode ir ao Ollama Cloud na análise de
  fontes, T21 fase 1b) e `tests/test_t21n_analise_nuvem.py` (os testes que provam que só vai o
  prompt medido, só com a frase de confirmação, e que dado pessoal, Groq e plano B ficam de fora);
- `texto_pagina.py` (arruma o texto de PDF do `ler`, sempre depois da limpeza de segurança, tarefa 11) e
  `tests/test_item11_texto_pagina.py`;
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
  `_tratar_proposta` e no `_propor_leitura_externa`, `_verificar_leitura_externa`) e do `caminho_modelo.py` (`_registrar_auditoria_nuvem`, `responder_pelo_plano_b` e `verificar_resposta`) seguem a mesma regra de revisão;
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
  lido do disco e do que nunca é lido) e `tests/test_t20b_auditoria_codigo.py`, `tests/test_teia_repositorio_unico.py` (os testes que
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
- `registro_pedidos.py` e `tests/test_registro_pedidos.py` (texto digitado, para o treino da TEIA: opção do Flavio, filtro e
  destino fixo); os pontos `_guardar_pedido_teia` e `_comando_pedidos_teia` no `main.py` também seguem a revisão independente;
- `papeis_conversa.py` e `tests/test_item16_papeis.py` (tarefa 16: o que do chat local vai em "system" e o que vai nos turnos; pôr texto do
  usuário, do histórico ou de fora em "system" é enfraquecer a proteção); `OLLAMA_MODELOS_COM_PAPEIS` e `OllamaProvider._mensagens` no
  `ai_engine.py` seguem a mesma regra de revisão;
- `registro_medidas.py` e `tests/test_registro_medidas.py` (medidas de tempo: esquema fechado só de números e
  gravação no destino fixo); `Nucleo._gravar_medida` e a chamada dela no `main.py`, a permissão estreita da R4
  em `auditoria_codigo.py` e esta seção também seguem a revisão independente;
- `sintese_nuvem.py` (a ferramenta `sintetizar_nuvem`, S1: o que pode ir ao Ollama Cloud na síntese, as
  travas e os filtros da saída) e `tests/test_s1_sintese.py`. Os trechos do `main.py` que alimentam o envio
  (`Nucleo._guardar_pesquisa`, `_mostrar_pesquisas_sessao`, `_pesquisas_para_sintese`, `_sintetizar_nuvem`,
  os comandos `fontes`, `limpar fontes` e `sintetizar` no `_processar` e a linha `registro_sintese` do
  portão) seguem a mesma regra de revisão: a conferência "está na tela" usa o texto guardado por eles;
- `biblioteca.py` (as nove travas da leitura de `biblioteca/`, item 10, e a busca do item 18, que passa pelas
  mesmas travas e só mostra na tela), `tests/test_item10_biblioteca.py` e `tests/test_item18_busca.py`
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
- `voz.py` e `tests/test_voz.py`, `requirements-voz.txt` e `ferramentas/instalar-voz.ps1` (comando de voz do PC: quando o microfone abre, o que a frase falada pode fazer e de onde vêm os arquivos). Os trechos do `janela.py` que a ligam (`falar`, `calar`, `ao_ouvir`, `tratar_frase`, `cuidar_da_voz`, `pode_ouvir` e `Controlador.modo_local`) seguem a mesma regra de revisão. O mesmo vale para `fala.py` e `tests/test_fala.py` (a resposta em voz alta), `tela_travada.py` e `tests/test_tela_travada.py` (com Win+L, nada é ouvido nem falado), `dizer`, `ao_falar`, `pedido_a_janela`, `enviar_falado`, `responder_falando` e, no `botoes_janela.py`, `resposta_falada`. A fala só responde a pergunta de conteúdo ou diz não. Deixar a voz dar um sim, responder ao portão, abrir o microfone enquanto o QUANTUM fala, aceitar "enviar" falado para o que muda configuração, gravar o som, mandá-lo para fora do PC ou abrir o microfone sem o clique em Falar ou em Chamar pela voz (salvo a escuta que ele deixou ligada) é enfraquecer o portão ou a privacidade;
- `chamada_voz.py`, `chamada_voz.json` e `tests/test_chamada_voz.py` (chamar pela voz com a janela fechada). Os trechos do `janela.py` que a ligam (`ligar_chamada`, `desligar_chamada`, `pode_esperar`, `mostrar_placa`, `ao_vigiar`, `ao_ouvir_chamada`, `aparecer`) seguem a mesma regra de revisão. Ligar a espera sem o clique (a única exceção é voltar ligada ao abrir quando o Flavio a deixou assim: `escuta_lembrada.py` e `tests/test_escuta_lembrada.py`, que guardam só essa palavra), esconder a placa com o microfone aberto, tratar a chamada como prova de quem falou ou continuar ouvindo depois de uma resposta por mais que `ESPERA_DO_PEDIDO_S` sem fala é enfraquecer o portão ou a privacidade;
- `pedido_comum.py` e `tests/test_pedido_comum.py` (frases do dia a dia que viram comando: que frase chega às mãos do QUANTUM);
- `botoes_janela.py` e `tests/test_botoes_janela.py` (fichas de ferramenta, menu e respostas por botão da janela: que comandos um clique roda, quais pedem um segundo clique e a que perguntas da conversa um botão responde; dar botão a uma pergunta do portão é enfraquecer o portão);
- `abrir_estudar.py` e `tests/test_abrir_estudar.py` (a única exceção de abrir algo fora do QUANTUM: o endereço fixo do botão Estudar).
- `aparencia.py`, `tests/test_aparencia.py` e `tests/test_visual_janela.py` (cores e botões da janela, inclusive a de autorização: texto ilegível esconderia um pedido).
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
- `observar_tela.py` e `tests/test_p10_observar_tela.py` (P10: quando a tela é capturada, para onde vai e quando é apagada);
  `agir_tela.py`, `entrada_tela.py` e `tests/test_p12_agir_tela.py` (P12: a única parte que clica e digita);
  `botoes_tela.py` e `tests/test_tela_etapa1_botoes.py` (etapa 1 da tela: quais funções do Windows leem os nomes dos botões; incluir uma que
  aperte, escreva ou mude o foco é agir na tela); `tarefa_tela.py` e `tests/test_tela_etapa3_tarefa.py` (etapas 2 a 4: o que vai à IA, o que
  uma aprovação cobre, o que pede aprovação separada e quando a lista para; tirar palavra de `_DELICADOS`, pôr nome em `_COMUNS`, aumentar os limites ou lembrar
  a liberação depois de fechar é enfraquecer o portão); `pedido_unico.py` e `tests/test_tela_etapa6_autorizacao_unica.py`, com o `ACOES_DO_PEDIDO` da `porta_acao.py` (etapa 6: o que um sim só cobre; aumentar a lista, os limites, ou deixar passar algo que não tem volta é enfraquecer o portão); `programas_tela.py` e `tests/test_tela_etapa5_programas.py` (etapa 5: que programas podem ser abertos pela barra de tarefas;
  abrir sem aprovação separada, aceitar programa que o Flavio não fixou nem citou, tirar nome de `proibido` ou usar função que inicie programa é enfraquecer o portão); `fila_celular.py` e
  `tests/test_p11_fila_celular.py` (P11: o que pode vir do celular); `ferramentas/conta_pc.py` e `tests/test_p6_conta_pc.py` (a chave do PC e a
  assinatura dos envios à ponte); `caminhos_dados.py` (onde ficam os registros, inclusive a auditoria). Entraram na 22e (22/12/2026, M8 da
  auditoria de marco nº 2);
- o guardião: `porta_acao.py`, `porta_guardiao.py`, `iniciar_guardiao.py`, todo `.py` de `guardiao/`, os `tests/test_022*.py`,
  `tests/test_024_delegacao.py`, `tests/test_aviso_guardiao.py`, `tests/test_021_porta_acao.py` e os scripts que criam, abrem e desfazem a conta
  isolada (`ferramentas/preparar-conta-guardiao.ps1`, `ferramentas/guardiao-isolado.cmd`, `ferramentas/abrir-guardiao.ps1`, `ferramentas/desfazer-conta-guardiao.ps1`);
- a autorização pelo celular (22i): `celular_guardiao.py`, `ferramentas/cadastrar_celular.py`, `ferramentas/cadastrar-celular-guardiao.ps1` e
  `ponte/worker.js` na rota `/v1/guardiao`. Aceitar resposta sem assinatura conferida, aumentar a validade, guardar a chave que assina fora do
  cofre do celular ou deixar o agente gravar `celular.json` é enfraquecer o portão;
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
  depois confere o resultado com `verificar` e guarda um recibo na memória; o
  `desfazer` é uma ação nova, com "sim", só para recibos desta sessão ou, no guardião
  isolado (`C:\QuantumExec`, que a conta do Flavio não grava), dos recibos gravados (D9),
  lidos uma única vez ao abrir; recibo corrompido ou guardião não isolado: nenhum vale
  (22d, "sim" do Flavio em 22/12/2026) (comando digitado
  `desfazer [código]`, fora da A2 e do planejador; desde a T29 a lista traz as notas criadas por `criar nota`). Cada ferramenta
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

## Manifesto e verificador (Etapa 02, pacote 02.0, 10/12/2026)

- `manifesto_governanca.json` guarda o SHA-256 (CRLF trocado por LF) de cada arquivo que governa o
  sistema, de `CLAUDE.md`, `GEMINI.md`, `.claude/`, de todos os arquivos desta pasta, das sentinelas da
  suíte (`tests/__init__.py`, `tests/sentinela_*.py`), do `tests/test_020_governanca.py` e do verificador.
  Mudar um desses arquivos sem atualizar o manifesto quebra a suíte. Arquivo que o `PROJETO.md` lista
  como governado e não está no manifesto também quebra.
- Nenhum módulo do QUANTUM fora do `autorizacao.py` toca as partes internas do `PortaoAutorizacao`
  (nomes com `_`), nem por `getattr`/`setattr`/`delattr`/`hasattr`; o teste é por AST.
- `ferramentas/verificar-antes-de-juntar.ps1` roda antes de juntar no `main`: suíte sem chaves e sem
  proxy, mínimo de testes (`testes_minimos` do manifesto) e, se o ramo muda arquivo do manifesto, a
  frase `CONFIRMO ARQUIVOS QUE GOVERNAM <7 primeiros caracteres do commit>` digitada pelo Flavio (o commit
  entra na frase desde a 02.1). Desde a 02.1 também mostra aprovados, pulados, reprovados e erros separados,
  confere depois da suíte e depois da frase que o repositório segue limpo e que commit e ramo são os do
  início, e usa UTF-8 no Windows PowerShell 5.1. Não junta, não publica, não apaga.
- Limite: isto detecta, não impede. Quem escreve no repositório pode mudar código e manifesto juntos;
  a mudança aparece no diff e no verificador. Impedir é papel do guardião isolado (pacotes 02.2 e 02.3).

## Porta de ação (Etapa 02, pacote 02.1, 11/12/2026)

- `porta_acao.py` é o único contrato entre a cognição (`main.py`, orquestrador, planejador) e o portão.
  O `main.py` não cria mais o `PortaoAutorizacao`: desde a 02.2f cria a `PortaGuardiao` (por `_montar_porta`, sem
  voltar sozinho para a `PortaLocal`; só a suíte de testes troca a porta, por `porta_guardiao.PORTA_DOS_TESTES`). O teste
  `tests/test_021_porta_acao.py` falha se outro módulo do QUANTUM usar o nome `PortaoAutorizacao`.
- Sem fallback: se a porta ou o portão falharem (exceção, resposta inválida, auditoria que não grava)
  antes de a ação começar, a resposta é `recusada_falha_porta` e nada é executado; se a ação já começou, é
  `resultado_indeterminado` (`estado_execucao` `parcial` ou `indeterminada`), nunca "nada foi feito", e nada
  é repetido automaticamente. Ctrl+C continua interrompendo.
- Os executores que saem para a rede (`_executar_cve`, `_executar_fonte_cientifica`) e as ferramentas do
  `envios_reserva.py` só rodam dentro de uma ação autorizada pela porta (`exigir_autorizacao`); fora dela
  levantam `AcaoNaoAutorizada`. A pesquisa web do orquestrador fora da porta recebe um envio que recusa.
- Só o `envios_reserva.py` chama `gerar_resposta_em` e `verificar_com_outra_nuvem` (definidos no `ai_engine.py`): o teste
  estrutural vale para todos os módulos da raiz.
- Limite (R1): a porta roda no mesmo processo do agente. Ela organiza e testa o caminho; quem impede de
  verdade é o guardião isolado (02.2 e 02.3). Detalhes e caminhos levantados em `docs/etapa02_porta_acao.md`.
