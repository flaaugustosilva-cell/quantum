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

Só o Claude Code programa (Copilot aposentado em 09/10/2026). No início de cada
tarefa, diga ao Flavio qual modelo e esforço usar. Um chat por tarefa.

**Exceção temporária (decisão do Flavio de 10/10/2026):** do item 6c até a
interface da T30 fase 1 (item 12b) ficar usável, o **Copilot** programa e o Claude
só faz **revisão independente**: leia o diff do ramo indicado, **não edite
arquivos**, uma rodada, achados curtos em português simples com a gravidade
(crítica, média ou baixa). Detalhes em `PROJETO.md`, "Fluxo de trabalho".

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
  governa o sistema ou em privacidade, faça uma revisão independente (subagente
  só de leitura), sem segunda rodada.
- O "pode juntar" do Flavio cobre código e documentação: depois dele, faça
  `git checkout main; git pull`, o merge `--no-ff`, a suíte e o push do `main`.
  Tarefa só de documentação vai direto no `main`, com o diff mostrado antes do push.
- No final, diga em português simples (curto) o que mudou e quais comandos o
  Flavio deve rodar para testar.
- **Fim de cada tarefa:** o chat entrega ao Flavio o **prompt pronto do próximo
  chat**, em bloco de código: manda ler o `CLAUDE.md`, diz a próxima tarefa da
  "Ordem única de trabalho", o estado atual (ramo, commit do `main`, testes,
  versão), o que o Flavio ainda roda no terminal e a linha
  **"Modelo: ___; esforço: ___"**. O Flavio usa um chat por tarefa e o VS Code
  só como terminal; ele só copia e cola num chat novo.
