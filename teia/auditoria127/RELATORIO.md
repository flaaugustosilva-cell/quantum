# v127: entender mais pedidos no português do Brasil. REPROVADA nas duas tentativas

Protocolo e prova enviados antes do modelo (e32fb92); prova nova escrita antes da segunda tentativa. Mesmos
números com as duas sementes. Um leitor novo entra quando a v121 não sabe, e pode recusar o que ela disser.

| Prova (2ª tentativa) | v121 | v127 | Portão |
|---|---|---|---|
| 114 pedidos escritos pelo Claude: certos / errados | 64 / 0 | **85 / 2** | +12 certos e até 3 errados: **passou** |
| Sugestão à toa em 1.716 frases do Flavio | 9 | **10** | até 17: **passou** |
| Em 483 mensagens de brasileiros (OpenAssistant) | 0 | **0** | até 4: **passou** |
| Em 2.930 pedidos a outros assistentes (MASSIVE) | 13 | **17** | até 14: **falhou** |
| 1.800 pedidos do gerador: certos / errados | 1.035 / 23 | **1.199 / 47** | até 18 errados: **falhou** |

Custo: 81 KB e 0,5 ms por frase. A primeira tentativa está em `candidato1/` (73 certos e 4 errados; 100
errados nos lotes; 21 no MASSIVE).

## O que aprendemos
- Ler conversa de verdade junto com os pedidos ajuda: 21 pedidos a mais, quase sem sugerir à toa.
- O que falha é **onde começa e termina o assunto**. "Procura logo vulcões ativos na internet" vira "logo
  vulcões ativos", e "agora" no fim entra no assunto. Em 10 erros olhados, 9 eram assim.
- O portão dos lotes era duro: a própria v121 erra 23 neles. Ele não foi mudado.

## Limites
Os pedidos foram escritos pelo Claude, e os lotes vêm de modelos de frase também dele. As frases do Flavio,
o OpenAssistant e o MASSIVE foram usados nas duas tentativas (só os totais tinham sido vistos). O MASSIVE em
pt-BR foi adaptado por IA. **A v121 continua sendo a versão indicada para o QUANTUM.**

Previsto: chance de 50% a 70%. Resultado: reprovada.
