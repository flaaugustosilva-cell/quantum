# Instruções para o GitHub Copilot

Projeto QUANTUM: assistente científico em Python 3.14.8, no Windows. As regras
completas estão em `PROJETO.md` e as tarefas em `BACKLOG.md`.

- Responda e comente em português do Brasil, com explicações simples: o autor
  está aprendendo a programar.
- Prefira mudanças pequenas, uma tarefa do `BACKLOG.md` por vez. **Desde
  10/10/2026 (modo temporário) você faz as tarefas da "Ordem única" do item 6c
  ao 12b**, inclusive em vários arquivos: leia o `PROJETO.md` e o `BACKLOG.md`
  inteiros e, do `BACKLOG-REFERENCIA.md`, só a seção da tarefa (ache com
  `grep -n "^#"`); siga o "Ciclo de uma tarefa" do `PROJETO.md` (ramo próprio,
  testes, `HISTORICO.md`, versão, commit e push). Diga ao Flavio, no começo,
  qual modelo e esforço usar (use o mais forte nos itens "Opus alto").
- Nunca altere sem a tarefa pedir `autorizacao.py`, `compreensao.py`,
  `limpeza_texto.py`, os testes deles nem a seção "Arquivos que governam o
  sistema" do `PROJETO.md`. Nas tarefas 6c, 11, 11b, 12 e 12b, e em qualquer
  uma que mexa nesses arquivos, em privacidade ou em texto externo indo ao
  modelo, o Claude faz **uma** revisão de leitura antes do "pode juntar": no
  fim, entregue o prompt dessa revisão (ramo, o que mudou e o que conferir).
- No fim de cada tarefa entregue ao Flavio, em bloco de código, o prompt pronto
  do próximo chat (próxima tarefa, estado atual, o que ele ainda roda e a
  linha "Modelo: ___; esforço: ___").
- Nunca sugira `eval`, `exec`, `subprocess`, `os.system` ou execução dinâmica
  de código.
- Nunca coloque chaves, tokens ou senhas no código. As chaves vêm de
  variáveis de ambiente (`os.getenv("GROQ_API_KEY")`, etc.).
- Use `encoding="utf-8"` ao abrir arquivos de texto.
- Testes usam `unittest` e não acessam rede, nem Ollama (use
  `unittest.mock`). Rode com `python -m unittest discover -s tests -t . -v`.
- Não leia, altere nem apague `quantum_memory.jsonl`, `quantum_facts.json`,
  os backups deles nem nada dentro de `dados/`: são dados pessoais e ficam
  fora do Git.
- Respeite a privacidade: nada criado em modo local pode ir para uma nuvem
  (veja "Regras que não podem quebrar" no `PROJETO.md`).
- Ao fazer uma tarefa do `BACKLOG.md`: rode `git checkout main` e `git pull`
  antes, crie o ramo a partir do `main`, e no final faça o commit e o
  `git push -u origin <nome-do-ramo>` pelo autor, que não é programador.
