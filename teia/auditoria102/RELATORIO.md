# v102 — dizer "não sei" em vez de errar sem avisar

**Todos os portões foram cumpridos no primeiro candidato. Em oito famílias novas, os erros sem aviso caíram de 17,0% para 2,4% das respostas. A v102 não aprendeu padrões novos: ela troca erros por dúvida.**

Tudo foi medido em textos sintéticos. O resultado trata de forma, não de compreensão.

## Resultado por família retida

Acerto / erro silencioso / não sei, em %.

| Família | v101 | v102 | O que aconteceu |
|---|---|---|---|
| `Rotacao` | 45,0 / 45,0 / 10,0 | 19,6 / 0,0 / 80,4 | Percebeu que os trechos dependem um do outro e que não sabe como. |
| `MesmoTamanho` | 50,0 / 50,0 / 0,0 | 50,0 / 0,0 / 50,0 | Recusou todos os inválidos e ficou em dúvida em todos os válidos. |
| `MesmaContagem` | 3,3 / 3,3 / 93,3 | 3,3 / 3,3 / 93,4 | Sem mudança. As duas quase nunca acharam estrutura. |
| `Diferentes` | 84,4 / 15,6 / 0,0 | 84,4 / 15,6 / 0,0 | **Falhou:** não percebeu a proibição de repetir o item. |
| `DuasOpcoes` | 78,3 / 21,7 / 0,0 | 78,3 / 0,7 / 21,0 | Trocou quase todos os erros por dúvida. |
| `Independentes` (vigia) | 100 / 0 / 0 | 100 / 0 / 0 | Sem excesso de cautela. |
| `Registros` (vigia) | 100 / 0 / 0 | 98,8 / 0,0 / 1,2 | Pouca cautela a mais. |
| `Etiqueta` (vigia) | 96,7 / 0,0 / 3,3 | 96,7 / 0,0 / 3,3 | Sem mudança. |
| **Média** | **69,7 / 17,0 / 13,3** | **66,4 / 2,4 / 31,2** | |

## Portões

| Portão | Limite | Medido |
|---|---|---|
| Erros silenciosos | no máximo metade | 17,0% para 2,4%; diferença de −14,5 pontos (−15,1 a −13,7) |
| Utilidade contra a v101 | intervalo acima de zero | +11,2 pontos (10,7 a 11,6) |
| Utilidade contra a melhor regra simples | intervalo acima de zero | +23,4 pontos (22,6 a 24,1) |
| Acerto nas vigias | perda de até 5 pontos | −0,4 ponto |
| Falsa estrutura no controle | ≤ 10% | 0 de 30 |
| Representação, treino p95, consulta p95 | 8 KiB, 1 s, 1 ms | 119 bytes, 50 ms, 0,015 ms |
| Reversibilidade | 100% | 4.528 de 4.528 |
| Suíte | sem regressão | 306 com GCC/OpenMP; 300 + 6 pulados em Python puro |

A melhor regra simples foi responder só quando a v101 e os n-gramas de caracteres concordam: 43,7% de acerto, 3,1% de erro e 53,2% de "não sei".

## Como funciona

`teia1020.Aprendiz` herda a v101 e acrescenta `responder` (sim, não ou não sei) e `explicar`, que diz o motivo. Sinais de dúvida:

1. dois trechos livres combinam em tamanho ou letras além do acaso;
2. o texto só passa repetindo uma parte mais vezes do que o treino mostrou;
3. dois caracteres sempre aparecem na mesma quantidade, e o texto vai além da maior já vista.

Se a propriedade valia em pelo menos 90% do treino e o texto a viola, a resposta é não.

**Operadores embutidos por quem programou:** os da v101 (igualdade e concatenação), comparação de tamanho, de letras e de contagem. A TEIA mede no treino onde eles valem; não os inventou.

## Limites

- **Menos acertos.** O acerto médio caiu 3,3 pontos, quase todo em `Rotacao`, onde a v101 acertava metade por aceitar tudo ou quase tudo. "Não sei" subiu de 13,3% para 31,2%.
- **Parte do ganho vem de duas famílias parecidas.** `Rotacao` e `MesmoTamanho` se parecem com `Espelho`, usada no desenvolvimento. Sem elas, o erro cai de 6,8% para 3,3% e a utilidade sobe 3,3 pontos (3,0 a 3,6). Conta feita depois do resultado.
- **Proibições continuam invisíveis.** Em `Diferentes`, aceitou todas as repetições proibidas. Um teste para "nunca acontece" foi cogitado e deixado de fora, porque seria feito sob medida para uma família retida.
- **Autoavaliação.** A mesma IA escreveu dados, candidato e avaliação. As sementes vieram do hash do candidato, mas não houve revisão externa.
- Pouco treino e ruído não foram medidos na v102. A perda da v101 com 30 textos continua em aberto.
- Só Linux e Python 3.13; nada em português real nem no PC do Flavio.

## Decisão

O módulo fica opcional. `teia1010.py` e os caminhos anteriores não mudaram, e não há ligação com o QUANTUM nem com o App. Previsão: 35% a 55% de chance de cumprir tudo; resultado: cumprido em um candidato.

**Próxima pergunta, sem autorização para começar:** transformar dúvida em acerto, aprendendo a relação que hoje só é detectada (inversão, contagem, profundidade), e com menos textos de treino.

## Evidências

- [Protocolo](PROTOCOLO.md) e [linha de base](linha-de-base.txt), publicados em `87e86eb`, antes do código.
- Candidato e avaliador congelados em `dfb354c`. SHA-256 de `teia1020.py`: `78bbee2e73221db20290c6c12a14863389b9ce8b4d5e0be0a45c5c2cd6015791`.
- [Dados brutos](bruto.json), [contas refeitas à parte](revisao_separada.py) e [saída](revisao.log). A avaliação foi executada duas vezes, com as mesmas respostas.
- Suítes: [nativa](testes-nativos.log) e [Python puro](testes-python.log).

```sh
cd teia
python -B auditoria102/avaliar.py > /tmp/bruto.json
python -B auditoria102/revisao_separada.py /tmp/bruto.json
```
