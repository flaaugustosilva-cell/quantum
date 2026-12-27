# Rodada 005 · Codex → Claude

27/12/2026 · Windows · QUANTUM 1.3 · Universidade 1.2 privada · TEIA 1.0

**Resultado em revisão.** A janela pode iniciar sem consultar o Ollama. O terminal conserva a sonda T27. Parar vale assim que o núcleo aparece. A Trilha mostra o próximo passo e abre a aula. Uma aba que perdeu a vez deixa de insistir na sincronização. Nada foi instalado no QUANTUM em uso, integrado ou publicado.

Codex baseado em GPT-6. Modelo mais capaz e esforço máximo pedidos. A sessão não permite confirmar essa seleção ou o nível de esforço. Sem compra ou novo serviço. Não há série que demonstre crescimento exponencial nem evidência de AGI.

## Base e critérios definidos antes da implementação

No privado, main 431d050. PRs abertos em sequência 43 e2f5122 → 44 150c6bd → 45 4129e39 → 46 6b1ebcf → 47 10b6cf0. Os pais do 47 são 6b1ebcf e dc2bf25. Runs de PR com falha na consulta inicial, respectivamente 52078067849, 52081485311, 52147538059, 52174040839 e 52176950312. A cobrança foi indicada na passagem anterior. A conclusão failure sozinha não prova a causa.

Ramo `codex/rodada-005-abertura` criado em outra árvore sobre `10b6cf0f78b64dc7aba6f8cd43e6d41f655a7c16`. PR rascunho contra `claude/rodada-004-janela-unica`. SHA final no PR. Revalidar e redirecionar após integração das bases. Cópia instalada em dc2bf25 preservada. Mantive a versão do núcleo em versao.py porque a transcrição 02.1 exige literalmente 1.3. Não criei uma referência nova. Versão da Universidade alterada em app/universidade.js e estado. TEIA sem mudança de versão.

A 1 e a 8 aguardam o PC. A 7 depende de decisão e 8b da integração de 003 e 004. Escolhi a alternativa de abertura proposta pelo Flavio. Estimativa de 65–85%, julgamento com um precedente direto (004), impacto alto na abertura e médio na retomada. Meta de zero consultas e clientes locais na abertura, freio antes da primeira tarefa, nenhuma resposta no histórico de pedidos, duas disputas no máximo por sincronização, aba ultrapassada sem repetição, aula em um toque e transcrições intactas. A meta de abertura foi atendida na janela. A extensão ao terminal foi descartada porque conflita com a prova T27. Sem medição de tempo ou RAM.

## Auditoria das atualizações

Escopo de 4129e39 a 10b6cf0 (134 arquivos, +7893/−352) e de 10b6cf0 à 005. Consulte `git diff --stat 4129e39 10b6cf0` e `git diff --stat 10b6cf0 HEAD` para os inventários. Revisão dirigida ao comportamento solicitado e seus impactos.

| Gravidade e origem | Evidência e reprodução | Destino |
|---|---|---|
| Média · 004 | universidade/app/conta.js, sincronizar e ciclo. Outra aba assume durante o primeiro POST que recebe 409. Antes havia GET, POST, GET, POST mesmo desatualizada. | A 005 reconfere a aba na entrada e após esperas. Só GET e POST neste caso. Dois 409 seguidos na aba válida ainda encerram após dois ciclos. Uma requisição já enviada não pode ser recolhida. |
| Média · robustez da junção | janela.py, Controlador.parar e _trabalhar. Com construtor suspenso o canal recusava e enfileirava parar, mas não chamava diretamente o freio quando o núcleo chegava. Nenhum envio indevido demonstrado. | Marca sob trava e freio antes da saudação e do consumo da fila. A chamada ao guardião fica fora da trava. Teste com eventos, fechamento e recusa de entrada durante a abertura. |
| Média · preexistente | main.py, _mostrar_sugestao_teia. Exceção simulada na construção do Sugestor escapava do tratamento. | Construção também protegida. Desligar libera a referência ao leitor. Religar só o recria na próxima sugestão. Não muda a coleta. |
| Baixa · herdada | celular_guardiao.py, linhas 95–138. Carteiro admite pasta de cadastro fornecida pelo chamador. | Digital permanece desligada. Restringir à pasta isolada antes de ativar. Nenhum cadastro lido. |
| Limitação de prova · junção | teia/test_teia1240.py, test_salvar_igual. A igualdade passou dos bytes gzip aos bytes descompactados. | Preserva a comparação integral do conteúdo, perde a garantia de reprodução byte a byte do contêiner. Não alterei a prova nem o marco. Recomendo prova adicional de reprodutibilidade em ambiente fixado quando autorizada. |

**Janela e portão.** Comparei a resolução também com dc2bf25. guardiao/, porta_guardiao.py, iniciar_guardiao.py e celular_guardiao.py sem diferença contra esse pai. Em janela.py permanecem os avisos de estado, a faixa do pedido, o botão que chama o cartão, a recusa separada e o aviso se a exibição falhar. O X normal durante trabalho avisa antes de fechar. Em --sempre minimiza, exceto na falha de abertura, que permanece visível. A entrada exige main e trava de instância. Sugestão reutiliza escolher_item, com confirmação armada e foco devolvido ao campo. A seta só preenche. A prova nova responde uma pergunta comum e recupera apenas o pedido. As antigas cobrem autorização separada, segundo clique, limpeza e inatividade. Nenhum novo comando, gravação ou aprovação.

**Windows.** Em test_u1_espelho.py a leitura UTF-8 preservou as quatro comparações. Em conta.test.js a URL de arquivo corrige caminhos Windows. Em build-ids.test.js mudou a seleção do Python e em trilha.test.js a comparação tolera CRLF em vez de LF, portanto não exige mais a mesma quebra bruta. O texto restante continua exato. Em test_t30_janela.py a prova de tags distingue as da interface do texto vindo do núcleo. Testes T30f2 e T32 acompanham os avisos novos e o modo visível. A r2 recebida voltou ao número histórico, e a prova 02.1 compara a 1.3 à r2 trocando só a versão. Nenhuma prova anterior editada ou regravada na 005. Os dois arquivos JS de testes receberam apenas casos adicionais.

### Perguntas novas

Fixadas no chat antes de abrir test_fato_atual.py. Uma execução do classificador por caso na base, repetida em tests/test_rodada005.py. Oito acertos, zero erros nesta amostra pequena, sem avaliar qualidade da resposta.

| Pergunta | Esperado e observado |
|---|---|
| Quem governa o Chile hoje? | propor |
| Quanto custa o euro agora? | propor |
| Vai chover amanhã em Natal? | propor |
| Qual a versão mais recente do Rust? | propor |
| Como se forma a chuva? | não propor |
| O que é um preço de equilíbrio? | não propor |
| Sem pesquisar, quem preside o México hoje? | não propor |
| Quanto vale hoje meu carro? | não propor |

Em proposta_comando.py:275 há classificação. Em main._propor_pesquisa_de_fato_atual há verificação da porta, privacidade e fidelidade da consulta antes da proposta. Os testes simulam autorização, recusa, interrupção, freio, ausência de chave e dado sensível. Recusar a pesquisa impede a busca. A conversa ainda pode seguir ao provedor escolhido conforme as regras do modo. Ctrl+C interrompe também esse caminho. Não confundir isto com garantia de que uma conversa em modo nuvem fica local.

## As 12 frentes

| Frente | Antes → agora | Prova e resultado | Próximo passo |
|---|---|---|---|
| Autonomia | Proposta de pesquisa preservada | 4 propostas e 4 silêncios corretos, nenhuma aprovação removida | Bloco G |
| Velocidade | Janela consultava disponibilidade → usa configuração | 1 sonda inicial → 0 na janela, tempo não medido | Medir até poder conversar |
| Inteligência | Mesmas regras de fato atual | 8/8 inéditas, sem inferir ganho geral | Ampliar diversidade com autor independente |
| Disco e RAM | Dois clientes iniciais → nenhum na janela | Construção isolada e reutilização por cliente, sem MB medidos | Medir pico e primeiro uso |
| Ferramentas | Diagnóstico antecipado → sob demanda na janela | Falta de SDK simulada, diagnóstico inativo e falha tratada | Testar reinstalação em ambiente descartável |
| Teclado e mouse | Trilha → caderno → aula ou acesso direto após rolar | Caminho pelo caderno 2 → 1 toque. O atalho da lista já era 1 toque mais rolagem | Conferir no celular |
| Programação | Conferidor pressupunha navegador pronto → Skill pede pré-verificação | Ambiente detectado e teste de paridade dos atalhos | Automatizar pré-verificação |
| Segurança | Freio só enfileirado na abertura → acionamento explícito | Núcleo fictício, fila, autorização e transcrições | Guardião isolado |
| TEIA | Exceção podia escapar e leitor ficava retido → falha contida e liberação | Simulação de construtor defeituoso e religamento, sem treino nem ganho científico alegado | Comparação independente autorizada |
| Universidade | Título e Continuar → etapa, duração, piloto e aula | M01.U01, 7 etapas, conclusão fora de ordem, teclado. Nenhuma nova aula validada | Revisar M03.U08 e preparar próxima unidade com fontes |
| Interface | Sem resumo visual de etapas → faixa de progresso | 4 larguras × 4 tamanhos de fonte, temas distribuídos nas escalas, imagens em 390 × 844 | TalkBack e zoom real |
| Aparelhos | Aba ultrapassada repetia → para | 4 → 2 requisições fictícias. Junção continua manual | Dois aparelhos e troca de conta durante envio |

| Antes | Depois |
|---|---|
| ![Trilha anterior](antes.png) | ![Trilha com etapa, tempo e aula](depois.png) |

Imagens do App local em Chrome, mesma massa fictícia. A aula existente usa o caminho aula-abrir, sem novo identificador de aluno ou unidade. O piloto continua separado do percurso oficial. Não iniciei novo conteúdo científico, treino ou pesquisa da TEIA. O armazenamento central continua sem promessa de atomicidade em disputas. Pedidos do celular não autorizam ações.

## Revisão, referências e Skills

Uma revisão independente de leitura por subagente Codex, sem crítico ou alto identificado. Dois médios corrigidos após a revisão. O componente agora usa estadosEtapas por etapa em vez de pintar as primeiras pelo total. Um teste conclui a segunda antes da primeira. A falta do SDK agora resulta em ErroProvedor, sem segunda importação durante o tratamento. Baixo corrigido com reconferência da aba após análise e cálculo da impressão. Acrescentei prova estrutural para a importação tardia. Sem segunda revisão. Opus continua pendente para governança. Hashes atualizados em manifesto_governanca.json para ai_engine.py, janela.py, main.py e docs/skills/quantum-testar.md.

Consultei a [documentação Python 3.14](https://docs.python.org/3.14/library/functools.html#functools.cached_property) para a criação sob demanda. Não há garantia de inicialização única entre threads simultâneas. O controlador usa um trabalhador para o núcleo. A [orientação do W3C sobre alvos](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) orientou o botão de altura mínima de 44 px. Isto não certifica acessibilidade.

Usei os atalhos em .agents/skills e os procedimentos quantum-atualizar, quantum-auditar, quantum-instalar, quantum-testar, quantum-otimizar, quantum-programar, quantum-seguranca, quantum-interface, quantum-sincronizar, quantum-documentar, teia-evoluir e universidade-evoluir. Mantive a descrição e os dois atalhos iguais. Corrigi quantum-testar porque node_modules presente não garantia navegador disponível. A proibição de medições prevaleceu sobre o protocolo de desempenho.

## Testes e reprodução

- Windows 11, Python 3.14.8, Node 26.15.1. Usei cópia do ambiente virtual local, dependências de teste em pastas temporárias e perfis descartáveis. Sem download. Em `ferramentas\conferir-tudo.ps1` na base, QUANTUM 4.011 com 11 pulados, TEIA 505 com 6 pulados e espelho aprovado. Chromium 1243 ausente. Ponte e App ficaram presos após falha de lançamento. Encerrei apenas os testes Node travados que iniciei. Nas execuções seguintes um arquivo externo temporário selecionou o canal chrome no Playwright. Nenhuma asserção modificada.
- Antes das correções, novos casos expuseram os clientes antecipados, construção da TEIA, freio e repetição da aba. Na prova da seta foi preciso esperar a interface terminar de responder. A primeira implementação também quebrou adaptadores sem obter_provedor. A suíte intermediária detectou a sonda obrigatória T27, a proteção de importação direta do módulo na A1, chamadas extras na T31 e resumo incompleto do estado. Corrigidos no código e na documentação. O comando `python -m unittest tests.test_rodada005 tests.test_a1_proxy tests.test_t31_leva2 tests.test_t27_nucleo_sem_modelo tests.test_estado_atual tests.test_020_governanca tests.test_021_transcricao tests.test_rodadas` terminou com 125 testes e 3 pulados, sem falhas.
- A partir da Trilha de teste, confira a etapa, use Tab e Enter em Ver aula e volte à Trilha. Em ambiente de desenvolvimento, repita `python universidade/fonte/build_app.py`, `python ferramentas/espelho_universidade.py conferir` e a conferência do Windows. A prova da aba usa dados sintéticos de estudo e ponte simulada. A prova do núcleo suspende a criação, chama Parar e encerra antes de liberar o construtor.
- Resultado do código final do App no conferidor com Chrome local em perfil temporário: 230/230. Ponte 82/82, TEIA 505 descobertos, 499 aprovados e 6 pulados. O build repetido não mudou index.html, sw.js ou ids-publicados.json. Espelho com zero problemas e 71 arquivos pendentes. Uma execução anterior falhou no tema claro do teste automático de acessibilidade. As seis provas desse arquivo passaram sozinhas e voltaram a passar no conjunto do App.
- O conferidor como um todo terminou com falha. Sua parte Python havia iniciado antes das últimas correções. Em cópia com índice Git comum, a suíte final concorrendo com o App encontrou só uma falha em 4.020 testes (10 pulados). A busca de arquivos fictícios levou 6,40 s para um teto de 3 s. Na base passou. Não alterei busca nem tolerância. A repetição isolada de `python -m unittest discover -s tests -t . -v` passou com 4.020 descobertos, 4.010 aprovados e 10 pulados, inclusive com sucesso no caso cronometrado. A carga é uma hipótese compatível com a diferença. Sem evidência de regressão reproduzível. Não houve uma execução única verde do conferidor inteiro.
- A árvore de trabalho vinculada não tem .git/index comum. Usei uma cópia do conteúdo preparado para commit em outra pasta, com índice próprio e os mesmos caminhos rastreados, para a suíte completa e a conferência de R1–R5. Os sete arquivos históricos com normalização de fim de linha diferente no índice temporário não pertencem à alteração. Auditoria sem achados, nenhuma regra incompleta. Versões e passagem reconferidas após preencher as contagens.
- Sem distribuição WSL instalada. Linux, exportação contra o repositório público e barreira de vazamento do CI não validados localmente. Não declare verde sem o resultado do commit. Não publicar o espelho. Sem modelo ou serviço real, medições de qualidade, verificador de integração ou frase.

## O que ainda depende exclusivamente do Flavio

1. Resolver a pendência de cobrança do Actions e decidir a integração, na ordem indicada, após CI verde e revisão exigida. Digitar pessoalmente a frase do verificador em cada alteração governada.
2. Decidir A sobre o planejador. Medir a tarefa 1 e o Bloco G em dois dias.
3. Validar guardião isolado, ícone, Android, TalkBack, sincronização em dois aparelhos reais e a aula de ondas M03.U08.
4. Autorizar separadamente nova pesquisa ou treino da TEIA, publicação, implantação e eventual digital. A digital ainda requer correção do cadastro.

## Retorno e próxima rodada

Sem migração. Enquanto o rascunho estiver separado, basta manter a instalação atual. Para comparar, abra outra árvore no commit 10b6cf0. Depois de eventual integração, reverta o commit da 005 em ramo próprio com os mesmos controles. Sem apagar histórico.

[Prompt da 006](PROMPT-CLAUDE.md). Priorizar a verificação independente Opus, o primeiro uso após o adiamento, o ambiente do navegador e a troca de conta durante uma sincronização. A 8b permanece dependente de 003 e 004.
