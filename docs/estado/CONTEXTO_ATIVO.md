# Contexto ativo

Resumo de [`ESTADO_ATUAL.json`](ESTADO_ATUAL.json), que é a fonte. Se os dois divergirem, vale o JSON e este resumo é refeito.

- **Atualizado em:** 2026-12-22.
- **Onde estamos:** QUANTUM, TEIA e App estão num repositório só, no ramo `claude/repositorio-unico` (`ae28234`), com CI verde.
  A `main` está em `1ad5a79` e ainda não tem a TEIA.
- **O que trava a junção:** a frase do Flavio no verificador, no PC dele. Ninguém mexe na `main` nem nos ramos congelados até lá.
- **Feito:** M0; M1 com ressalvas (guardião 02.0 a 02.4 na `main`); consulta às aulas publicada no App.
- **TEIA:** empatou com regras simples no piloto de ondas (33 de 36). A v101 ganhou dos métodos simples em dados sintéticos (80,0% contra 67,8%). O QUANTUM ainda não a usa.
- **Integração, 1ª leva:** ramo `claude/project-thread-t30e94` (PR 6), congelado em `d4aca58`, com CI verde. Contém `ae28234`: uma frase só, a de `d4aca58`, cobre tudo.
- **Integração, 2ª leva:** ramo `claude/integracao-segunda-leva`, sobre `d4aca58`: correções 22b (parte 1), 22c, 22e e 22f, e a limpeza de PDF no `ler`. Muda o guardião. A lista está no JSON.
- **Auditoria de marco nº 2:** `docs/auditoria_marco_2.md`. Nenhum achado crítico, 1 alto a confirmar no Windows. Faltam 22b (parte 2), 22d e 22g, com desenho pronto, à espera do sim do Flavio.
  Nenhuma ferramenta nova que altere o sistema até lá.
- **Não fazer sem o Flavio:** v102 da TEIA, tarefas de parada, publicar no App público, tocar em dados pessoais.
- **Próxima ação:** o Flavio testar e confirmar `d4aca58` no PC; depois, a 2ª leva.

## Como retomar
1. `git fetch origin` e comparar `main` e `claude/repositorio-unico` com os commits do JSON. Se mudaram, conferir o que entrou antes de escrever.
   Em clone raso, rodar `git fetch --unshallow` antes: sem isso, ramos já juntados parecem estar fora.
2. Ler a linha da tarefa no `BACKLOG.md` e só as seções do plano que ela usa (`docs/plano/INDICE_V6.json`).
3. Ao terminar, atualizar o JSON e este resumo no mesmo commit. `tests/test_estado_atual.py` confere os dois.

Evidências do M0 ao M2: [`evidencias/LEIA-ME.md`](evidencias/LEIA-ME.md).
