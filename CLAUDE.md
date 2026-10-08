# Instruções para o Claude Code

Antes de qualquer tarefa, leia:

1. `PROJETO.md` — regras obrigatórias, arquitetura e fluxo de trabalho.
2. `BACKLOG.md` — a tarefa atual está na seção **Agora**. As tarefas já
   concluídas ficam em `HISTORICO.md` (leia só se precisar do contexto).

Resumo das regras mais importantes (os detalhes estão no `PROJETO.md`):

- Trabalhe numa tarefa por vez, num ramo próprio, nunca direto no `main`.
- Toda mudança vem com testes `unittest`. Rode
  `python -m unittest discover -s tests -t . -v`
  antes do commit; todos precisam passar.
- Nunca use `eval`, `exec`, `subprocess` ou `os.system` no QUANTUM.
- Nunca coloque chaves ou tokens no código; nunca imprima `OLLAMA_API_KEY`, `GROQ_API_KEY` nem `TAVILY_API_KEY`.
- Não leia, altere nem apague `quantum_memory.jsonl`, `quantum_facts.json` ou
  os backups deles.
- Não quebre as regras de privacidade descritas em "Regras que não podem
  quebrar" no `PROJETO.md`.
- Explique em português simples o que mudou e por quê. O Flavio está
  aprendendo a programar.
- Antes de começar, rode `git checkout main` e `git pull`, e crie o ramo da
  tarefa a partir do `main` atualizado.
- Ao terminar, registre a tarefa como feita no topo do `HISTORICO.md` (e tire-a do
  `BACKLOG.md`), faça o commit e
  envie o ramo com `git push -u origin <nome-do-ramo>`. O Flavio não é
  programador: faça esses passos de Git por ele.
- No final, diga em português simples o que mudou e quais comandos o Flavio
  deve rodar para testar.
