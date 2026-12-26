# Prova "achar no texto a frase que responde" (preparada em 26/12/2026; usada na v131 e, em parte, na v132)

As perguntas não são do Claude: foram escritas por estudantes e professores brasileiros (FaQuAD), por
pessoas contratadas para o SQuAD e por especialistas em oceanos (Pirá). Nenhum modelo foi treinado para ela.

| Arquivo | De onde | Licença declarada | Português |
|---|---|---|---|
| `faquad-train.json` | <https://github.com/liafacom/faquad> (`data/train.json`) | CC BY 4.0, no [cartão](https://huggingface.co/datasets/eraldoluis/faquad) | Brasil, escrito por pessoas |
| `squad-pt-validation.parquet` | <https://huggingface.co/datasets/nunorc/squad_v1_pt> | MIT no cartão; o SQuAD original é CC BY-SA 4.0 | tradução automática |
| `pira-test.parquet` | <https://huggingface.co/datasets/paulopirozelli/pira> | CC BY 4.0 | perguntas de pessoas, resumos traduzidos |

`montar.py` confere os arquivos, monta a prova e mostra só as contagens. Os textos não ficam no repositório.
SHA-256 da prova montada: `d82e29f2620fd2e83b942f490b215cd77bddd9d6df3e0b85c9cd1eeee826f20c`.

## Regras
- Não abrir as perguntas antes de congelar modelo e protocolo. Quem abrir conta isso no relatório.
- Treino: só `train` do SQuAD em português. Desenvolvimento: a outra metade dos textos do FaQuAD.
- Na parte sem resposta, a mesma pergunta vem com outro texto: o certo é dizer "não sei". O texto trocado costuma
  ser de outro assunto, então esta parte é mais fácil que a vida real.
- No Pirá, sem frase marcada, a tarefa é achar o resumo certo entre todos.

## Quanto uma regra simples já faz (em perguntas de treino, fora da prova)
| | FaQuAD (816) | SQuAD em português (5.077) |
|---|---|---|
| Acaso | 25% | 23% |
| Contar palavras iguais | 82% | 70% |
| BM25 (palavra rara vale mais) | **86%** | **72%** |
| Certa entre as duas primeiras do BM25 | 94% | 86% |

O FaQuAD repete muito as palavras do texto, por isso a regra simples já vai bem: o avanço real tem de aparecer no SQuAD.
Dos 1.411 erros do BM25 no SQuAD, em 165 a frase certa tinha o tipo pedido (número, data, nome, causa) e a escolhida
não tinha. Os outros pedem mais: sinônimos, "ele/ela" e a frase anterior.
As nove perguntas do FaQuAD que o Claude leu nesta análise ficaram fora da prova; os totais acima incluem textos dela.
