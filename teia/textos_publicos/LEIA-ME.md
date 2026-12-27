# Textos públicos usados no treino da TEIA

`massive-pt-PT.tsv.gz`: a parte em português de Portugal do **MASSIVE 1.1**, da Amazon: 16.521 pedidos
a um assistente, traduzidos e adaptados por pessoas a partir do SLURP.
`massive-es-ES.tsv.gz`: a parte em espanhol da Espanha, para conferir se o jeito de aprender vale em outra língua (v118).
`massive-fr-FR.tsv.gz` e `massive-it-IT.tsv.gz`: francês e italiano, a prova nova da segunda tentativa da v119.

- Fonte: <https://amazon-massive-nlu-dataset.s3.amazonaws.com/amazon-massive-dataset-1.1.tar.gz> (baixado em 23/12/2026).
- Licença: **CC BY 4.0**, conferida no arquivo `LICENSE` do pacote. Copyright Amazon.com Inc. or its
  affiliates. O SLURP também é CC BY 4.0. Quem redistribuir precisa manter esta atribuição.
- Artigo: FitzGerald e outros, 2022, <https://arxiv.org/abs/2204.08582>.
- **O que mudou:** só três campos foram mantidos (divisão, intenção e frase anotada), em TSV comprimido.
  As divisões `train`, `dev` e `test` são as oficiais. Identificadores de quem traduziu ou avaliou ficaram de fora.
- Nada aqui vem de `dados/` nem de conversas do Flavio.

`pt-BR.json.gz` (v127), refeito por `auditoria127/textos.py`, baixado em 24/12/2026:
- **MASSIVE em português do Brasil**: <https://huggingface.co/datasets/Synth-NLP/massive-pt-br>, CC BY 4.0, a
  partir de `Magurofg/massive-pt-br` e do MASSIVE da Amazon. Adaptado do pt-PT por IA, sem revisão humana.
  Só o texto em pt-BR foi mantido.
- **OpenAssistant Conversations 1**: <https://huggingface.co/datasets/OpenAssistant/oasst1>, **Apache-2.0**.
  Só mensagens de pessoas em pt-BR, até 300 letras, sem identificador de autor e sem as que têm
  endereço, e-mail ou número longo.

`../palavras136.json.gz` (v136), refeito por `auditoria136/tabela.py.txt`, baixado em 27/12/2026:
- **TaPaCo em português** (Yves Scherrer, 2020): <https://doi.org/10.5281/zenodo.3707949>, tirado do Tatoeba, **CC BY 2.0**.
  Só guardamos contagens de palavras e pares de palavras parecidas, calculados por nós; as frases não estão aqui.
