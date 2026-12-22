# QUANTUM Teia v36–40
Base: pacote v35.0 preservado. Implementação cumulativa, sem alterações ao QUANTUM principal.

| Versão | Incremento | Limitação |
|---|---|---|
| 36 | Agrupamento por perfis positivos idênticos, excluindo conflitos | Amostra limitada a 10 mil pares; não é descoberta de classes universais |
| 37 | Aprendizado supervisionado de paráfrases por dois exemplos distintos | Sessão apenas; um verbo, sem sintaxe livre; tradução explicitamente hipotética |
| 38 | Avaliação de até oito atributos candidatos | Execução sequencial, não paralela; reutiliza indução v25 |
| 39 | Reavaliação de hipóteses após novas alegações | Não é autoaperfeiçoamento; chamada explícita |
| 40 | Integração de paráfrases no ciclo | Linguagem controlada; nenhuma promoção automática de alegações |

Validação: `python -m unittest discover -q`: 179 testes, 176 aprovados, 3 pulados, zero falhas (0,788 s neste ambiente). Quatro novos métodos de teste cobrem agrupamento, limite, conflito, paráfrase inédita, ambiguidade e revisão por contraexemplo. Os dados são sintéticos e os testes não são uma avaliação independente. Não foram repetidas medições de RAM, latência, escala ou paralelismo; Windows e Android não validados. A v38 não cumpre a meta de simultaneidade física. A v40 não demonstra inteligência geral ou comunicação livre. As decisões de limites e de manter paráfrases em memória de sessão foram conservadoras. Nenhuma ação externa ou integração ao projeto principal.
