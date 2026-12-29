**Modelo e esforço:** Claude Code com Sonnet 5.6, médio. Alto para portão, voz, tela e privacidade. Uma revisão independente, só de leitura, com Opus.

# Claude Code · Rodada 012 · QUANTUM no PC

Leia este arquivo inteiro antes de mudar código. Repositório **flaaugustosilva-cell/quantum**. A rodada 011 está em **codex/rodada-011**, SHA `5a907c77a5bb52034e0fa373b5880af006b26bd9`, PR #55 sobre o PR #54. O Plano 7.0 está em **codex/plano-7-independencia**, PR #56 sobre a 011, com ponta remota conferida `6968717aba116415ba5e8d78ef7d5a9bf8483764`. A retomada desta sessão parte desse conteúdo e a [seção de validação do relatório](RELATORIO.md#retomada-do-plano-mestre-70) registra seu estado. Confira a ponta, a disponibilidade do refinamento da escala, os PRs, o CI e o estado. Se alguma dependência estiver pendente, siga a regra de base explícita e preserve os ramos anteriores. Crie **claude/rodada-012** em árvore própria somente quando Flavio iniciar a rodada. Leia AGENTS.md, CLAUDE.md, PROJETO.md, BACKLOG.md, docs/regras/rodadas.md, docs/evolucao.md, os dois arquivos de docs/estado/ e o relatório. Confirme o modelo e o esforço efetivos.

## Diretrizes

1. Um agente por vez. Codex e Claude Code nunca trabalham ao mesmo tempo.
2. Claude só o QUANTUM no PC, núcleo, guardião, voz e linguagem comum. Codex só Universidade e apps. Gemini só TEIA e avaliação/comparação de modelos. Claude e Codex mantêm a ligação existente com a TEIA; encaminham o trabalho de modelos ao Gemini.
3. Alternância 012 Claude, 013 Codex e assim por diante. Em cada rodada: (a) corrigir na própria frente o que o outro apontou; (b) auditar o outro; (c) fazer a grande atualização própria; (d) encaminhar o que encontrou.
4. Audite só atualizações e impactos diretos. Informe gravidade, arquivo, reprodução, impacto e correção sugerida. Achado alto ou crítico deve ser comunicado ao Flavio no chat e bloqueia a recomendação de integrar ou instalar a parte afetada.
5. Fora da própria frente, só aponte. Para trabalho em parte compartilhada, como ponte ou contrato, obtenha decisão do Flavio antes de alterar.

Aplique o [Plano Mestre 7.0](../../evolucao.md). Após priorizar A12.1 e A12.2, prepare a linha de base com casos fictícios e critérios I0–I8 próprios de planejamento, pesquisa científica, arquitetura, programação, testes, auditoria, ensino e desenvolvimento cognitivo. Congele dois lotes reservados por competência e nível avaliado, compare versões e registre acertos autônomos, transferência para casos inéditos, dependências externas e custos. Mantenha os níveis como não medidos até haver evidência suficiente. Inclua as seis respostas no relatório e na passagem à 013. Preserve a lista de parada, inclusive T28.

A revisão independente Codex anterior apontou o critério transversal de programação, corrigido na matriz desta retomada. A revisão de governança por Opus em esforço alto permanece pendente. Confira a validação Windows no relatório e preserve a exigência da confirmação do Flavio para o commit final. O repositório estava público na conferência. Aguarde a visibilidade privada antes de enviar a atualização ou criar novo PR.

Na referência `6968717`, Python 3.14.8 em Windows fora do sandbox executou 4.260 testes com 4.249 aprovados, 10 pulados, 1 falha e 0 erros. Os erros de pipe da execução restrita não reapareceram. A falha foi o limite de três segundos na busca por arquivos fictícios. O mesmo teste passou isoladamente nos dois conjuntos e no conferidor oficial do refinamento, que aprovou 5.072 de 5.088 testes, com 16 pulados e zero falhas ou erros. Build, espelho, vazamento e R1–R5 passaram. Se a falha de tempo voltar, investigue a variação no PC e preserve o limite do teste.

## A · Corrigir primeiro no PC

- **A12.1, alto (risco demonstrado no classificador e na inspeção do caminho de saída).** A fala por chamada trata “Quais detalhes você guardou?” como pública em voz.py. Para a resposta livre, janela.py decide se fala pelo texto do pedido. Substitua a inferência por uma autorização explícita de saída audível para respostas com origem pública conhecida. Simule um retorno de memória fictício com pergunta livre e verifique que só a tela o recebe, inclusive ao pedir repetição. Leia o relatório para as evidências e limites. Suspenda a recomendação de instalar ou juntar a parte de voz até corrigir.
- **A12.2, médio.** A instrução pedagógica “Clique no gráfico para interpretar os dados” é interpretada como tarefa de tela e, na fila, recusada. Preserve o portão, diferencie pedido de tela de linguagem didática e acrescente regressão para ambos.
- Pedidos anteriores do Flavio: tirar a faixa branca do topo e acertar o status “Pronto: pode me chamar” quando a voz não estiver instalada. Teste com substitutos, sem microfone nem ações reais na tela.

## B · Auditoria das atualizações da 011

Compare **b2a4d2e27a0126c740afaf0dd696678ccf898e0e** com **aef0edeea2f7c97fd3d483722c471d8f29aa818e**. Use a ponta de codex/rodada-011 para consultar a passagem e as imagens. Inclua a preparação explícita do SDK no workflow na ponta da 011. Audite a exigência de toque, cancelamento, retorno do segundo plano, atualização do mesmo pacote, permissões e o CI Android. Na Universidade, verifique a sessão 2027, teclado, referência da M01.U03, cache e progresso por origem. Só aponte. Universidade 1.7 e Android 0.30 (30) estão em código. QUANTUM 1.8 e TEIA 1.0.

## C · Grande atualização e decisões

Use as [prioridades para as ferramentas atuais](../../evolucao.md#prioridades-para-aprimorar-as-ferramentas-atuais). Após A12.1 e A12.2, compare a versão anterior e a candidata em pedidos comuns digitados e falados. Meça latência até a primeira resposta útil e até o fim, acerto de intenção, escolha de ferramenta, repetições de fala, interrupção e ações indevidas. Use simulações e áudio fictício no escopo autorizado. Registre o que só pode ser comprovado em aparelho real. Encaminhe à 013 os casos de celular, fila, cancelamento e retomada.

Trate segurança e dados sensíveis como critério de aceite. Para A12.1, simule conteúdo de origem pública, privada e desconhecida, inclusive em repetição e em pedido indireto. Verifique o destino de cada saída e exija zero exposição audível indevida. Nos demais caminhos tocados, confira com dados fictícios se a recusa e o cancelamento conservam o portão e o freio, se não há gravações ou envios indevidos e se pedidos legítimos continuam funcionando. Encaminhe à 013 as provas equivalentes para o celular e a fila.

Depois das correções, escolha uma entrega de alto impacto do PC. Registre escopo, chance justificada e critério antes do código. Inclua melhoria visual verificável, imagens antes e depois com dados fictícios, testes, revisão de risco e avaliação das doze frentes. Rode ferramentas/conferir-tudo.ps1 e confira o CI do commit final. Registre o que mudou em HISTORICO.md, BACKLOG.md e docs/estado/. A unificação da Universidade exige verificar a migração e obter a decisão do Flavio sobre o botão Estudar do PC. Compare habilidades dos assistentes com tarefas e critérios fixos. Encaminhe busca e comparação de modelos ao Gemini, com o lote, o orçamento e o critério de adicionar ou descartar, sem rodar modelos.

## D · Passagem

Entregue relatório e prompt de volta ao Codex 013 em docs/rodadas/012-claude/, e no GitHub no ramo autorizado. Abra PR em rascunho contra a base pendente, com seção Passagem, testes, decisões e links. Salve o prompt completo e inclua um prompt curto no chat em bloco de código, com modelo, esforço, agente, repositório, ramo, caminho e link no commit conferido. Peça leitura integral antes de editar, conferência do estado e início da rodada. Repita esta orientação no prompt seguinte.

## Limites

Custo zero. Use dados fictícios nos testes. A autorização permanente do Plano 7.0 permite implementar na própria frente e publicar e instalar versões prontas nos canais autorizados. Siga a governança de integração, incluindo a frase do Flavio quando aplicável. O bloqueio da voz em chamada permanece até corrigir e validar A12.1. Implantação da ponte, assinatura, ativação de digital e mudanças de contas ou permissões seguem as decisões específicas do Flavio. Sem treino da TEIA, modelos e serviços reais nos testes, avaliar_*.py, microfone ou ações reais na tela. Sem dados/, biblioteca/, notas/, dados_guardiao/ e .env. Arquivos governados que mudarem precisam de hash novo, aviso e revisão. Lembre o Flavio de voltar o repositório a privado por volta de 01/01/2027.
