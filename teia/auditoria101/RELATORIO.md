# v101 — aquisição de padrões em sequências UTF-8

**Todos os portões técnicos e científicos foram cumpridos no primeiro candidato. O ganho é real nas condições medidas, mas depende bastante de uma família e cai com pouco treino.**

O aprendiz recebeu 120 textos válidos por instância, sem exemplos errados, e teve de reconhecer combinações inéditas. Acertou 80,0% nas seis famílias retidas, contra 67,8% do melhor comparador (n-gramas de caracteres): ganho de 12,2 pontos, intervalo de 95% entre 10,9 e 13,2. Isso é reconhecimento de forma em textos sintéticos, não compreensão.

## Resultado por família

| Família retida | v101 | Melhor comparador da família | O que aconteceu |
|---|---|---|---|
| `Concordancia` | 98,7% | 74,4% | Aprendeu que o fim depende do começo. |
| `Retomada` | 100,0% | 50,7% | Reconheceu a repetição, inclusive com letras nunca vistas. |
| `Opcional` | 86,2% | 78,2% | Aceitou 27,6% dos inválidos, por generalizar demais. |
| `DoisMoldes` | 100,0% | 100,0% | Empate com a segmentação simples. |
| `Aninhada` | 50,0% | 65,5% | **Falhou:** recusou todos os textos mais profundos que os do treino. |
| `Espelho` | 45,0% | 53,7% | **Falhou, como previsto:** não percebe inversão e aceitou todos os inválidos. |

## Portões

| Portão | Limite | Medido |
|---|---|---|
| Ganho médio | ≥ 10 pontos, intervalo acima de zero | 12,2 (10,9 a 13,2) |
| Perto do melhor de cada família | 4 de 6 | 4 de 6 |
| Falsa estrutura no controle | ≤ 10% | 0 de 30 |
| Representação, mediana | ≤ 8 KiB | 300 bytes (n-gramas de caracteres: 935) |
| Treino p95 | ≤ 1 s | 26 ms |
| Consulta p95 | ≤ 1 ms | 0,004 ms |
| Reversibilidade | 100% | 3.396 de 3.396 |
| Suíte | sem regressão | 299 com GCC/OpenMP; 293 + 6 pulados em Python puro |

O pico de memória do processo foi de 25,3 MiB, praticamente igual ao do Python com os dados carregados (25,1 MiB).

## Como funciona

`teia1010.Aprendiz` acha marcas (caracteres com contagem constante), transforma trechos abertos em variáveis e funde estados com o mesmo passado ou futuro. Os trechos que ligam os mesmos estados formam uma classe. `relacoes()` devolve a gramática como triplas estado–unidade–estado.

O método combina técnicas conhecidas: a fusão de estados é a inferência reversível de Angluin (1982). A igualdade entre trechos e a concatenação foram embutidas por quem programou; a TEIA aprendeu **onde** usá-las, não as inventou.

No desenvolvimento, uma versão com dicionário de menor descrição não melhorou o acerto e ficou mais lenta. Foi retirada antes do congelamento.

**Ablações** (acerto médio): completo 80,0%; sem igualdade 76,2%; sem marcas e variáveis 55,8%; sem classes 24,2%.

## Limites

- **Peso de uma família.** `Retomada` usa a mesma igualdade já exercitada em `Copia`, no desenvolvimento. Sem ela, o ganho seria de 4,7 pontos, abaixo do limite de 10. Essa conta foi feita depois do resultado e não muda o portão.
- **Pouco treino.** Com 60 textos, o ganho foi de 9,2 pontos. Com 30, a v101 **perdeu** por 17,1 pontos para os n-gramas de caracteres.
- **Não sabe quando errou.** Afirmou estrutura em 98,3% das instâncias, inclusive em todas as de `Aninhada` e em 27 das 30 de `Espelho`. O risco nas instâncias aceitas foi de 18,7%.
- **Ruído.** Com 5% de textos corrompidos, o ganho ficou em 12,2 pontos. Níveis maiores não foram medidos.
- **Autoavaliação.** A mesma IA escreveu os dados, o candidato e a avaliação. O protocolo saiu antes do código e as sementes vieram do hash do candidato, o que impede ajuste às instâncias, mas não substitui revisão externa.
- Só dados sintéticos, em Linux e Python 3.13. Nada foi medido em português real nem no PC do Flavio.

## Decisão

O módulo fica opcional. Nenhum caminho anterior mudou e não há ligação com o QUANTUM nem com o App. A previsão era de 40% a 65% de chance de cumprir os portões científicos; foram cumpridos em um candidato.

**Próxima pergunta, sem autorização para começar:** a fase II (sintaxe) deve atacar as duas falhas medidas aqui, a profundidade em `Aninhada` e a abstenção quando a hipótese não cobre o padrão, com menos textos de treino.

## Evidências

- [Protocolo](PROTOCOLO.md), publicado em `126900e`, antes do código. A situação da autorização foi atualizada depois; os critérios não mudaram.
- Candidato e avaliador congelados em `fb28c0e`. SHA-256 de `teia1010.py`: `a5fee0e69006954234c96961c888b10945b656af39973efe0c28fc5e4445a4e6`.
- [Dados brutos](bruto.json), [contas refeitas à parte](revisao_separada.py) e [saída](revisao.log). A avaliação foi executada duas vezes e todas as respostas coincidiram.
- Suítes: [nativa](testes-nativos.log) e [Python puro](testes-python.log).

```sh
cd teia
python -B auditoria101/avaliar.py > /tmp/bruto.json
python -B auditoria101/revisao_separada.py /tmp/bruto.json
```
