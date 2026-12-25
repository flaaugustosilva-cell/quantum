# Evidências do M0 ao M2

Cópias sem alteração do ramo `claude/integracao-m2` (`867d27d`), trazidas em 22/12/2026. São registro histórico: não editar.
O estado atual fica só em [`../ESTADO_ATUAL.json`](../ESTADO_ATUAL.json).

| Aqui | No ramo de origem |
|---|---|
| `RELATORIO_M0_M2.md` | `docs/` |
| `CONTRATO_APP_LEITURA.md` | `docs/` |
| `PROTOCOLO_PILOTO_ONDAS_M2.md` | `docs/` |
| `PROPOSTA_SEMPRE_DISPONIVEL_2.md` | `docs/` |
| `ondas/aula-ondas.v1.schema.json` | `contracts/` |
| `ondas/*.json` (casos e resultados) | `benchmarks/ondas/` |

- **Por que estão em `docs/`:** `auditoria_codigo.py` acusa pasta nova na raiz, e mudar a lista dela exige a frase do Flavio. Só vieram documentos e dados.
- **O que ficou no ramo:** o código do piloto (`integracao/`, `benchmarks/ondas/rodar.py`, `tests/test_piloto_ondas.py`) e as páginas de teste
  (`prototipos/`). Por isso o ramo não pode ser apagado. A consulta às aulas já está no App, em `universidade/app/consulta-aulas.js`.
- **Caminhos citados:** onde os textos dizem `quantum/…`, leia a raiz deste repositório.
- **Trechos vencidos do relatório:** quando ele diz que algo falta ou não foi juntado, confira antes no JSON.
