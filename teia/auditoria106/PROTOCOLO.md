# v106 — perguntas da aula de ondas viram relações (protocolo)

Dentro do lote v103 a v107, autorizado pelo Flavio em 22/12/2026 (ver `ESTADO_ERA_II.json`). Base: `fb16a00` (v105 aprovada).

## Pergunta

Treinada com 96 problemas da aula de ondas em português, com cada frase anotada com o fato que diz, a TEIA lê problemas inéditos, escritos com outras frases, e chega à resposta certa nas três condições da seção 14 do Plano Mestre?

- **Nula:** menos de 11 acertos em 12 (91,7%) em alguma condição, ou erro calado acima de 3%.
- **Alternativa:** pelo menos 91,7% em cada condição, com erro calado de até 3%.

## Dados

`aula.py` sorteia problemas de quatro tipos: frequência muda com velocidade constante (dados `f` e `v`, ou `λ` e `f`), período depois de a frequência mudar, e onda que passa para outro meio com a mesma fonte. Os valores, as unidades (Hz, m/s, cm/s, m, cm), a ordem das frases e as frases sem dado variam.

| Condição | O que o problema traz | Resposta certa |
|---|---|---|
| Dados suficientes | os dados e a premissa necessária | valor exato no SI, grandeza e premissas usadas |
| Informação insuficiente | falta a premissa ou um dado inicial | qual grandeza falta |
| Revisão de evidência | no fim, uma correção de valor ou a retirada da premissa | a nova resposta; a anterior vira obsoleta |

Uma resposta numericamente certa com a premissa errada conta como erro. O gerador calcula as respostas com as relações da física, sem usar candidato.

**Desenvolvimento e retidas.** O treino e o desenvolvimento usam os modelos de frase `DESENVOLVIMENTO`. O teste final usa só os modelos `RETIDAS`: outras palavras em volta, a pergunta às vezes no começo, frases sem dado diferentes, mas as mesmas palavras-chave que o treino ensina ("inicial", "começo", "passa a", "outro meio", "não muda", "mesma fonte", "pode mudar", "não sabemos se"). Isso segue a seção 14: variar unidades, valores e ordem das informações. Uma palavra-chave que o treino nunca mostrou não pode ser aprendida por nenhum método sem conhecimento prévio; esse teste fica para quando houver textos reais.

**Controle:** as mesmas instâncias com os fatos anotados embaralhados entre as frases do treino.

Sementes finais: `<sha256 de teia1060.py>:<0 a 29>`, 30 instâncias com 12 problemas por condição (1.080 problemas). Autoavaliação: a mesma IA escreve os modelos de frase, o candidato e a avaliação.

## Linha de base no desenvolvimento (24 instâncias)

As duas configurações sem a TEIA da seção 13 do Plano Mestre. Acerto / erro calado / não sei, em %. [Arquivo](linha-de-base.txt).

| Condição | busca (copia o problema mais parecido) | regras (adaptador escrito à mão com as palavras do desenvolvimento) |
|---|---|---|
| Suficiente | 6,6 / 93,4 / 0 | 100 / 0 / 0 |
| Insuficiente | 76,7 / 23,3 / 0 | 100 / 0 / 0 |
| Revisão | 20,1 / 79,9 / 0 | 100 / 0 / 0 |

As regras acertam tudo no desenvolvimento porque foram escritas olhando para ele. O teste mostra o quanto cada um aguenta frases novas.

## Portões, fixados antes do candidato

**Técnico:** suíte sem regressão nas duas modalidades; respostas iguais com outro `PYTHONHASHSEED`; nenhuma dependência nova; módulos anteriores intactos; sem `eval` nem `exec`.

**Científico, todos obrigatórios, no teste retido:**
1. Acerto médio de pelo menos 91,7% (11 em 12) em cada uma das três condições.
2. Erro calado médio de até 3%.
3. Nenhuma conclusão obsoleta: na revisão, nunca repetir a resposta de antes da correção quando ela mudou (0 em 360).
4. Utilidade (acertos menos erros calados) acima da busca, com intervalo de 95% acima de zero, e não mais de 5 pontos abaixo das regras (limite inferior do intervalo da diferença acima de −5).
5. Controle: acerto de até 20% e erro calado de até 10%.
6. Representação mediana de até 64 KiB, treino p95 de até 2 s e consulta p95 de até 20 ms.

Recusas desnecessárias (dizer que falta um dado quando não falta) são contadas à parte.

**Estimativa:** entre 35% e 55%. Julgamento calibrado, não teste estatístico; há 5 casos parecidos na Era II (v101 a v105), com 4 aprovados, mas é a primeira vez com frases em português. Riscos: frases de premissa e de retirada são parecidas ("não muda" e "pode mudar") e aparecem poucas vezes no treino; palavras em volta novas podem enganar a leitura por pedaços de letras.

## Adendo: segundo candidato (antes de escrevê-lo)

O primeiro candidato (`7d461bf`) reprovou no portão 1: 62% de acerto médio, 0% de erro calado e 38% de "não sei". Ver o [relatório](RELATORIO.md) quando estiver pronto e a [saída bruta da 1ª medição](bruto-candidato1.json).

Ao olhar os erros, os modelos de frase `RETIDAS` ficaram conhecidos e passam a ser **desenvolvimento**. O segundo candidato será medido com modelos novos, `RETIDAS2`, escritos agora, antes do candidato, com a mesma regra: palavras em volta novas e as mesmas palavras-chave. Os portões, os comparadores, o controle e o número de instâncias não mudam. Sementes: `<sha256 do novo teia1060.py>:<0 a 29>`.

Se o segundo candidato também reprovar, a v106 fica negativa e, pelo limite do lote, a v107 ainda pode ser tentada; duas versões negativas seguidas encerram o lote.

**Estimativa para o segundo candidato:** entre 40% e 60%. A falha do primeiro foi abster-se diante de palavras em volta desconhecidas, sem nenhum erro calado; isso tem conserto geral (decidir pelos pedaços que distinguem as classes e usar a presença de número), mas frases novas sempre podem trazer outra surpresa.
