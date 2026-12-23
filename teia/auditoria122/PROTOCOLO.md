# Protocolo da v122: a TEIA faz a unidade 1 do módulo 1

Pedido do Flavio (23/12/2026, 14h51): a TEIA faz a M01.U01 completa como teste e treina com todos
os artigos disponíveis. Escrito e enviado antes de abrir a prova para o modelo.

## O que o modelo recebe
- Treino: 27 textos do Drive do Flavio (12 documentos e 15 artigos). Ficam fora do repositório.
  Os textos são só lidos: nenhum rótulo humano, nenhuma pergunta da unidade.
- Autotreino: perguntas tiradas dos próprios textos ("qual frase continua esta?").
- Aula: `M01.U01` v3.2 (registro 5), lida na ordem das etapas. Depois de responder cada item, lê a
  explicação da tela, como um aluno. Os modelos de resposta aberta não são lidos.
- Desenvolvimento: só as 18 questões práticas de M01.U02 e M01.U03 (candidato atual: 12 de 18;
  sem os artigos, 11 de 18).

## Prova
- 15 itens fechados com gabarito da U01 (acaso: 6 de 15). Palpite e letra não valem nota.
- Diagnóstico do módulo, 16 perguntas, antes e depois da unidade (acaso: 5,3 de 16).
- Respostas abertas: o modelo escolhe frases da aula; o Claude corrige de 0 a 2. Só informativo.
- Experiência do copo e medição: o modelo não tem corpo; fica "não fez". A unidade não conta como
  concluída nem dominada.
- Comparações: alternativa mais longa; repetição de palavras; mesmo modelo sem os artigos.

## Portões (congelados)
1. Itens fechados: pelo menos 10 de 15.
2. Pelo menos um acerto a mais que a melhor comparação simples (mais longa, repetição de palavras).
3. Quando diz que sabe, erra no máximo 25%, com pelo menos 5 respostas dadas.
4. Diagnóstico depois da unidade: pelo menos 9 de 16.
5. Mesmas respostas com PYTHONHASHSEED 1 e 2.

Aprova só com os cinco. Até 2 candidatos; o segundo precisa de prova nova.

## Limites conhecidos
- O Claude já leu a unidade e o gabarito antes de escrever o modelo; nada foi ajustado por eles.
- 15 e 16 itens são poucos: um acerto vale mais de 6 pontos. O diagnóstico repete casos da aula.
