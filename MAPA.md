# QUANTUM · mapa do repositório único

Desde 21/12/2026, TEIA, QUANTUM e App vivem aqui, a pedido do Flavio. Este arquivo só diz onde fica cada coisa.
As regras continuam em `CLAUDE.md`, `AGENTS.md` e `PROJETO.md`; as da TEIA, em `teia/AGENTS.md` e `teia/LIMITES_DE_AUTONOMIA.md`.

| Parte | Pasta | Testes |
|---|---|---|
| **QUANTUM** (IA pessoal) | raiz, `guardiao/`, `ponte/`, `ferramentas/` | `python -m unittest discover -s tests -t .` |
| **TEIA** (modelo de linguagem) | `teia/` | em `teia/`: `python -m unittest` |
| **App** (Universidade e Idiomas) | `universidade/` | em `universidade/`: `npm test` |
| Plano Mestre v6 | `docs/plano/` | – |
| [Visão e nomes do projeto](docs/plano/VISAO-QUANTUM.md) · [Plano de estudo de 12 semanas](docs/plano/PLANO-12-SEMANAS.md) | `docs/plano/` | – |
| **Estado atual** (comece aqui ao retomar) | `docs/estado/CONTEXTO_ATIVO.md` e `ESTADO_ATUAL.json` | `tests/test_estado_atual.py` |

## O que fica separado, e por quê
- **Processos:** o guardião continua um processo à parte. Morar no mesmo repositório não junta privilégios.
- **Site do App:** `universidade-pessoal-app` é público porque o GitHub Pages publica dali. Ele só recebe a exportação de
  `universidade/`; ninguém edita lá.
- **Dados pessoais e chaves:** `dados/`, `biblioteca/`, `notas/`, `dados_guardiao/` e `.env` ficam só no PC, fora do Git e do Drive.
- **TEIA no QUANTUM:** ainda não há ligação no código. `teia/` tem o marco v100 (`5609403`), o planejamento da Era II
  (`c74833b`) e a v101 concluída (`teia/ESTADO_ERA_II.json`). A v102 precisa de autorização própria do Flavio.

## Origem
`teia/` veio de `QUANTUM-Teia-Cognitiva`, `planning/era-ii-linguagem` `c74833b`, com o histórico inteiro: todas as versões
experimentais, da v51 à v100, são ancestrais deste repositório. O repositório antigo fica guardado, sem mudanças novas.
`.gitattributes` impede a troca de fim de linha em `teia/`.
