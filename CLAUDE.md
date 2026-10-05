# Instruções para o Claude Code

Antes de qualquer tarefa, leia:

1. `PROJETO.md` — regras obrigatórias, arquitetura e fluxo de trabalho.
2. `BACKLOG.md` — a tarefa atual está na seção **Agora**.

Resumo das regras mais importantes (os detalhes estão no `PROJETO.md`):

- Trabalhe numa tarefa por vez, num ramo próprio, nunca direto no `main`.
- Toda mudança vem com testes `unittest`. Rode `python -m unittest discover -v`
  antes do commit; todos precisam passar.
- Nunca use `eval`, `exec`, `subprocess` ou `os.system` no QUANTUM.
- Nunca coloque chaves ou tokens no código; nunca imprima `GEMINI_API_KEY`.
- Não leia, altere nem apague `quantum_memory.jsonl`, `quantum_facts.json` ou
  os backups deles.
- Não quebre as regras de privacidade descritas em "Regras que não podem
  quebrar" no `PROJETO.md`.
- Explique em português simples o que mudou e por quê. O Flavio está
  aprendendo a programar.
- Ao terminar, marque a tarefa como feita no `BACKLOG.md` e diga quais
  comandos o Flavio deve rodar para testar.
