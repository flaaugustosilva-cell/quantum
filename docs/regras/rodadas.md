# Rodadas de auditoria e atualização

Decisão do Flavio em 27/12/2026. A unidade de trabalho passa a ser **uma grande atualização por chat**.
A rodada 001 é do Codex, a 002 é do Claude, a 003 volta ao Codex e assim por diante.
A alternância é entre responsáveis pelo desenvolvimento. O revisor independente não consome a vez do próximo agente.

## Diretrizes do Flavio de 28/12/2026: um agente por vez, cada um na sua frente

Valem a partir da rodada 010. Onde outro texto deste arquivo ou um prompt antigo disser o contrário sobre
divisão de tarefas ou ordem, valem estas. As regras de segurança e as proibições não mudam.

1. **Um agente por vez.** Codex e Claude Code nunca trabalham ao mesmo tempo.
2. **Frente fixa de cada um:**
   - **Claude Code:** só o QUANTUM no PC (núcleo, guardião, voz no PC e entendimento dos pedidos em linguagem comum).
   - **Codex:** só a Universidade e os apps (celular e web).
   - **Gemini:** a TEIA. Claude Code e Codex não desenvolvem nem treinam a TEIA; só mantêm funcionando a ligação
     que já existe. O que um prompt pedir sobre a TEIA ou sobre comparação de modelos de IA fica anotado para a
     frente do Gemini, sem execução.
3. **Rodadas alternadas:** 010 Claude Code, 011 Codex, 012 Claude Code, e assim por diante.
4. **Ordem de cada rodada, a partir da 011:** (a) corrigir na própria frente o que o outro apontou; (b) auditar o
   que o outro fez; (c) fazer a próxima atualização da própria frente; (d) encaminhar as tarefas ao outro.
5. **Auditoria só das atualizações:** o que mudou entre o commit de partida e o final da rodada anterior, e o
   impacto direto. Quem audita só aponta o problema; o dono da frente corrige na vez dele. Cada achado traz
   gravidade, arquivo, como reproduzir, impacto e correção sugerida. **Achado crítico ou alto:** avisar o Flavio
   no chat e não instalar nem recomendar juntar essa parte até a correção.
6. **Frente do outro ou parte usada pelos dois** (como a ponte): não mexer. Anotar no relatório e, nas partes
   comuns, perguntar ao Flavio antes.

As doze frentes, a melhoria visual e as versões em dia continuam, cada agente dentro da sua frente; o que for da
frente do outro aparece no relatório como encaminhamento, sem mudança.

## Modelo, esforço e economia (decisão do Flavio de 28/12/2026, a partir da rodada 011)

O processo de programação deve ser o mais eficiente e econômico possível em tokens e em limite de uso, no Codex e
no Claude Code. Isso não corta testes, auditoria, revisão obrigatória nem regra de segurança.

1. **Todo prompt de rodada começa pela linha "Modelo e esforço"**, com o modelo e o esforço que aquelas atividades
   pedem e o motivo. Escolha o mais barato que dê conta com segurança; suba só na parte que precisa (o que é
   autorizado, gravado ou enviado) e volte depois.
2. Substitui "o modelo mais capaz e esforço máximo" onde esse texto ainda aparecer, inclusive em prompts antigos.
3. Para gastar menos: ler o relatório e o prompt da vez, não o histórico inteiro; procurar nos arquivos grandes em
   vez de abri-los inteiros; testes dirigidos durante o trabalho e a suíte completa e o conferidor no conjunto
   final; subagente só para a revisão obrigatória.

## Abertura

1. Leia `AGENTS.md`, `CLAUDE.md`, `PROJETO.md` e `BACKLOG.md`. Confira
   `docs/estado/ESTADO_ATUAL.json` e `CONTEXTO_ATIVO.md`. Siga os caminhos de `rodada` para ler
   o relatório e o prompt anteriores. Confira no Git e no PR privado o que foi realmente incorporado.
   Uma revisão, pergunta ou retomada da mesma rodada conserva o número e o responsável.
2. Use o modelo e o **esforço** indicados no começo do prompt da rodada (seção "Modelo, esforço e economia").
   Diferencie a configuração pedida da que puder confirmar. Se o chat não puder trocá-la, avise e
   prossiga com o melhor disponível, sem contratar serviço ou gerar gasto extra.
3. Compare o ramo, a base, as mudanças locais e a versão. Crie ramo próprio a partir da `main` atualizada.
   Se o pacote anterior ainda estiver em revisão, a passagem e o histórico são uma dependência.
   Preserve o ramo do outro agente e crie o seu a partir do último commit conferido daquele ramo.
   Abra o novo PR em rascunho contra o ramo anterior e registre a dependência. Depois da integração
   anterior, confira a base, redirecione o PR para a `main` e repita a validação. Não integre as
   pendências por outra via. Se a rodada anterior for recusada, reconcilie o histórico com o Flavio
   antes de avançar o número.

## Versões dos produtos

A rodada 001 reinicia a contagem em **QUANTUM 1.0, TEIA 1.0 e Universidade 1.0**.
A integração da 001 mantém esses números. Registre cada versão em `docs/estado/ESTADO_ATUAL.json`.
Preserve as versões históricas, os marcos de pesquisa da TEIA e os identificadores técnicos do App.

## Auditoria das atualizações

- Audite somente as atualizações. Compare a revisão recebida com sua base e as novas mudanças com o
  ponto de partida da rodada. Registre os commits, os arquivos alterados e o resultado da revisão.
- Verifique as mudanças de comportamento, privacidade, segurança e compatibilidade. Consulte código
  inalterado apenas para verificar impactos diretos. Deixe áreas sem relação com a atualização fora do escopo.
- Aplique testes direcionados e mantenha as verificações automáticas obrigatórias de regressão e CI.
  Uma auditoria geral requer pedido expresso do Flavio.
- Use provas reproduzíveis e dados fictícios. Rode a auditoria local R1–R5, a suíte Python e as verificações
  aplicáveis dos demais componentes do CI. Diferencie inspeção de código, teste simulado, ensaio no aparelho
  e medição de qualidade. Para cada lacuna registre motivo, impacto e como verificar. Preserve as proibições
  sobre pastas pessoais, segredos, rede, modelos, medições e ações no PC.
- Classifique os achados por gravidade e impacto, com evidência e localização. Separe defeitos já existentes,
  regressões e hipóteses. A auditoria de desenvolvimento não substitui a revisão independente. Nunca altere uma regra ou uma prova para disfarçar uma falha.

## Atualização no mesmo chat

Escolha um objetivo de alto impacto a partir da auditoria e da primeira prioridade liberada no backlog.
Combine correções, melhorias e tarefas relacionadas numa entrega que faça diferença para o uso ou a manutenção.
Antes de implementar, defina escopo, dependências, estimativa e critérios de aceitação. Faça as alterações
em passos verificáveis, com testes de regressão, no mesmo ramo. Complete o que estiver liberado mesmo que
outro item dependa do Flavio. Respeite a lista de parada, o orçamento de tentativas e o limite de custo.

Faça uma revisão independente de leitura nas mudanças de risco, conforme `CLAUDE.md`. Registre os
achados e a correção de cada um. Indique o revisor efetivo e qualquer revisão exigida ainda pendente.
Atualize os hashes dos arquivos governados no manifesto. Rode a suíte completa no conjunto final,
confira o diff e o estado do Git. Mantenha os requisitos de CI, verificador no Windows, frase pessoal
do Flavio, decisão de junção e permissões de publicação. Uma grande atualização não amplia a autonomia do QUANTUM.

Cada rodada segue as doze frentes e as regras permanentes de `docs/evolucao.md`, com pelo menos uma melhoria visual
perceptível e as versões em dia nos produtos. As Skills de `docs/skills/` dão o procedimento, sem conceder permissão.

## Encerramento obrigatório

Entregue os dois arquivos a seguir **sem esperar outro pedido**, no ramo da rodada, em português simples.
Mantenha o histórico anterior. Use o número com pelo menos três dígitos e o autor em minúsculas.

1. `docs/rodadas/NNN-autor/RELATORIO.md`. Inclua objetivo e resultado, autor e configuração, data, versão,
   base e ramo, auditoria das mudanças e impactos diretos, gravidade e evidências, mudanças e arquivos, justificativas,
   testes com comandos, contagens e falhas, revisão, riscos, itens adiados, como testar e voltar atrás,
   decisões do Flavio, situação de integração e próxima prioridade. Identifique a base no Git e informe
   o hash final no PR e no chat após o commit.
2. `docs/rodadas/NNN-autor/PROMPT-DESTINO.md`. Escreva o prompt pronto para copiar no outro agente.
   Comece pela linha de modelo e esforço necessários, nomeie o destinatário e a próxima rodada, inclua base, ramo,
   versão, leituras, evidências, testes, restrições, pendências, ação do Flavio e critérios para a próxima
   grande atualização. Exija auditoria das atualizações e entrega de relatório e prompt de volta.

Atualize `HISTORICO.md`, o backlog e os dois arquivos de estado. No JSON, `rodada` contém
`numero`, `autor`, `proximo`, `relatorio` e `prompt`. Verifique com `python -m unittest tests.test_rodadas`.
No PR em rascunho, mantenha a seção **Passagem** com links para os dois arquivos, estado e números.
No chat, resuma o resultado e as limitações, forneça os links e o prompt completo em bloco de código.

### Prompt curto para iniciar a próxima rodada

Ao final de cada rodada, salve o prompt completo na pasta da rodada e no GitHub, no ramo autorizado.
Além das entregas acima, inclua no chat um **prompt curto** em bloco de código separado, pronto para copiar
e colar sem edição. Comece pelo modelo e esforço necessários e nomeie o agente e a próxima rodada.
Indique repositório, ramo, caminho e link direto para o prompt completo no commit conferido. Peça ao agente
que leia integralmente o arquivo antes de alterar o código, confira o estado atual, siga todas as diretrizes
e inicie a rodada. Repita esta orientação no prompt completo seguinte. Se o envio estiver bloqueado, informe
o impedimento e o caminho local, sem inventar um link ou anunciar a passagem como concluída.

Se algo impedir o fechamento, documente o progresso e o bloqueio, sem anunciar conclusão ou avançar a vez.
O Flavio inicia o próximo chat. Não há disparo automático nem envio a outro serviço.
