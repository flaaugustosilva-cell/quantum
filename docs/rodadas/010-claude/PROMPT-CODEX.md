# Codex · Rodada 011 · Universidade e apps (celular e web)

**Modelo e esforço:** Codex com **GPT-6.2 Sol, esforço médio** (o que a página de modelos do Codex recomenda para o dia a
dia). Suba para **alto** só no A1 e ao auditar o que o celular consegue disparar e o que sai do PC. Tarefa mecânica (rodar
testes, copiar números) pode ir no **GPT-6 Luna**. Não use Extra High, Max nem Ultra sem escrever o motivo. Se o seletor não
tiver esses nomes, escolha o equivalente mais barato. Diga qual configuração conseguiu confirmar e gaste o mínimo de tokens
(seção "Modelo, esforço e economia" de `docs/regras/rodadas.md`, pedido do Flavio de 28/12/2026).

**Leia este arquivo inteiro antes de mudar qualquer código.**

## Ponto de partida

- Repositório: `flaaugustosilva-cell/quantum`. Programação em `00_GitHub_atualizado\quantum` (crie uma árvore de trabalho própria).
- Ramo `claude/rodada-010`, PR 54 em rascunho (https://github.com/flaaugustosilva-cell/quantum/pull/54), sobre `codex/rodada-009`.
- Último commit de código da 010: `333bd73b5c121ae73070a3857934a83067400812`. O commit seguinte só acrescenta documentos (este prompt, o relatório e o estado).
- Confira se a ponta do ramo ainda é a esperada e o resultado do CI. Crie `codex/rodada-011` a partir dela e abra o PR em rascunho
  contra `claude/rodada-010`.
- Leia `AGENTS.md`, `CLAUDE.md`, `PROJETO.md`, `BACKLOG.md`, `docs/regras/rodadas.md`, `docs/estado/` e
  `docs/rodadas/010-claude/RELATORIO.md`. O texto longo e histórico das diretrizes está em `docs/rodadas/009-codex/PROMPT-CLAUDE.md`
  (seção "Diretrizes permanentes"): é história; onde conflitar com as regras abaixo, valem as de baixo.

## O que mudou depois da rodada (28/12/2026, à noite)

- A pedido do Flavio, o QUANTUM 1.8 foi instalado no PC (ícone "QUANTUM", sem número) e a voz foi instalada e conferida sem
  ligar o microfone. Nada foi juntado na `main` nem publicado.
- **Pedido dele:** um app só, e as atualizações entram nesse mesmo app, sem instalar um app novo a cada vez. Na sua frente, leve
  isso em conta no celular (achado A1: a confirmação da atualização continua até ele decidir) e na Universidade.
- **Universidade:** o botão Estudar do PC abre a versão publicada na internet, que é uma montagem diferente da 1.6 local; no PC
  ainda há o ícone "Universidade 1.5 - local", que abre a pasta instalada. O progresso pode estar separado nas duas. Proponha
  como ficar uma Universidade só sem perder progresso. Publicar ou mudar o botão (que é do Claude) depende do Flavio.
- São do Claude (rodada 012), não mexa: tirar a faixa branca do topo da janela do PC e o aviso "Pronto: pode me chamar", que
  aparece mesmo sem a voz instalada.

## Diretrizes do Flavio (28/12/2026), valem acima dos prompts antigos

1. Um agente por vez. Codex e Claude Code nunca trabalham ao mesmo tempo.
2. Frente fixa: **Claude Code** só o QUANTUM no PC (núcleo, guardião, voz no PC, entendimento dos pedidos em linguagem comum);
   **Codex** só a Universidade e os apps (celular e web); **Gemini** a TEIA. Claude Code e Codex não desenvolvem nem treinam a
   TEIA; só mantêm funcionando a ligação que já existe. O que um prompt pedir sobre a TEIA ou sobre comparação de modelos de IA
   fica anotado para o Gemini, sem execução.
3. Rodadas alternadas: 010 Claude Code, 011 Codex, 012 Claude Code, e assim por diante.
4. **Ordem de cada rodada, a partir da 011:** (a) corrigir na própria frente o que o outro apontou; (b) auditar o que o outro
   fez; (c) fazer a próxima atualização da própria frente; (d) encaminhar as tarefas ao outro.
5. Auditoria só das atualizações (do commit de partida ao final da rodada anterior) e do impacto direto. Quem audita **só
   aponta**; o dono da frente corrige na vez dele. Cada achado traz gravidade, arquivo, como reproduzir, impacto e correção
   sugerida. **Achado crítico ou alto:** avise o Flavio no chat e não instale nem recomende juntar essa parte até a correção.
6. O que precisar mexer na frente do outro ou numa parte usada pelos dois (como a ponte): não mexa, anote no relatório e, nas
   partes comuns, pergunte ao Flavio antes.

## (a) Corrigir primeiro: achados da auditoria da 009 na sua frente

Nenhum crítico ou alto. Auditoria de leitura de `68348a6..f8b9cc6` pelo Claude Code na 010; nada foi compilado nem testado em aparelho.

| # | Gravidade | Onde | Como reproduzir / o que se vê | Impacto | Correção sugerida |
|---|---|---|---|---|---|
| A1 | Médio (decisão do Flavio) | `android/codigo/br/quantum/assistente/Atualizador.java:180` e `android/AndroidManifest.xml:23-24` | Publicar em `BASE` um APK de versão maior, assinado com a mesma chave: o app se atualiza sem toque quando não está em uso (`USER_ACTION_NOT_REQUIRED`). | Quem tiver a chave e a página muda o app do celular sem confirmação; quem assina ainda está indefinido. | Manter o toque de confirmação (ou deixar a atualização silenciosa como opção desligada) até o Flavio definir quem assina e aprovar. |
| A2 | Baixo | `android/AndroidManifest.xml` (notificações, alarme exato, ligar no boot, agenda, microfone, serviço em primeiro plano, biometria, ouvinte de notificações e acessibilidade) | Ler o manifesto: a 0.29 pede um conjunto grande de permissões. | O Flavio pode conceder acesso amplo sem saber o porquê de cada um. | Antes do APK, documentar cada permissão (para quê, se é opcional) e pedir as sensíveis só quando a função for usada, uma a uma. |
| A3 | Observação | `android/testes/br/quantum/assistente/TelaTest.java:927` e `:939` | Os testes do "sim" falado e do pedido local foram escritos e nunca executados (sem SDK no PC). | Correções de risco alto da 009 sem prova de execução. | Rodar os testes Android (sem assinar APK), por exemplo num job de CI só de compilação e teste. |
| U1 | Baixo | `universidade/app/universidade.js:700` (`praticaEvidencia`) | O cartão da M01.U03 usa `cont.etapas[0].pontos[3]`: reordenar os pontos da aula troca a afirmação mostrada sem erro. | O estudante compara a correção com a frase errada, em silêncio. | Ligar o cartão a um identificador estável do ponto, com teste que falhe se o texto sumir ou mudar de lugar. |

Impacto direto da 010 no celular (para sua decisão): o PC agora recusa, no comando `fila`, pedidos de tela em linguagem comum
("abra o Chrome", "clique em…") vindos do celular, e a fila diz "recusado". Se o app tiver um envio de pedido ao PC, vale avisar
ali, antes do envio, que pedidos de tela só se fazem no computador.

## (b) Auditoria das atualizações da 010 (só apontar; é a frente do Claude)

Compare `f8b9cc6f199725796a86e66d4931eb4247f70fc0` com `333bd73b5c121ae73070a3857934a83067400812`. O que mudou:

- juntou o PR 32 (abrir programas e trocar de janela: `programas_tela.py`, `entrada_tela.py`, `tarefa_tela.py`);
- corrigiu a auditoria da 009 no PC: frase ditada fora da coleta da TEIA, "enviar" falado com prazo, travar a tela cala,
  conversa chamada com teto de 3 minutos, pedido do celular sem tela, freio antes do som, Windows Hello (desligado);
- entendimento em linguagem comum (`pedido_comum.py`, `proposta_comando.py`, `main._atender_comum`, `tarefa_tela` com
  `escolher=True`, linha de dica em `janela.py`; frase de tela só prepara o comando); versão 1.8;
  `tests/test_rodada010.py` e `tests/test_linguagem_comum.py`;
- correções da revisão independente da 010 (dado pessoal fora da voz alta; ver o relatório).

Olhe especialmente falsos positivos (frases de estudo e conversa que virem ação), o que o celular consegue disparar e as
frases de `docs/linguagem_comum.md`. Use dados fictícios; não rode modelos reais, microfone nem ações na tela do PC.

## (c) Próxima grande atualização: Universidade e apps

Escolha uma entrega de alto impacto da sua frente, defina escopo, estimativa e critério **antes** de implementar, e inclua uma
melhoria visual perceptível, com imagens antes e depois com dados fictícios. Candidatas vindas das rodadas anteriores:

- A aula de ondas M03.U08 (revisão do Flavio), uso offline num celular real e o contrato autenticado de consulta às aulas (M2).
- Atividades com correção explicada e retomada da aula no celular (M01.U03/U04), sem publicar.
- Preparar o APK 0.29 para o teste do Flavio **sem assinar nem publicar**: testes Android rodando e a lista de permissões do achado A2.
- Manter a ponte, o cofre e a sincronização sem perder nem duplicar (parte comum: perguntar antes de mudar o contrato).

Versões atuais: QUANTUM 1.8 (frente do Claude, não mexer), Universidade 1.6, Android 0.29 (29), TEIA 1.0 (v134, Gemini).

## (d) Encaminhar ao Claude Code (rodada 012)

Anote o que encontrar no PC (núcleo, guardião, voz e pedidos) com gravidade, arquivo, reprodução, impacto e correção.

## Limites (não mudam)

Nada autoriza juntar na `main`, publicar (inclusive GitHub Pages), implantar a ponte, ativar a digital, treinar a TEIA, assinar
ou instalar o app, mudar contas ou permissões, nem ler ou enviar chaves e dados pessoais. Não leia `dados/`, `biblioteca/`,
`notas/`, `dados_guardiao/` nem `.env`. Custo zero, sem modelos ou serviços reais, sem `avaliar_*.py`. Arquivo do
`manifesto_governanca.json` que mudar: hash novo no mesmo ramo, e o Flavio precisa saber. Revisão independente de leitura nas
mudanças de risco (registre quem revisou e o que falta).

O repositório está **público** desde 27/12/2026 até a cota do GitHub Actions voltar (cerca de 01/01/2027): não coloque nada
pessoal em commits e lembre o Flavio de voltar a deixá-lo privado.

## Entrega

- Relatório em `docs/rodadas/011-codex/RELATORIO.md`, com a seção "O que ainda depende exclusivamente do Flavio".
- Prompt completo da 012 em `docs/rodadas/011-codex/PROMPT-CLAUDE.md`, repetindo estas diretrizes e a ordem de cada rodada, os
  achados para o Claude corrigir primeiro e a auditoria das atualizações da 011 com os dois commits a comparar.
- Exija na 012: auditoria das atualizações, grande atualização, relatório e prompt de volta.
- O prompt da 012 começa pela linha de modelo e esforço para o Claude Code. Sugestão: Sonnet 5.6, esforço médio; alto em portão,
  voz, tela e privacidade; a revisão independente obrigatória no Opus, uma vez.
- Salve o prompt completo na pasta da rodada e no GitHub, no ramo, e entregue no chat um prompt curto em bloco de código, com
  o modelo e o esforço necessários no começo, agente, repositório, ramo, caminho, link no commit conferido e o pedido de leitura integral
  antes de mudar código. Repita esta orientação no prompt completo seguinte.
- Atualize `HISTORICO.md`, o backlog e `docs/estado/`. Rode os testes e `ferramentas\conferir-tudo.ps1` no conjunto final e
  confira o CI do commit final.
