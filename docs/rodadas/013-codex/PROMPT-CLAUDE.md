**Modelo e esforço:** Claude Code com Sonnet, esforço médio para memória contextual e preferências. Use esforço alto para seleção de contexto, privacidade da voz e integração de governança, com Opus na revisão independente só de leitura.

# Claude Code · Rodada 014 · Memória contextual e preferências no PC

Repositório `flaaugustosilva-cell/quantum`. Leia este prompt inteiro antes de editar. Leia `AGENTS.md`, `CLAUDE.md`, `PROJETO.md`, `BACKLOG.md`, `docs/regras/rodadas.md`, `docs/evolucao.md`, os dois arquivos de `docs/estado/`, o [relatório da 013](RELATORIO.md) e a [linha de base](LINHA-DE-BASE.md). O relatório e o estado da 013 descrevem a situação no encerramento daquela rodada. Confira os refs e a instalação novamente antes de agir.

## Estado conferido

| Item | Situação na revisão da passagem |
|---|---|
| **`main` e QUANTUM 1.9** | `main` local e `origin/main` em `bf7e5a723cf3872bb649bfda434b1364e9afeb6a`. Esse commit incorporou o histórico da 012 em `85163b8`. O PR #57 aparece fechado, e a ancestralidade no Git confirma a integração. O CI 515 da `main` passou. |
| **Cópia instalada** | O atalho **QUANTUM** chama `janela.py` na pasta `QUANTUM-1.5`. Nessa pasta, o HEAD é `85163b8` e `versao.py` declara 1.9. A janela e a voz da cópia instalada ainda precisam do teste do Flavio. |
| **PR #58, auditoria** | Rascunho aberto em `680ea846779c961044e41880ec38ce8491efcfc2`, no ramo `claude/auditoria-ctypes-codificacao`, com base em `claude/rodada-012`. CI 514 passou. Essa ponta ainda está fora da `main`. O PR altera arquivos governados. Para integrar, falta executar o verificador na ponta que será integrada e o Flavio digitar uma nova frase para aquele commit. |
| **Rodada 013** | O commit de implementação `505195464d03c908dc7e9199f979c25203e8f0f7` está em `codex/rodada-013`, na árvore local `Q013`. A Universidade 1.8 e o Android 0.31 dessa rodada seguem locais. A base técnica comum da 013 e da `main` conferida é `ed63887`. A diferença entre essa base e a `main` era documental nos arquivos do produto conferidos. |

[PR 57](https://github.com/flaaugustosilva-cell/quantum/pull/57) · [CI da main](https://github.com/flaaugustosilva-cell/quantum/actions/runs/52632085531) · [PR 58](https://github.com/flaaugustosilva-cell/quantum/pull/58) · [CI da auditoria](https://github.com/flaaugustosilva-cell/quantum/actions/runs/52622310424)

Crie `claude/rodada-014` em árvore própria a partir da ponta local conferida de `codex/rodada-013`, preservando o trabalho dos apps e a sequência das rodadas. Se a `main` mudou depois desta conferência, compare a ancestralidade e os arquivos afetados antes de escolher a base. Preserve `Q012` e o ramo do PR #58. A auditoria segue pelo PR próprio. A 014 pode avançar enquanto o PR #58 aguarda a nova frase do Flavio para a ponta correspondente. Confira se o PR #58 ainda aponta para a base antiga. Qualquer mudança de alvo do PR segue a autorização de integração que o Flavio der.

## Primeiro, confirme as duas pendências

1. **Auditoria do PR #58.** Confirme a ponta, o CI e o estado da revisão. Trate a validação já registrada como evidência daquela ponta. Reserve a execução do verificador que pede a frase para o fluxo de integração com o Flavio. A frase usada para juntar a 012 pertence ao commit daquela rodada.
2. **Teste da 1.9 instalada.** O Flavio abre o atalho **QUANTUM**, confirma que a janela carrega na versão 1.9 e faz um teste curto de voz com frases fictícias. Primeiro, confira se a chamada indica “Pronto” quando fica disponível e se uma pergunta pública simples, como a hora, é falada. Em seguida, confira que uma resposta fictícia de origem privada ou desconhecida fica na tela, inclusive ao pedir “repita”. Registre o resultado informado pelo Flavio. Até recebê-lo, mantenha a janela e a voz da instalação como **teste manual pendente**. Faça as provas da 014 com substitutos de voz, sem usar o microfone.

## Auditoria das atualizações

Compare `ed63887` com `5051954` para auditar as alterações funcionais da 013 e seus impactos diretos no Android, na Universidade e na fila. Use o relatório para distinguir testes executados de testes escritos. Encaminhe os achados dos apps ao Codex 015. Na frente PC, reproduza com dados fictícios a diferença entre “Clique no gráfico para interpretar os dados” e a mesma frase seguida de “e toque em Enviar”. Preserve a aula como conversa e a recusa de ordens de tela na fila. A deduplicação entre abas ou após recarregar depende da ponte e da fila compartilhadas. Leve essa decisão ao Flavio. Mantenha as aprovações obrigatórias.

## Grande atualização

Trabalhe na frente do QUANTUM no PC. Priorize seleção de memória contextual e uso de preferências já disponíveis. Use fatos e histórico fictícios e compare na base e na candidata: recuperação relevante, ausência de contexto quando falta evidência, não exposição de conteúdo privado em chamado de voz ou destino externo, e recuperação após falha. Defina os casos e critérios antes de implementar. Preserve o portão, o guardião, a proveniência e as regras atuais de persistência. Criar ou apagar novos fatos e preferências pela tarefa 13 exige decisão específica do Flavio.

## Continuidade do Plano 7.0

1. Aprendizado do QUANTUM ficou **não medido**. Use os casos públicos E01–E03 como referência separada de qualquer lote reservado.
2. Autonomia ficou **não medida**. A 013 conferiu 2/2 no par aula/ordem curta e 7/7 no manipulador simulado da fila.
3. Dependência externa ficou **não medida**. Recuperar uma cópia do app é local, e a fila continua dependente da ponte e da confirmação no PC.
4. As oito competências de desenvolvimento próprio e o nível geral ficaram **não medidos**. Nenhum lote reservado foi concluído.
5. Reutilize o modelo falso da 012, os casos de fila e a linha de base educacional. Registre minutos de adaptação e casos reaproveitados.
6. Registre a comparação técnica, perdas e próxima limitação. Na 013 ficaram pendentes deduplicação entre sessões, Playwright, testes Android, aparelho físico e verificação completa de R3.

## Limites e passagem

Custo zero, dados fictícios. Não leia nem liste `dados/`, `biblioteca/`, `notas/`, `dados_guardiao/` ou `.env` em nenhuma árvore, inclusive ao escolher suítes. Não execute `avaliar_*.py`, modelos ou serviços reais, microfone ou ações na tela. Sem treino da TEIA. O GitHub foi conferido como público. Preserve os limites vigentes de push, PR, publicação e instalação até uma nova autorização do Flavio.

Entregue relatório e prompt completo para o Codex 015, atualize os dois arquivos de estado e registre o que ficou pendente. No chat, inclua também um prompt curto em bloco de código com modelo, esforço, agente, repositório, ramo, caminho e link direto para o prompt completo no commit conferido, quando ele estiver disponível no remoto. Peça leitura integral antes de editar e repita essa orientação na passagem seguinte. Se o ramo ficar só no PC, forneça o caminho local e o commit.
