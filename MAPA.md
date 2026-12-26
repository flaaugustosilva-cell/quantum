# Quantum · mapa do projeto

**Quantum** é o projeto de IA. AGI e singularidade são horizontes de pesquisa.
**MLT** é o modelo de linguagem próprio, antes chamado Teia.
**Universidade Pessoal e Idiomas** é o método de ensino-aprendizagem, treinamento e memória do MLT.

- [Visão e critérios do Quantum](docs/plano/QUANTUM-MLT.md) · integração entre aparelhos, multimídia, automação, evolução e proteção.
- [Plano humano de 12 semanas](docs/plano/PLANO-HUMANO.md) · retomar M01.U03, praticar raciocínio crítico, inglês e mandarim.
- [Estado atual](docs/estado/CONTEXTO_ATIVO.md) · [registro técnico](docs/estado/ESTADO_ATUAL.json) · [Plano Mestre v6 original](docs/plano/plano-mestre-v6.txt).

| Parte do Quantum | Local | Testes |
|---|---|---|
| Sistema, interface do PC e guardião | raiz, `guardiao/`, `ferramentas/` | `python -m unittest discover -s tests -t .` |
| MLT · pesquisa de linguagem | `teia/` | em `teia/`, `python -m unittest` |
| App · Universidade Pessoal e Idiomas | `universidade/` | em `universidade/`, `npm test` |
| Assistente Android e comunicação | `android/`, `ponte/` | [Guia Android](android/LEIA-ME.md) e [guia de aparelhos](docs/pc_android_site.md) |

## O que permanece separado

- **MLT e sistema.** O PC usa uma cópia do leitor experimental em [teia_sugestao.py](teia_sugestao.py) para sugestões opcionais. Não importa a pasta de pesquisa. Os comandos `teia` mantêm o nome histórico. O [relatório v134](teia/auditoria134/RELATORIO.md) documenta outro experimento.
- **Processos.** O guardião continua separado. O modelo não concede permissões.
- **App público.** `universidade-pessoal-app` só recebe exportações de `universidade/`.
- **Dados pessoais e chaves.** `dados/`, `biblioteca/`, `notas/`, `dados_guardiao/` e `.env` ficam só no PC, fora do Git e do Drive.

## Origem

Desde 21/12/2026, as partes vivem neste repositório. `teia/` veio de `QUANTUM-Teia-Cognitiva`,
`planning/era-ii-linguagem` `c74833b`, com o histórico das versões experimentais v51 a v100.
O repositório antigo fica guardado. `.gitattributes` preserva os fins de linha em `teia/`.
As regras continuam em `CLAUDE.md`, `AGENTS.md` e `PROJETO.md`. Para a pesquisa, consulte também
`teia/AGENTS.md` e `teia/LIMITES_DE_AUTONOMIA.md`.
