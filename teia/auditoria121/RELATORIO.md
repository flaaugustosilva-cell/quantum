# v121: a TEIA para de sugerir comando em conversa comum. APROVADA

Protocolo enviado antes da prova (cb6e032). Um candidato. Mesmos números com as duas sementes.

| Prova | v114 | v121 | Portão |
|---|---|---|---|
| Sugestão sem motivo em 1.716 frases do Flavio | 163 (9,5%) | **9 (0,5%)** | até 1,5% |
| Em 2.974 pedidos a outros assistentes (MASSIVE, teste) | 268 | **4 (0,1%)** | até 0,5% |
| Em 2.180 frases de jornal e tweets (teste) | 47 | **0** | até 0,5% |
| 76 pedidos escritos pelo Claude: certas / erradas | 51 / 3 | **47 / 2** | 90% das certas |
| 1.800 pedidos do gerador: certas / erradas | 1.377 / 10 | **1.291 / 7** | perde até 5 pontos (perdeu 4,8) |

Custo: tabela de 29 KB e 0,7 ms por frase.

## O que isto não mostra
- **Não são pedidos reais ao QUANTUM.** Nas mensagens do Flavio quase não há pedido desse tipo, então o
  acerto foi medido em pedidos escritos pelo Claude. A coleta no QUANTUM vai trazer os pedidos reais.
- O Claude já tinha visto as 163 falhas antes de fazer o modelo; não as usou para escolher números.
- Ela ainda responde "não sei" em 27 dos 76 pedidos escritos (a v114, em 22).

A cópia ligada ao QUANTUM (`teia_sugestao.py`, ramo da coleta) ainda usa a v114.
