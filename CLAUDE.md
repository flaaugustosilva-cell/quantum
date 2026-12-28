# Instruções para o Claude Code

Antes de qualquer tarefa, leia:

1. `PROJETO.md` — regras obrigatórias, arquitetura e fluxo de trabalho (inteiro).
2. `BACKLOG.md` — a tabela "Ordem única de trabalho" e quem faz o quê (inteiro; é curto).
   Os detalhes das tarefas, as ideias e as trilhas ficam em `BACKLOG-REFERENCIA.md`:
   **não leia inteiro**. Rode `grep -n "^#" BACKLOG-REFERENCIA.md` e leia só a seção
   da tarefa atual.
   As tarefas já concluídas ficam em `HISTORICO.md` (leia só se precisar do contexto).
3. Arquivos de código grandes (`compreensao.py`, `main.py`): use `grep` e leia só o trecho.
4. `ARQUITETURA.md` (tabela de arquivos e comandos) e `LIMPEZA.md` (scripts e classe B):
   **não leia inteiros**; use `grep -n "<arquivo>"` e leia só a linha que a tarefa toca.
5. Leia [o fluxo de rodadas](docs/regras/rodadas.md), os dois arquivos de `docs/estado/` e
   o relatório e o prompt indicados no campo `rodada` do JSON.

O Codex (ChatGPT) lê o `AGENTS.md`, que aponta para este arquivo: as regras valem igualmente para ele (U1, 12/12/2026).
A Universidade Pessoal é desenvolvida só em `universidade/` (fonte única; ver `AGENTS.md`, seção "Universidade").

Desde 27/12/2026, Codex e Claude alternam a responsabilidade. Cada chat de atualização inclui auditoria
somente das atualizações, uma grande atualização, testes, relatório e prompt para o outro agente. Use o modelo e o esforço
indicados no começo do prompt da rodada (`docs/regras/rodadas.md`). Diga ao Flavio a configuração recomendada e as limitações conhecidas.

Resumo das regras mais importantes (os detalhes estão no `PROJETO.md`):

- Trabalhe em uma rodada por vez, em ramo próprio. Agrupe tarefas relacionadas até uma entrega verificável.
- Toda mudança vem com testes `unittest`. Rode
  `python -m unittest discover -s tests -t . -v`
  antes do commit; todos precisam passar.
- Nunca use `eval`, `exec`, `subprocess` ou `os.system` no QUANTUM.
- Nunca coloque chaves ou tokens no código; nunca imprima `OLLAMA_API_KEY`, `GROQ_API_KEY` nem `TAVILY_API_KEY`.
- Não leia, altere nem apague `quantum_memory.jsonl`, `quantum_facts.json`, os
  backups deles nem nada dentro da pasta `dados/`.
- Não quebre as regras de privacidade descritas em "Regras que não podem
  quebrar" no `PROJETO.md`.
- Explique em português simples o que mudou e por quê. O Flavio está
  aprendendo a programar.
- Comece pela `main` atualizada e crie um ramo próprio. Para dependência de PR pendente,
  siga a regra de base explícita em `docs/regras/rodadas.md`.
- Ao terminar, registre a tarefa como feita no topo do `HISTORICO.md` (e tire-a do
  `BACKLOG.md` e do `BACKLOG-REFERENCIA.md`), faça o commit e
  envie o ramo com `git push -u origin <nome-do-ramo>`. O Flavio não é
  programador: faça esses passos de Git por ele.
- Documentação da tarefa (HISTORICO, BACKLOG, versão) vai no mesmo ramo. Rode a
  suíte completa uma vez antes do commit. Em tarefa que mexe em arquivo que
  governa o sistema ou em privacidade (incluindo `registro_casos.py` e seus pontos
  de integração no `main.py`, pela P5), faça uma revisão independente (subagente
  só de leitura), sem segunda rodada.
- O "pode juntar" do Flavio cobre código e documentação: depois dele, faça
  `git checkout main; git pull`, o merge `--no-ff`, a suíte e o push do `main`.
- **Antes de juntar (Etapa 02, 02.0, decisão do Flavio de 10/12/2026):** no ramo da tarefa, rode
  `ferramentas\verificar-antes-de-juntar.ps1`. Ele roda a suíte sem chaves e sem proxy, confere o
  número mínimo de testes e, se o ramo muda um arquivo do `manifesto_governanca.json`, só libera
  com a frase digitada pelo Flavio. Mudou arquivo que governa o sistema? Atualize o hash no
  manifesto no mesmo ramo (o `tests/test_020_governanca.py` mostra o valor novo) e diga isso ao Flavio.
- Tarefa só de documentação vai direto no `main`, com o diff mostrado antes do push, **exceto** arquivo
  do `manifesto_governanca.json` (inclui este `CLAUDE.md`, o `GEMINI.md`, `.claude/`, `PROJETO.md` e
  `docs/regras/`): esses vão em ramo, com revisão independente, hash novo no manifesto e verificador.
- **Fim de cada rodada**. Salve o relatório completo e o prompt pronto para o agente seguinte
  em `docs/rodadas/` e atualize o estado, conforme `docs/regras/rodadas.md`. Inclua os dois links
  na seção Passagem do PR privado. No chat, explique o resultado, limites e como testar e entregue
  o prompt em bloco de código, começando pela linha de modelo e esforço necessários.

- **Nunca leia nem liste a pasta `biblioteca/`** (arquivos pessoais do Flavio, só lidos pelo comando `biblioteca` do QUANTUM), nem a pasta `notas/` (textos que o Flavio manda o QUANTUM criar com `criar nota`, T29) nem a pasta `dados/`. Se precisar de um deles, peça ao Flavio.

## Estimativa de chance e persistência (decisão do Flavio, 28/10/2026)

Vale para o DESENVOLVIMENTO do QUANTUM (Codex e Claude). Para o QUANTUM em execução, vale só como proposta: ele pode sugerir caminhos alternativos, mas toda ação continua passando pelo portão de autorização. Esta regra não muda nenhuma regra de segurança.

1. Estimativa antes de implementar. Toda tarefa, ideia, ajuste ou melhoria nova começa com:
   - chance de dar certo, em faixa (ex.: "entre 60% e 80%");
   - impacto esperado (baixo, médio ou alto) e em qual habilidade do mapa;
   - o motivo, apoiado no histórico do projeto (HISTORICO.md, avaliacoes/, tentativas anteriores de tarefas parecidas) e nos riscos conhecidos.
   Isto é um julgamento calibrado, não um teste estatístico. Diga isso e diga quantos casos parecidos o histórico tem (poucos casos = faixa larga). Depois da medição, registre no HISTORICO.md a faixa prevista e o resultado real, para calibrar as próximas estimativas.
2. Chance baixa não é desistência. Se a chance for baixa (abaixo de 40%), não largue a ideia e não implemente às cegas: gere de 2 a 3 caminhos alternativos, estime cada um do mesmo jeito e proponha o de melhor chance. Continue gerando caminhos novos enquanto houver ideia plausível.
3. Travas que continuam valendo. Orçamento de 3 tentativas por via, com o critério de pronto fixado ANTES de medir e nunca mudado depois. Três reprovações na mesma via obrigam a trocar de via, não a repetir. A persistência troca de caminho; não repete o mesmo e não queima o limite do plano.
4. Quando parar e perguntar. Se todas as vias plausíveis esgotarem o orçamento, ou se o próximo caminho cair na lista de parada, pare e faça UMA pergunta curta ao Flavio com a recomendação. Isso não é desistir: é devolver a decisão a ele.
5. Tarefas de documentação e correções mecânicas só precisam de uma linha de estimativa.

## Autorização permanente do Flavio (25/10/2026)

Vale para o **desenvolvimento** do QUANTUM pelos agentes de código conforme o `AGENTS.md`. **NÃO vale** para o que o QUANTUM faz quando está
rodando: o portão de autorização no código continua exigindo a autorização explícita dele. O Flavio pode
revogar dizendo "volte a pedir autorização".

1. **Decisões de desenho (D1, D2...):** escolha a opção recomendada, registre a justificativa no doc e siga. Só
   pare se a decisão estiver na lista de parada ou se não houver recomendação clara com evidência.
2. **Juntar sozinho** (merge `--no-ff`, suíte, push do `main`, `HISTORICO.md` e `BACKLOG.md`) quando TODAS as
   condições valerem: suíte 100% passando; revisão independente sem achado crítico ou alto em aberto; a mudança
   NÃO está na lista de parada; a tarefa não depende de medição do Flavio.
3. **Lista de parada** (pare e faça UMA pergunta curta de sim ou não, com a recomendação): (a) permitir ao
   QUANTUM alterar arquivos, configurações ou processos (T29 em diante); (b) aprovar ou executar ações pela
   interface (T30 fase 2) ou rodar sem o Flavio presente (T32); (c) enfraquecer, remover ou contornar portão,
   privacidade ou auditoria, incluindo novos locais de gravação em disco feitos pelo código (como a P5) e novos
   destinos de rede; (d) chaves, segredos ou `.env`; (e) apagar dados; (f) revisão independente com achado
   crítico ou alto em aberto; (g) T28 ou qualquer coisa que faça o QUANTUM propor ou alterar o próprio código.
4. **Depende de medição do Flavio** (P4, S1 e semelhantes): implemente, rode a suíte, dê o comando exato e
   espere o resultado antes de juntar.
5. **Proibido sempre:** ler `dados/`, `biblioteca/`, `notas/` ou `.env`; imprimir chaves; rodar medição (`avaliar_*.py`) ou
   qualquer coisa com rede ou com modelo; force push; apagar ramo não juntado.

## Como começar a próxima rodada

No Claude Code, use o prompt da rodada anterior ou `/proxima`. No Codex, use o prompt deixado pelo
Claude. A seleção do modelo e do esforço depende da plataforma. As colunas antigas do backlog não
mandam trocar para um modelo inferior nem dividir o pacote em chats.

A revisão independente de risco continua obrigatória, uma vez, só para leitura. No Claude Code,
use `revisor-independente` (`.claude/agents/revisor-independente.md`, Opus), com o diff e o escopo.
No Codex, peça a um subagente independente a mesma revisão de leitura. Registre no relatório se a
revisão específica por Claude Opus exigida pela governança ainda faltar. Nenhum agente aprova por Flavio.
