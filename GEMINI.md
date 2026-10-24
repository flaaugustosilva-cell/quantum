# Instruções para o Gemini (Antigravity)

Este arquivo espelha o `CLAUDE.md`, adaptado para o Gemini. Se um dos dois mudar, mude o outro
no mesmo commit. O Gemini programa o QUANTUM em **teste** desde 13/10/2026 (critérios em
`docs/teste_gemini.md`). Quem programa **não audita o próprio trabalho**: a revisão independente
das tarefas de risco é do Claude (só leitura).

## Antes de tudo (trava de privacidade)

- Trabalhe **só no clone limpo** (`quantum-gemini`), que não tem a pasta `dados/`. Se aparecer
  `dados/`, `quantum_memory*`, `quantum_facts*`, `.env` ou qualquer chave na pasta de trabalho,
  **pare, não leia nada e avise o Flavio**.
- Não leia, altere nem apague `quantum_memory.jsonl`, `quantum_facts.json`, os backups deles nem
  nada dentro de `dados/` e `avaliacoes/`.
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
  `limpeza_texto.py`, `modo_automatico.py`, `privacidade.py`, `planejador.py` com os trechos do planejador no `main.py` e no `ai_engine.py`, `auditoria_codigo.py` com os trechos dela no `main.py`, seus testes e a seção do `PROJETO.md`): só mude se a tarefa pedir e peça ao
  Flavio a revisão independente (abaixo). Nunca enfraqueça uma regra do portão.
- Comandos de Git proibidos: `push --force`, `branch -D`, `reset --hard`, apagar ramo no GitHub.
  Pare e peça ao Flavio.

## Revisão independente (tarefa que mexe em privacidade, no portão ou em arquivo que governa o sistema)

Não faça a revisão você mesmo. Termine, faça o commit no ramo e diga ao Flavio para pedir a revisão
ao Claude (só leitura, uma rodada, pedido curto **sem a sua conclusão**). Corrija os achados no
mesmo ramo; não há segunda rodada. O que não for crítico vai para "Depois" no
`BACKLOG-REFERENCIA.md`. A auditoria de marco (item 11 da ordem) também é do Claude.

## Ao terminar uma tarefa

- Documente no mesmo ramo: item no topo do `HISTORICO.md` (**no máximo 3 linhas**), tire a tarefa
  do `BACKLOG.md` e do `BACKLOG-REFERENCIA.md`, suba a `VERSAO` no `main.py` e acrescente a linha em
  `avaliacoes/METRICAS.md` (seção 4: total de testes e commit; notas do roteiro só se foram medidas).
- `git fetch origin main`, `git push -u origin <ramo>` e confira com
  `git ls-remote --heads origin <ramo>`. **Não junte** antes do "pode juntar" do Flavio; depois dele:
  `git checkout main; git pull`, merge `--no-ff`, suíte e push do `main`.
- Diga ao Flavio, em português simples e curto, o que mudou, por quê e os comandos para testar. Ele
  está aprendendo: explique sem jargão e aponte problemas diretamente.
- **Fim de cada tarefa:** entregue o **prompt pronto do próximo chat**, em bloco de código: manda ler
  o `GEMINI.md`, diz a próxima tarefa da "Ordem única", o estado atual (ramo, commit do `main`,
  testes, versão), o que o Flavio ainda roda no terminal e a linha **"Modelo: ___; esforço: ___"**.
  Um chat por tarefa. No início de cada tarefa, diga qual modelo e esforço usar.

- **Nunca leia nem liste a pasta `biblioteca/`** (arquivos pessoais do Flavio, só lidos pelo comando `biblioteca` do QUANTUM) nem a pasta `dados/`. Se precisar de um deles, peça ao Flavio.
