**Modelo e esforço:** Claude Code com Sonnet 5.6, médio. Alto para portão, voz, tela e privacidade. Uma revisão independente, só de leitura, com Opus.

# Claude Code · Rodada 012 · QUANTUM no PC

Leia este arquivo inteiro antes de mudar código. Repositório **flaaugustosilva-cell/quantum**, base **codex/rodada-011** com a revisão **codex/plano-7-independencia**. Confira se a base contém o Plano 7.0. Se a revisão ainda estiver pendente, registre a dependência e mantenha a integração sujeita ao verificador. Confira a ponta, o PR em rascunho, o CI e o estado antes de criar **claude/rodada-012** em árvore própria. Leia AGENTS.md, CLAUDE.md, PROJETO.md, BACKLOG.md, docs/regras/rodadas.md, docs/evolucao.md, docs/estado/ e o relatório desta rodada. Confirme o modelo e o esforço efetivos. Este é o ponto de partida, sujeito à decisão do Flavio de iniciar a rodada.

## Diretrizes

1. Um agente por vez. Codex e Claude Code nunca trabalham ao mesmo tempo.
2. Claude só o QUANTUM no PC, núcleo, guardião, voz e linguagem comum. Codex só Universidade e apps. Gemini só TEIA e avaliação/comparação de modelos. Claude e Codex mantêm a ligação existente com a TEIA; encaminham o trabalho de modelos ao Gemini.
3. Alternância 012 Claude, 013 Codex e assim por diante. Em cada rodada: (a) corrigir na própria frente o que o outro apontou; (b) auditar o outro; (c) fazer a grande atualização própria; (d) encaminhar o que encontrou.
4. Audite só atualizações e impactos diretos. Informe gravidade, arquivo, reprodução, impacto e correção sugerida. Achado alto ou crítico deve ser comunicado ao Flavio no chat e bloqueia a recomendação de integrar ou instalar a parte afetada.
5. Fora da própria frente, só aponte. Para trabalho em parte compartilhada, como ponte ou contrato, obtenha decisão do Flavio antes de alterar.

Aplique o [Plano Mestre 7.0](../../evolucao.md). Após priorizar A12.1 e A12.2, prepare a linha de base de independência com casos fictícios. Inclua as seis respostas no relatório e na passagem à 013. Preserve a lista de parada, inclusive T28.

## A · Corrigir primeiro no PC

- **A12.1, alto (risco demonstrado no classificador e na inspeção do caminho de saída).** A fala por chamada trata “Quais detalhes você guardou?” como pública em voz.py. Para a resposta livre, janela.py decide se fala pelo texto do pedido. Substitua a inferência por uma autorização explícita de saída audível para respostas com origem pública conhecida. Simule um retorno de memória fictício com pergunta livre e verifique que só a tela o recebe, inclusive ao pedir repetição. Leia o relatório para as evidências e limites. Suspenda a recomendação de instalar ou juntar a parte de voz até corrigir.
- **A12.2, médio.** A instrução pedagógica “Clique no gráfico para interpretar os dados” é interpretada como tarefa de tela e, na fila, recusada. Preserve o portão, diferencie pedido de tela de linguagem didática e acrescente regressão para ambos.
- Pedidos anteriores do Flavio: tirar a faixa branca do topo e acertar o status “Pronto: pode me chamar” quando a voz não estiver instalada. Teste com substitutos, sem microfone nem ações reais na tela.

## B · Auditoria das atualizações da 011

Compare **b2a4d2e27a0126c740afaf0dd696678ccf898e0e** com **aef0edeea2f7c97fd3d483722c471d8f29aa818e**. Use a ponta de codex/rodada-011 para consultar a passagem e as imagens. Inclua a preparação explícita do SDK no workflow na ponta da 011. Audite a exigência de toque, cancelamento, retorno do segundo plano, atualização do mesmo pacote, permissões e o CI Android. Na Universidade, verifique a sessão 2027, teclado, referência da M01.U03, cache e progresso por origem. Só aponte. Universidade 1.7 e Android 0.30 (30) estão em código. QUANTUM 1.8 e TEIA 1.0.

## C · Grande atualização e decisões

Depois das correções, escolha uma entrega de alto impacto do PC. Registre escopo, chance justificada e critério antes do código. Inclua melhoria visual verificável, imagens antes e depois com dados fictícios, testes, revisão de risco e avaliação das doze frentes. Rode ferramentas/conferir-tudo.ps1 e confira o CI do commit final. Registre o que mudou em HISTORICO.md, BACKLOG.md e docs/estado/. A unificação da Universidade depende de o Flavio escolher quando publicar e autorizar o botão Estudar do PC depois de verificar a migração. Compare habilidades dos assistentes com tarefas e critérios fixos. Encaminhe busca e comparação de modelos ao Gemini, com o lote, o orçamento e o critério de adicionar ou descartar, sem rodar modelos.

## D · Passagem

Entregue relatório e prompt de volta ao Codex 013 em docs/rodadas/012-claude/, e no GitHub no ramo autorizado. Abra PR em rascunho contra a base pendente, com seção Passagem, testes, decisões e links. Salve o prompt completo e inclua um prompt curto no chat em bloco de código, com modelo, esforço, agente, repositório, ramo, caminho e link no commit conferido. Peça leitura integral antes de editar, conferência do estado e início da rodada. Repita esta orientação no prompt seguinte.

## Limites

Custo zero. Use dados fictícios. Sem merge, publicação, implantação da ponte, instalação, assinatura, ativação de digital, mudança de contas ou permissões, treino da TEIA, modelos e serviços reais, avaliar_*.py, microfone ou ações reais na tela. Sem dados/, biblioteca/, notas/, dados_guardiao/ e .env. Arquivos governados que mudarem precisam de hash novo, aviso e revisão. A integração exige a frase do Flavio quando aplicável. Lembre o Flavio de voltar o repositório a privado por volta de 01/01/2027.
