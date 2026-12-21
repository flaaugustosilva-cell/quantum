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

O Codex (ChatGPT) lê o `AGENTS.md`, que aponta para este arquivo: as regras valem igualmente para ele (U1, 12/12/2026).
A Universidade Pessoal é desenvolvida só em `universidade/` (fonte única; ver `AGENTS.md`, seção "Universidade").

Desde 13/10/2026 o Gemini e o Claude Code programam o QUANTUM com os mesmos acessos e a mesma
autorização permanente (ver `GEMINI.md`). Quando programar, siga o fluxo abaixo. No início de cada
tarefa, diga ao Flavio qual modelo e esforço usar. Um chat por tarefa.

Resumo das regras mais importantes (os detalhes estão no `PROJETO.md`):

- Trabalhe numa tarefa por vez, num ramo próprio, nunca direto no `main` (exceto tarefa só de documentação, abaixo).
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
- Antes de começar, rode `git checkout main` e `git pull`, e crie o ramo da
  tarefa a partir do `main` atualizado.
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
- No final, diga em português simples (curto) o que mudou e quais comandos o
  Flavio deve rodar para testar.
- **Fim de cada tarefa:** o chat entrega ao Flavio o **prompt pronto do próximo
  chat**, em bloco de código: manda ler o `CLAUDE.md`, diz a próxima tarefa da
  "Ordem única de trabalho", o estado atual (ramo, commit do `main`, testes,
  versão), o que o Flavio ainda roda no terminal e a linha
  **"Modelo: ___; esforço: ___"**. O Flavio usa um chat por tarefa e o VS Code
  só como terminal; ele só copia e cola num chat novo.

- **Nunca leia nem liste a pasta `biblioteca/`** (arquivos pessoais do Flavio, só lidos pelo comando `biblioteca` do QUANTUM), nem a pasta `notas/` (textos que o Flavio manda o QUANTUM criar com `criar nota`, T29) nem a pasta `dados/`. Se precisar de um deles, peça ao Flavio.

## Estimativa de chance e persistência (decisão do Flavio, 28/10/2026)

Vale para o DESENVOLVIMENTO do QUANTUM (Claude Code e Gemini). Para o QUANTUM em execução, vale só como proposta: ele pode sugerir caminhos alternativos, mas toda ação continua passando pelo portão de autorização. Esta regra não muda nenhuma regra de segurança.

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

Vale para o **desenvolvimento** do QUANTUM pelo Claude Code e pelo Gemini (Antigravity). **NÃO vale** para o que o QUANTUM faz quando está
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

## Como começar cada tarefa

- Existe o comando **`/proxima`** (`.claude/commands/proxima.md`): faz a próxima tarefa aberta do `BACKLOG.md`.
- Existe o subagente **`revisor-independente`** (`.claude/agents/revisor-independente.md`, Opus, só leitura, sem
  Bash: o diff é colado na chamada); o `/proxima` o chama uma vez nas tarefas de risco.
- Esse é o jeito padrão de começar cada tarefa: abra um chat novo, escolha o modelo com `/model` e digite `/proxima`.
- Vale a regra de um chat por tarefa.

## Delegar por modelo e esforço (autorizado pelo Flavio em 27/10/2026)

O chat não troca o próprio modelo, mas pode delegar partes a subagentes de outro modelo.
Quando a coluna "Modelo e esforço" do `BACKLOG.md` pedir um modelo diferente do chat atual:

- **Desenho** marcado "Opus alto/máximo": chame um subagente com `model: opus` e o `effort`
  da tabela. Passe a tarefa, os arquivos a ler e o que ele deve entregar (um documento em `docs/`).
- **Código** marcado "Sonnet": chame um subagente com `model: sonnet` e o esforço da tabela,
  entregando o desenho já aprovado. Se o chat já estiver nesse modelo, faça direto.
- **Revisão independente:** continua sendo o `revisor-independente`, uma vez, nas tarefas de risco.
- O subagente não vê a conversa: o prompt precisa trazer tudo. Ele obedece às mesmas proibições
  (sem `dados/`, `biblioteca/`, `.env`, rede, medição, chaves) e à lista de parada. O chat confere
  o resultado, roda a suíte e conta ao Flavio, em português simples, o que cada um fez.
- Se a tarefa tiver pouco a delegar, não delegue: faça direto e diga qual modelo seria o ideal.
- O Flavio pode revogar dizendo "não delegue".
