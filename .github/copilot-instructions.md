# Instruções para o GitHub Copilot

Projeto QUANTUM: assistente científico em Python 3.14.8, no Windows. As regras
completas estão em `PROJETO.md` e as tarefas em `BACKLOG.md`.

- Responda e comente em português do Brasil, com explicações simples: o autor
  está aprendendo a programar.
- Prefira mudanças pequenas. Mudanças em vários arquivos são feitas pelo
  Claude Code, uma tarefa do `BACKLOG.md` por vez.
- Nunca sugira `eval`, `exec`, `subprocess`, `os.system` ou execução dinâmica
  de código.
- Nunca coloque chaves, tokens ou senhas no código. As chaves vêm de
  variáveis de ambiente (`os.getenv("GROQ_API_KEY")`, etc.).
- Use `encoding="utf-8"` ao abrir arquivos de texto.
- Testes usam `unittest` e não acessam rede, nem Ollama (use
  `unittest.mock`). Rode com `python -m unittest discover -s tests -t . -v`.
- Não altere `quantum_memory.jsonl` nem `quantum_facts.json`: são dados
  pessoais e ficam fora do Git.
- Respeite a privacidade: nada criado em modo local pode ir para uma nuvem
  (veja "Regras que não podem quebrar" no `PROJETO.md`).
- Ao fazer uma tarefa do `BACKLOG.md`: rode `git checkout main` e `git pull`
  antes, crie o ramo a partir do `main`, e no final faça o commit e o
  `git push -u origin <nome-do-ramo>` pelo autor, que não é programador.
