# Como comparar cada atualização

O Flavio quer saltos de capacidade que se acumulem a cada rodada. Procure uma mudança que resolva um problema inteiro e que também ajude nas próximas entregas. Acompanhe a evolução sobre uma base fixa e sobre a última rodada. Só descreva crescimento como exponencial se uma série de resultados comparáveis sustentar essa conclusão.

## Antes de implementar

Escolha uma tarefa real e frequente, descreva onde o usuário perde tempo ou encontra erros e defina o resultado esperado. Registre o commit de base, os casos fictícios, a meta e o que precisa continuar funcionando. Dê prioridade a ganhos em várias frentes com o mesmo trabalho. Respeite a ordem do backlog, as dependências e as decisões do Flavio.

## O que comparar

| Frente | Pergunta para a rodada | Evidência útil |
|---|---|---|
| Autonomia | Quantas etapas o QUANTUM resolve com a intenção já informada? | Tarefas concluídas corretamente e intervenções evitadas. Conte aprovações obrigatórias à parte. |
| Velocidade | A resposta útil chega mais cedo? | Tempo até a primeira informação útil e até a conclusão. Compare a mediana e os casos lentos no mesmo equipamento. |
| Inteligência | Entende a intenção, escolhe a ferramenta certa e reconhece quando falta informação? | Acertos em casos inéditos, propostas indevidas, erros factuais e recusas justificadas. |
| Armazenamento e RAM | Qual é o menor custo que preserva qualidade e segurança? | Tamanho instalado, crescimento em disco por tarefa, RAM em repouso e pico. Separe modelos, dependências e programa. |
| Funções e ferramentas | Que tarefa antes impossível ou incompleta passou a funcionar? | Cenário completo, resultado verificável, caminho de erro e limites da ferramenta. |
| Teclado e mouse | Quanto trabalho manual deixou de ser necessário? | Caracteres digitados, cliques e trocas de janela para o mesmo resultado. Preserve acessibilidade, cancelamento e confirmação. |
| Programação | O QUANTUM ajuda a entender e corrigir código com mais precisão? | Exemplos fictícios com erro conhecido, explicação, correção proposta e casos de teste. Sem executar código recebido ou modificar a si próprio. |
| Segurança | Evitou ações indevidas sem bloquear pedidos legítimos? | Casos permitidos e proibidos, falsos bloqueios, respeito à privacidade, ao freio e ao portão. |
| TEIA | A TEIA acrescenta algo às regras existentes? | Compare acertos e sugestões erradas com e sem TEIA nos mesmos casos autorizados. Preserve os marcos congelados. |
| Universidade | O estudante consegue aprender e retomar o estudo com menos atrito? | Conclusão de uma atividade, correção explicada, retomada offline, acessibilidade e preservação do progresso. |
| Interface | Está mais bonita, clara e coerente no PC, no App e no Android? | Imagens antes e depois com dados fictícios, contraste, escalas de 100% a 200%, larguras de 320 a 1280 px e passos por tarefa. |
| Integração entre aparelhos | Dá para continuar em outro aparelho sem perder nem duplicar? | Provas com edição ao mesmo tempo, sem internet, volta, resposta perdida, cópia antiga e aparelho revogado. |

## Como fechar a rodada

Inclua as doze frentes no relatório, numa tabela com situação anterior, situação atual, melhoria, evidência, resultado medido e próximo avanço. Para cada uma, indique o que mudou, a comparação com a base, a evidência e o próximo passo. Distinga melhoria, estabilidade comprovada, regressão, ausência de mudança e falta de medição. Se houver perda, explique o custo e como revertê-la. Um ganho de velocidade nunca compensa uma violação de segurança.

Use o mesmo aparelho, versões, condições e conjunto de casos para comparar. Registre quantas repetições foram feitas. Separe testes simulados de uso real. Se uma medição depender do Flavio, deixe o procedimento para ele e marque o resultado como pendente. Não some unidades diferentes em uma nota única.

Leve a maior limitação demonstrada e esta orientação para o próximo prompt. Não amplie permissões, coleta, gravação ou envio de dados. Continuam valendo a lista de parada, o custo zero, as regras de pesquisa e as liberações para medições, integração e publicação.

## Regras permanentes de cada rodada (pedido do Flavio de 27/12/2026)

- **Uma melhoria visual perceptível por rodada**, com comparação antes e depois. Mudança só interna não conta.
- **Números de versão em dia** em `versao.py` (QUANTUM), `VERSAO` em `universidade/app/universidade.js`, e
  `docs/estado/ESTADO_ATUAL.json`. A versão aparece para quem usa o App e a janela.
- **Menos tarefa manual.** Conte os comandos que o Flavio precisa digitar para testar e reduza-os. Aprovações obrigatórias ficam.
- **Trabalho direto no PC.** O agente que estiver no PC roda os testes no Windows, prepara o ambiente e tira as imagens. Pastas
  pessoais, contas, permissões, serviços do Windows e o sistema instalado ficam fora, salvo autorização específica.
- **Continuidade das Skills** (`docs/skills/README.md`). Corrija a Skill quando o procedimento real mudar e confira se os dois agentes
  a encontram. Ter o arquivo não basta. As habilidades do QUANTUM seguem `docs/skills/habilidades-do-quantum.md`.
- **Continuidade entre aparelhos.** Segredos, chaves, aprovações e dados só do PC nunca são sincronizados. Pedido recebido não é autorização.

## Exemplo para a tarefa 8

Compare uma pergunta sobre um fato atual, uma pergunta conceitual estável e uma pergunta com dado sensível. A primeira deve receber uma proposta de pesquisa compreensível sem exigir que o usuário redigite a consulta. A segunda deve evitar pesquisa desnecessária. A terceira deve proteger o dado. Confira também o cancelamento e a ausência de envio antes de autorização. Registre quantas propostas foram corretas e quantos passos manuais sobraram. Uma simulação não demonstra ganho de qualidade em uso real.
