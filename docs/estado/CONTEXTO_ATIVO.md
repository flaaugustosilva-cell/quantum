# Contexto ativo

Resumo de [`ESTADO_ATUAL.json`](ESTADO_ATUAL.json), que é a fonte. Se os dois divergirem, vale o JSON e este resumo é refeito.

- **Atualizado em:** 2026-12-22.
- **Onde estamos:** QUANTUM, TEIA e App estão num repositório só, no ramo `claude/repositorio-unico` (`ae28234`), com CI verde.
  A `main` está em `1ad5a79` e ainda não tem a TEIA.
- **O que trava a junção:** a frase do Flavio no verificador, no PC dele. Ninguém mexe nesse ramo nem na `main` até lá.
- **Feito:** M0; M1 com ressalvas (guardião 02.0 a 02.4 na `main`); consulta às aulas publicada no App.
- **Resultado que orienta:** no piloto de ondas a TEIA empatou com regras simples (33 de 36). Ela ainda não é usada pelo QUANTUM.
- **Em andamento:** as frentes de 22/12, cada uma no seu ramo. Nenhuma conta como concluída antes de ser juntada.
- **Auditoria de marco nº 2:** entregue, ainda não juntada. Nenhum achado crítico, 1 alto a confirmar no Windows e 9 médios.
  Nenhuma ferramenta nova que altere o sistema até as correções.
- **Não fazer sem o Flavio:** v101 da TEIA, tarefas de parada, publicar no App público, tocar em dados pessoais.
- **Próxima ação:** reunir as frentes prontas num ramo de integração a partir de `ae28234`, começando pela tarefa 18, e conferir o CI.

## Como retomar
1. `git fetch origin` e comparar `main` e `claude/repositorio-unico` com os commits do JSON. Se mudaram, conferir o que entrou antes de escrever.
   Em clone raso, rodar `git fetch --unshallow` antes: sem isso, ramos já juntados parecem estar fora.
2. Ler a linha da tarefa no `BACKLOG.md` e só as seções do plano que ela usa (`docs/plano/INDICE_V6.json`).
3. Ao terminar, atualizar o JSON e este resumo no mesmo commit. `tests/test_estado_atual.py` confere os dois.

Evidências do M0 ao M2: [`evidencias/LEIA-ME.md`](evidencias/LEIA-ME.md).
