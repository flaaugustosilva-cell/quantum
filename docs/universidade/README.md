# Universidade Pessoal dentro do QUANTUM — índice

Documentação central do módulo Universidade (U1, 12/12/2026). Tudo privado; nada daqui vai ao repositório público.

| Documento | Para quê |
|---|---|
| [`TRANSICAO-QUANTUM.md`](TRANSICAO-QUANTUM.md) | Arquitetura do app, chaves do aparelho, testes, pendências e exigências pedagógicas v1.1 (cópia do PR 13) |
| [`integracao-quantum.md`](integracao-quantum.md) | Requisitos R1–R14 da integração app ↔ QUANTUM (cópia do PR 13) |
| [`../unificacao_quantum_universidade.md`](../unificacao_quantum_universidade.md) | Auditoria da unificação, arquitetura, cronograma |
| [`../q1_ponte_ia.md`](../q1_ponte_ia.md) | Q1: IA generativa no botão Q (ponte Cloudflare → Groq) |
| [`../arquivo/a1_autonomia_desenvolvimento.md`](../arquivo/a1_autonomia_desenvolvimento.md) | A1: autonomia de desenvolvimento |
| [`../../AGENTS.md`](../../AGENTS.md) | Regras para Codex e Claude, fluxo do espelho e da publicação |
| [`../../CELULAR.md`](../../CELULAR.md) | Estudar e programar pelo celular |
| `../../universidade/README.md`, `CHANGELOG.md`, `docs/` | Documentação do próprio app (espelhada do público) |

## Fluxo em uma linha

Editar `universidade/` → build → `espelho_universidade.py pendentes` → CI verde → exportar + `verificar_vazamento.py`
→ PR no público (o Flavio junta) → `importar` o commit juntado.
