# v123: a TEIA aprende as ideias da unidade 1. PORTÕES CUMPRIDOS; entendimento não demonstrado

*Status corrigido em 23/12/2026, depois de uma revisão externa (seção "Revisão externa").*

Protocolo enviado antes da prova (e75eb80). Um candidato.

| Prova | v123 | v123 sem exercícios parecidos | v122 (regra antiga, sem artigos) | Mais longa | Acaso |
|---|---|---|---|---|---|
| A: 24 itens antigos da U01, inéditos no treino | **23** | 21 | 14 | 15 | 10,8 |
| B: os 15 itens atuais (já conhecidos pelo Claude) | **11** | 11 | 7 | 6 | 6 |
| C: 13 perguntas antigas do diagnóstico (informa) | 10 | 10 | 7 | 9 | 4,3 |

Portões: 1 sim (23; meta 16). 2 sim (8 a mais que a melhor regra simples; meta 3). 3 sim (disse saber em
22 e errou 1; sem os exercícios parecidos, em 13, também com 1 erro). 4 sim (11; meta 10). 5 sim. 6 sim (40 KB, 4 ms no pior caso, 19 MB de memória).

## A nota é menos limpa do que parece
A prova A saiu muito acima da validação cruzada (61 de 110 questões). Conferindo depois, exercícios escritos
pelo Claude tinham situações parecidas com as da prova (por exemplo, "A água entortou a colher" e o item "A
água entortou o lápis"). Refiz o treino sem todo exercício que dividia um terço ou mais das palavras com
algum item das provas A ou B (saíram 71 frases e 24 questões): 21 de 24 e 11 de 15. A conclusão se mantém,
mas a coluna do meio é a estimativa mais justa. Essa conferência foi decidida depois de abrir a prova.

## O que isto NÃO mostra
- Não concluiu a unidade: respostas escritas e a experiência do copo não foram refeitas.
- Não serve para outras matérias: nas 18 práticas das unidades 2 e 3 fica em cerca de metade.
- As provas têm o mesmo assunto e estilo; em texto livre deve errar mais.
- Os 4 erros da prova B: a experiência do mecânico, duas conclusões lidas como descrição ("há uma pessoa do
  outro lado", "continuará torto amanhã") e o próximo passo do laboratório.

## Dados da internet
- Ajudaram na gramática (tweets, jornais e artigos com licença aberta): a forma de uma palavra nova sai certa em
  89%. Nas ideias o ganho foi pequeno (335 contra 326 de 384 frases).
- Não ajudaram nas ideias: palavras parecidas de 50 mil avaliações de loja (334 contra 342 de 384) e
  autotreino com frases de jornal, artigos e tweets (334 a 336 contra 342). Ficaram fora do modelo.
- O que mais ajudou foram os exercícios com a resposta marcada.

Fontes: UD Portuguese DANTEStocks e Porttinari (CC BY 4.0), Bosque e PetroGold (CC BY-SA 4.0). A tabela de
gramática em `modelo.gz` deriva delas e segue a CC BY-SA 4.0. Nada das frases do Flavio entrou.

## Revisão externa (depois da prova)
1. **Uma regra de palavras quase empata.** "Tem porque, então concluiu; senão, descreveu; com três opções, a mais
   longa" acerta 19 a 21 dos 24 itens da prova A, conforme a leitura das opções. Foi montada depois de ver a
   prova, mas mostra que a prova A não separa entender de casar palavras.
2. **Teste que quebra a pista** (`pares-da-pista.txt`, `pista.py`): 20 conclusões sem "porque" e 20 descrições
   longas ou com "porque". A v123 congelada acertou **30 de 40** (16 e 14); a regra só da palavra, 8 de 40. Então
   ela aprendeu mais que a pista, mas ainda erra 1 em 4. Os pares foram escritos pelo Claude, que conhece o modelo.
3. **Cinco itens da prova A estão na aula antiga guardada neste ramo.** Foram colhidos por programa, e o Claude
   declara ter lido só a aula nova (v3.2). Não há como provar isso; trate esses cinco como não inéditos.
4. A limpeza dos exercícios parecidos não passou por `pedidos.txt`.
5. **Refazer do zero:** `colher.py` e `separar.py` usam caminhos temporários. O que foi colhido está em
   `prova-a.json`. Os textos UD vieram do ramo principal de cada repositório em 23/12/2026; começo do sha256:
- `pt_bosque-train.conllu`: `b56d7124af821e29`
- `pt_dantestocks-train.conllu`: `43a4791e6502d3b1`
- `pt_petrogold-train.conllu`: `a67a692f8047a791`
- `pt_porttinari-train.conllu`: `b685d552f23dd015`

## Próximo passo
Resposta escrita: a TEIA montar a própria frase com o que percebeu, o que concluiu e outra conclusão possível.
