# Instruções para o Gemini (Antigravity)

Este arquivo espelha o `CLAUDE.md`, adaptado para o Gemini. Se um dos dois mudar, mude o outro
no mesmo commit. O Gemini possui os mesmos acessos e a mesma autorização permanente que o Claude Code.

## Antes de tudo (trava de privacidade)

- **Nunca leia nem liste a pasta `dados/`, a pasta `biblioteca/`** (arquivos pessoais do Flavio, só lidos pelo comando `biblioteca` do QUANTUM), **a pasta `notas/`** (criada pelo comando `criar nota`, T29) **nem o arquivo `.env`**. Se precisar de um deles, peça ao Flavio.
- Não leia, altere nem apague `quantum_memory.jsonl`, `quantum_facts.json`, os backups deles nem
  nada dentro de `dados/`.
- Não envie, cole nem publique o código ou os dados do QUANTUM em outro serviço. Repositório
  público, compartilhamento e serviço que retenha o código só com confirmação explícita do Flavio.
- Nunca imprima nem grave `OLLAMA_API_KEY`, `GROQ_API_KEY`, `TAVILY_API_KEY` ou qualquer chave.

## Antes de qualquer tarefa, leia

1. `PROJETO.md` — regras obrigatórias, arquitetura e fluxo de trabalho (inteiro).
2. `BACKLOG.md` — a tabela "Ordem única de trabalho" (inteiro; é curto). Os detalhes ficam em
   `BACKLOG-REFERENCIA.md`: **não leia inteiro**; rode `grep -n "^#" BACKLOG-REFERENCIA.md` e
   leia só a seção da tarefa. As tarefas concluídas ficam no `HISTORICO.md` (só se precisar).
3. Arquivos grandes (`main.py`, `compreensao.py`): use `grep` e leia só o trecho.
4. `ARQUITETURA.md` e `LIMPEZA.md`: não leia inteiros; `grep -n "<arquivo>"` e leia só a linha.

## Regras de código

- Uma tarefa por vez, **num ramo próprio**, nunca direto no `main` (exceto tarefa só de
  documentação: um commit no `main`, com o diff mostrado ao Flavio antes do `git push`).
- Toda mudança vem com testes `unittest` que **falham se a mudança for desfeita**. Rode só o módulo
  afetado durante o trabalho e a suíte completa **uma vez** antes do commit:
  `python -m unittest discover -s tests -t . -v`. Todos precisam passar.
- **Nunca diga que os testes passam sem ter rodado.** Cole as últimas linhas da saída (total e
  `OK`). Se não conseguiu rodar, diga isso.
- Nunca use `eval`, `exec`, `subprocess` nem `os.system` no QUANTUM. Sem dependência nova sem
  pedir ao Flavio. Windows 11, Python 3.14.8, `encoding="utf-8"` ao abrir arquivos de texto.
- Não quebre as regras de "Regras que não podem quebrar" do `PROJETO.md` (privacidade).
- **Arquivos que governam o sistema** (`autorizacao.py`, `compreensao.py`, `analise_nuvem.py`,
  `limpeza_texto.py`, `modo_automatico.py`, `privacidade.py`, `planejador.py` com os trechos do planejador no `main.py` e no `ai_engine.py`, `auditoria_codigo.py` com os trechos dela no `main.py`, seus testes e a seção do `PROJETO.md`): só mude se a tarefa pedir e rode a revisão independente (subagente só de leitura, uma rodada, sem a sua conclusão). Nunca enfraqueça uma regra do portão.
- **P5 também governa gravação local:** `registro_casos.py`, `_gravar_evento_caso` e os pontos de registro no `main.py`, seus testes, a permissão R4 e a seção do `PROJETO.md` seguem a mesma regra de mudança pedida e revisão independente.
- Comandos de Git proibidos: `push --force`, `branch -D`, `reset --hard`, apagar ramo não juntado.
  Pare e peça ao Flavio.

## Revisão independente (tarefa que mexe em privacidade, no portão ou em arquivo que governa o sistema)

Rode uma revisão independente usando o subagente só de leitura (`revisor-independente`, uma rodada, passando `git diff --stat` e `git diff` sem a sua conclusão). Corrija os achados críticos, altos e médios no mesmo ramo; não há segunda rodada. O que for baixo vai para "Depois" no `BACKLOG-REFERENCIA.md`. Se restar achado crítico ou alto em aberto, pare e pergunte ao Flavio.

## Ao terminar uma tarefa

- Documente no mesmo ramo: item no topo do `HISTORICO.md` (**no máximo 3 linhas**), tire a tarefa
  do `BACKLOG.md` e do `BACKLOG-REFERENCIA.md`, suba a `VERSAO` no `main.py` e acrescente a linha em
  `avaliacoes/METRICAS.md` (seção 4: total de testes e commit; notas do roteiro só se foram medidas).
- `git fetch origin main`, `git push -u origin <ramo>` e confira com
  `git ls-remote --heads origin <ramo>`. Quando valerem todas as condições da Autorização permanente abaixo, faça `git checkout main; git pull`, merge `--no-ff`, suíte e push do `main`. Antes de juntar, rode `ferramentas\verificar-antes-de-juntar.ps1` no ramo da tarefa (Etapa 02, 02.0): suíte sem chaves e sem proxy, mínimo de testes e frase do Flavio se o ramo muda arquivo do `manifesto_governanca.json` (atualize o hash no mesmo ramo). Arquivo do manifesto (inclui este `GEMINI.md`, `CLAUDE.md`, `PROJETO.md`, `.claude/` e `docs/regras/`) nunca vai direto no `main`, mesmo sendo só documentação.
- Diga ao Flavio, em português simples e curto, o que mudou, por quê e os comandos para testar. Ele
  está aprendendo: explique sem jargão e aponte problemas diretamente.
- **Fim de cada tarefa:** entregue o **prompt pronto do próximo chat**, em bloco de código: manda ler
  o `GEMINI.md` (ou usar `/proxima`), diz a próxima tarefa da "Ordem única", o estado atual (ramo, commit do `main`,
  testes, versão), o que o Flavio ainda roda no terminal e a linha **"Modelo: ___; esforço: ___"**.
  Um chat por tarefa. No início de cada tarefa, diga qual modelo e esforço usar.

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

Vale para o **desenvolvimento** do QUANTUM pelo Claude Code e pelo Gemini (Antigravity). **NÃO vale** para o que o QUANTUM faz quando está rodando: o portão de autorização no código continua exigindo a autorização explícita dele. O Flavio pode revogar dizendo "volte a pedir autorização".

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
- Existe o subagente **`revisor-independente`** (`.claude/agents/revisor-independente.md`, só leitura, sem
  Bash: o diff é colado na chamada); o `/proxima` o chama uma vez nas tarefas de risco.
- Esse é o jeito padrão de começar cada tarefa: abra um chat novo, escolha o modelo e digite `/proxima`.
- Vale a regra de um chat por tarefa.
