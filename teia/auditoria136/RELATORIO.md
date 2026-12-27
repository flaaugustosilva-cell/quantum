# v136 — aprender um pedido novo com menos exemplos (relatório)

**Aprovada nos quatro portões, na 1ª tentativa.** Com só 8 exemplos de cada pedido, o acerto foi de 65,0% (v116) para **74,2%**.
Protocolo e candidata: commit `e45ceb2`, antes da prova.

| 32 sorteios, 26 intenções que o desenvolvimento não viu | Acerto | Acerto com 5% de sugestões erradas |
|---|---|---|
| v116 | 65,0% | 51,8% |
| Controle: só a frequência das palavras | 73,6% | 59,3% |
| Controle: palavras parecidas trocadas ao acaso | 73,1% | 59,7% |
| **v136** | **74,2%** | **60,4%** |

- **Contra a v116:** +9,2 pontos (8,1 a 10,2) e +8,6 (7,2 a 9,9). No pior sorteio, +3,0.
- **Quase todo o ganho vem de saber quais palavras são comuns.** As palavras parecidas somam só +0,6 (0,1 a 1,1) sobre a frequência e
  +1,1 (0,7 a 1,4) sobre a tabela trocada; com 5% de erro, essa parte não se separa do acaso (−0,1 a 2,1).
- **Custo:** tabela de 294 KB, 0,06 ms por frase na nuvem. Memória e tempo no PC não foram medidos. Respostas iguais com `PYTHONHASHSEED` 1 e 2.

## No lugar em que ela seria usada (diagnóstico, feito depois da prova)

- **Treino semanal da v135, sementes 700 a 715:** trocar a estrutura não ajudou. Acerto em uso de 34,3% com a v136 e 35,0% com a atual;
  sugestões erradas 4,1% e 3,9%. Com só 200 lições e a trava de certeza, o ganho some.
- **Comandos do QUANTUM, sem lição nenhuma** (304 pedidos escritos pelo Claude, 399 frases de conversa): TEIA de sempre 166 certos e 2 erros;
  estrutura atual 185 e 4; v136 194 e 1. Bom sinal, mas são frases já vistas em outras versões.

**Conclusão:** a estrutura é melhor, mas ainda não há motivo para trocá-la no QUANTUM. Falta fazer a trava de certeza aproveitar o ganho.

## O que não mostra

As frases são do MASSIVE, em português de Portugal, e já foram usadas em versões anteriores; novas são só as intenções para a v136 e as sementes.
Não mede conversa livre nem os pedidos do Flavio.
