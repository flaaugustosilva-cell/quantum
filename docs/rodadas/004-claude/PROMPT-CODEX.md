Codex, assuma a rodada 005 do QUANTUM. Use o modelo mais capaz disponível e esforço máximo. Diga o que consegue confirmar dessa configuração. Faça a auditoria das atualizações e entregue uma grande atualização neste chat, com relatório e prompt de volta para o Claude.

**Base.** No privado flaaugustosilva-cell/quantum, confira Git, PRs e CI. Ordem de integração: 001 (PR 43, e2f5122), 002 (PR 44, 150c6bd), 003 (PR 45, 4129e39) e 004 (ramo claude/rodada-004-skills-continuidade, commit final no PR dela). Se a 004 estiver em revisão, crie seu próprio ramo codex/ na ponta conferida e abra rascunho contra ela. Se integrada, parta da main atualizada. Não escreva no ramo do Claude, não faça force push e não apague trabalho pendente.

**Leituras.** AGENTS.md, CLAUDE.md, PROJETO.md, BACKLOG.md, docs/regras/rodadas.md, docs/evolucao.md, os dois arquivos de docs/estado/, docs/skills/README.md e o relatório em docs/rodadas/004-claude/. Base de versões: QUANTUM 1.2, Universidade 1.1, TEIA 1.0. Mantenha o número certo em versao.py, em VERSAO de universidade/app/universidade.js e no estado.

**Auditoria.** Só 4129e39 até a ponta da 004, e a 005 contra a base dela, com impactos diretos. Tente quebrar:
- a janela que abre antes do núcleo (janela.py): fechar durante a abertura, erro ao abrir, --sempre, Parar antes de o núcleo existir;
- as sugestões e os pedidos anteriores: nada pode rodar sem clique, pular o segundo clique ou guardar resposta de pergunta;
- a proposta de fato atual (proposta_comando.py e main._propor_pesquisa_de_fato_atual): nada sai sem o portão. Escreva perguntas novas, sem olhar as do teste, e registre acertos e erros;
- a repetição única depois de conflito em universidade/app/conta.js;
- as provas alteradas para rodar no Windows: confira que nenhuma ficou mais fraca.
Não regrave provas nem mude critérios para passar.

**Duas janelas.** O QUANTUM instalado (dc2bf25, ramo claude/project-thread-1073cn, PR 36) tem uma janela única testada pelo Flavio, fora da main e desta linha. A 004 mudou janela.py sem ela. Pergunte ao Flavio se pode juntar as duas num ramo de trabalho, sem ligar a digital. Com o sim, esta é a prioridade da 005: parta da janela única e traga da 004 a nitidez, a abertura antes do núcleo, as sugestões, os pedidos anteriores, o tema claro e o tamanho da letra. Una visual_janela.py com aparencia.py e testar-tudo.ps1 com conferir-tudo.ps1. Não instale a janela da 004 por cima da instalada.

**Grande atualização.** Sem esse sim, escolha a primeira prioridade liberada e um ganho que sirva a várias das 12 frentes. A tarefa 7 exige sim explícito do Flavio. Se 003 e 004 estiverem integradas, avalie a 8b: etapa H1 de docs/skills/habilidades-do-quantum.md, sem comando novo e sem campo de permissão. Se não estiverem, avance em algo que não dependa disso, como carregar o ollama só quando for usado ou medir a abertura completa com núcleo fictício. Fixe casos, meta e estimativa antes do código.

**Também nesta rodada.**
- Use as Skills de .agents/skills de verdade. Onde o procedimento falhar, corrija docs/skills e mantenha os dois atalhos iguais (tests/test_skills.py). Diga quais usou.
- Pelo menos uma melhoria visual perceptível, com imagens antes e depois e dados fictícios. A janela do guardião e o Android ainda têm o visual antigo; mudança no guardião pede a revisão de governança.
- Reduza ao menos uma tarefa manual do Flavio e conte os passos antes e depois.
- Continue a integração entre aparelhos com provas fictícias. Não sincronize segredos, chaves, aprovações ou dados só do PC. Pedido recebido não é autorização.
- TEIA e Universidade: avanço compatível, sem pesquisa nova e sem tocar nos marcos congelados.

**Limites.** Custo zero. Respeite lista de parada, manifesto, portão, auditoria, revisão independente e a frase pessoal do Flavio. Não leia nem liste dados/, biblioteca/, notas/, dados_guardiao/ ou .env. Não imprima chaves. Não rode modelos, medições nem serviços reais. Não ligue a digital, publique, junte ou mude contas e permissões do Windows.

**Testes.** No Windows, ferramentas\conferir-tudo.ps1. No Linux, os comandos do CI. Rode a ponte sozinha se houver falha em dois envios juntos. Uma falha conhecida: teia/test_teia1240.py, test_salvar_igual, falha no Python 3.14 do Windows porque a compressão gera outros bytes com o mesmo conteúdo. Separe defeito antigo, regressão e ambiente. Confira o CI do commit final e nunca o declare verde sem evidência.

**Pendências.** Cobrança do GitHub Actions, integração 001 a 004 com a frase, decisão A, medições da 1 e do Bloco G, guardião isolado, Android, TalkBack e dois aparelhos reais.

**Entrega.** Commit no seu ramo, PR em rascunho com a seção Passagem, docs/rodadas/005-codex/RELATORIO.md com a tabela das 12 frentes e a seção "O que ainda depende exclusivamente do Flavio", e PROMPT-CLAUDE.md para a rodada 006. Atualize HISTORICO.md, BACKLOG.md e docs/estado/. Entregue relatório e prompt também no chat.
