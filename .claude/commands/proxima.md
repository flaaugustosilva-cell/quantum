---
description: Faz a próxima tarefa aberta do BACKLOG do QUANTUM, parando só na lista de parada
---

Execute a próxima tarefa do QUANTUM seguindo, sem pular etapas, o `CLAUDE.md` (inclusive a AUTORIZAÇÃO PERMANENTE DO FLAVIO, 25/10/2026).

a) Leia `CLAUDE.md`, `PROJETO.md` e `BACKLOG.md`. Escolha a primeira linha aberta da "Ordem única de trabalho" (sem riscado, sem "feita"). Se a linha for só medição do Flavio, liste-a em uma linha e vá para a próxima.

b) Diga em 3 linhas: tarefa, etapa e autonomia, e o modelo e esforço pedidos. Se o seu modelo não for o pedido, PARE e diga "troque com /model para X"; não continue.

c) Se a linha pede "Desenho": faça o desenho em `docs/`, com decisões numeradas (D1, D2...), a recomendação e a justificativa de cada uma, e siga para o código no mesmo chat, aplicando as regras 1 e 3 da AUTORIZAÇÃO PERMANENTE.

d) Siga o fluxo do `CLAUDE.md`: `main` atualizado, ramo próprio, testes, `HISTORICO.md`.

e) Se a tarefa mexe em privacidade, no portão (`autorizacao.py`), na memória, no verificador ou em ação que sai da máquina: chame UMA vez o subagente `revisor-independente`, colando o diff (`git diff --stat` e `git diff`) no pedido, pois ele não tem Bash. Corrija críticos, altos e médios; registre os baixos em "Depois" do `BACKLOG-REFERENCIA.md`; sem segunda rodada.

f) Rode a suíte completa (`python -m unittest discover -s tests -t . -v`) e envie o ramo com `git push -u origin <ramo>`.

g) Aplique as regras 2 a 5 da AUTORIZAÇÃO PERMANENTE: junte sozinho se todas as condições valerem; se não, pare com UMA pergunta curta de sim ou não, com a recomendação.

h) Termine com 3 linhas em português simples (o que mudou) e: "abra um chat novo, escolha o modelo com /model e digite /proxima", dizendo qual é a próxima tarefa e o modelo e esforço dela.
