# Protocolo da v123: aprender as ideias da unidade 1

Pedido do Flavio (23/12/2026, 15h19): testar e melhorar até a TEIA passar. Às 15h20 pediu treino com
dados da internet, das redes sociais e exercícios do Claude, sempre rápida, leve e sem tokens.
Escrito e enviado antes de abrir a prova nova.

## Modelo (teia1230.py, 40 KB, sha256 14e3550412417662)
Gramática aprendida pelo final das palavras, ideia (percebido ou concluído), pedido da pergunta e
escolha. Nas perguntas de outro tipo, soma o apoio do texto da aula (leitor da v122, peso 2).

## Treino
- UD Portuguese DANTEStocks (tweets, CC BY 4.0), Porttinari (jornal, CC BY 4.0), Bosque e PetroGold
  (jornal e artigos, CC BY-SA 4.0): 23.121 frases. Só a gramática sai deles.
- Exercícios escritos pelo Claude: 384 frases, 110 questões e 64 perguntas (nesta pasta).
- Desenvolvimento: validação cruzada nos exercícios (335 de 384 frases; 61 de 110 questões) e as 18
  práticas de U02 e U03.
- Testados e deixados de fora, porque não ajudaram: grupos de palavras parecidas (com 50 mil avaliações
  de loja) e autotreino com frases da internet (342 sem; 333 a 336 com).

## Provas
- **A (principal):** 24 itens de versões antigas da M01.U01, no histórico do Git. Escritos por outras
  conversas, sem repetir o enunciado dos atuais (semelhança de palavras abaixo de 0,6). Colhidos por
  programa: o Claude só viu as contagens e os nomes dos dois rótulos. sha256 701abcc80e034a07.
- **B (refazer):** os 15 itens atuais. NÃO é prova limpa: o Claude já conhecia os itens e alguns
  exercícios têm situações parecidas com as deles.
- **C (só informa):** 13 perguntas antigas do diagnóstico, sobre o módulo inteiro.

## Portões (congelados)
1. Prova A: pelo menos 16 de 24 (67%, a mesma exigência da v122; acaso 10,8).
2. Prova A: pelo menos 3 acertos a mais que a melhor regra simples (mais longa, repetição, posição
   mais comum) e que a v122.
3. Prova A: quando diz que sabe, erra no máximo 25%, com pelo menos 8 respostas.
4. Prova B: pelo menos 10 de 15.
5. Mesmo modelo e mesmas respostas com PYTHONHASHSEED 1 e 2.
6. Até 100 KB, até 5 ms por questão e até 50 MB de memória.

Aprova só com os seis. Depois de aberta, a prova A não serve para outro candidato.
Passar aqui não conclui a unidade: respostas escritas e a experiência do copo ficam de fora.
