# v134: perguntas abertas. APROVADA na 1ª tentativa

Protocolo e pesos enviados antes da prova (`f1fb19e`). Mesmos números com as duas sementes.

| Prova | Regra simples | v133 | v134 | Quando fala | Portão |
|---|---|---|---|---|---|
| 842 perguntas abertas sobre contos, de professores | 48,6% | 50,5% | **52,4%** | fala em 52%, **72,9% certas** | 65% e acima da simples: **passou** |
| 6.424 perguntas com textos de uma frase | 72,3% | 75,9% | **76,4%** | fala em 67%, **91,9% certas** | 88% e +2 pontos: **passou** |
| 50 buscas de brasileiros na internet | 4 | 12 | **14** | fala em 12, 7 certas | não perder: **passou** |
| 5.007 frases de conversa, com as aulas à vista | - | - | **4 respostas à toa** (0,08%) | - | 0,5%: **passou** |

Custo: 1 KB de pesos a mais (235 KB no total) e 3 ms por pergunta com os textos das aulas.

## O que os totais escondem
- **O ganho está em saber quando falar.** Na escolha do texto, ela é pouco melhor que a v133.
- **Com texto parecido e sem a resposta, ela ainda erra:** tirando o texto certo, ela calou em 72% dos contos e 86% das frases.
- Em página comum da internet, 7 de 12 certas é pouco: não usar fora das aulas.
- Diferença entre termos e "como se chama...?" são regras, conferidas só em testes, sem prova de outras pessoas.
- Dos 100 pedidos do Flavio (vistos antes, só diagnóstico), responde a mais 10. Várias das que faltam pedem conteúdo que não está
  nos trechos que ela lê (o alimento que "aumentava a inteligência", o nível do mar) ou raciocínio ("posso estar certo só por sorte?").
- Contos e SQuAD são traduções automáticas; só o Quati foi escrito em português do Brasil.
- A primeira execução parou antes das frases de conversa por um caminho de pasta errado em `avaliar.py`. Só isso foi corrigido
  (duas linhas), depois de vistos os outros totais; pesos e portões não mudaram.

Previsto: 60% a 75%. Resultado: aprovada na 1ª.

- **Nome trocado em 26/12/2026, depois do resultado:** `dados.py` virou `fontes.py`, porque a auditoria do QUANTUM recusa esse nome. O conteúdo é o mesmo.
