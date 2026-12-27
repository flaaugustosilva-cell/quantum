# v118 — aprender usando, sem esquecer (relatório)

**Resultado: aprovada em todos os portões, na primeira tentativa, em português e em espanhol.** Começando com só
1.000 pedidos e corrigida quando errava, a TEIA subiu de **54,6% para 77,8%** de acerto em pedidos que nunca viu. O teto,
com a resposta certa de todos os pedidos desde o começo, é 79,5%. Ela aprendeu 10 intenções que não existiam (77,9%) e
melhorou também nas antigas (de 67,9% para 77,8%).

Protocolo: [PROTOCOLO.md](PROTOCOLO.md) (`320a74f`, com o candidato, antes da prova).

## Números (8 simulações por língua, prova com 2.000 pedidos em cada)

Acerto em %: todas / intenções antigas / intenções novas.

| Condição | Português | Espanhol |
|---|---|---|
| Parada (não aprende) | 54,6 / 67,9 / 0 | 54,4 / 67,4 / 0 |
| Só corrige na hora | 71,6 / 72,4 / 68,3 | 70,7 / 71,1 / 68,9 |
| **Corrige e consolida (v118)** | **77,8 / 77,8 / 77,9** | **77,4 / 77,2 / 78,4** |
| Teto | 79,5 / 79,3 / 80,6 | 79,6 / 79,4 / 80,7 |
| Pessoa deixa passar metade dos erros | 74,2 / 75,0 / 70,8 | 74,0 / 74,8 / 70,4 |
| 20% das correções vêm erradas | 75,7 / 75,9 / 75,3 | 75,8 / 75,9 / 75,4 |

- **Ganho sobre a parada:** +23,2 pontos em português (21,2 a 25,1) e +23,1 em espanhol (20,7 a 25,2).
- **Falta para o teto:** 1,7 ponto em português e 2,2 em espanhol.
- **Quantas correções:** cerca de 1.450 em 5.000 pedidos. O acerto durante o uso foi de 56% nos primeiros mil para 77%
  nos últimos mil.
- **Trava contra piora:** com correções erradas, a consolidação recusou o modelo novo 9 vezes em 47 em português.
- **Custo** (nuvem, Python puro): correção em 0,04 ms, consolidação em 1,3 s, 45 mil pesos.

Técnico: respostas iguais com `PYTHONHASHSEED` 1 e 2; suíte da TEIA nas duas modalidades. Recontagem das médias:
[revisao_separada.py](revisao_separada.py) e [revisao.log](revisao.log). O `bruto.json` guarda o resultado de cada simulação, não
cada resposta.

## O que isto não mostra

- A pessoa é simulada: sempre sabe a intenção certa. No uso real, o silêncio diz menos.
- Mil e quatrocentas correções é muito para uma pessoa. No QUANTUM, com menos comandos que as 60 intenções daqui, deve
  bastar menos, mas isso não foi medido.
- Só a intenção aprende com correções; os detalhes da v117, ainda não.
- Nada é gravado em disco nem ligado ao QUANTUM. Guardar correções do Flavio é gravação nova e pede o sim dele.
