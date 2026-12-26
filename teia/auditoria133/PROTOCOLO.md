# Protocolo da v133: responder "o que é...?" e ler textos de aula

Autorização do Flavio no cartão de 26/12/2026 ("Melhorar e depois preparar a ligação"): até 2 tentativas, só em `teia/`.
Enviado com os pesos, antes da prova.

## Treino
1.400 definições da Wikipédia em português (`wikimedia/wikipedia`, 20231101.pt, parte 1, CC BY-SA 4.0) e 2.000 perguntas do
`train` do SQuAD. Desenvolvimento: 400 outras definições, 97% (v132: 49%); unidade 1 do Módulo 1, 17 de 18 (v132: 13).

## Prova
- **Definições:** 1.000 artigos de outras partes da Wikipédia, com os 5 primeiros parágrafos de cada um misturados.
  Certa = a primeira frase do artigo.
- **Aulas:** os termos das unidades 2 a 8, procurados em todo o texto delas. Certa = a explicação que o autor escreveu ou a frase
  em que ele pôs o termo em negrito. Medida também sem as explicações prontas, sem portão.
- **Outras perguntas:** as da prova da v132 (só vi totais), para conferir se não piorou.

As perguntas de definição são montadas por programa: o assunto vem de outros autores, mas os 10 jeitos de perguntar
(`JEITOS_NOVOS`) são do Claude; três também estavam na lista usada para ajustar a leitura. Das aulas 2 a 8, o Claude já tinha lido um trecho.

## Portões
1. Definições: pelo menos 20 pontos acima da v132.
2. Aulas: pelo menos 80% certas, e acima da v132.
3. Outras perguntas (SQuAD e FaQuAD juntos): perde no máximo 1,5 ponto para a v132.
4. Com segurança (chance de 60% ou mais), nas definições e aulas: 90% certas, respondendo a pelo menos 70%.
5. Sem nenhum texto do assunto, cala em pelo menos 80%.
6. Até 2 MB e até 100 ms em 95% das perguntas.
7. Mesmos números com PYTHONHASHSEED 1 e 2.

Chance estimada: 75% a 85% (no desenho, antes do desenvolvimento, 45% a 65%).

## Segunda tentativa (escrita antes de montar e rodar a prova nova)
A 1ª reprovou nos portões 2 e 4 (`candidato1/`): definições 80,3% contra 49,7% da v132, mas aulas 48 de 79 e só 35% das
respostas dadas com segurança nas duas. Só vi os totais. Causa achada no desenvolvimento: a regra que lia "o que é...?"
não reconhecia jeitos novos ("tem como me dizer...", "preciso saber...").

O que mudou:
- a moldura do pedido é aprendida de frases escritas por pessoas (MASSIVE, `train`), e o assunto é o que vem depois do último sinal;
- só vira definição se algum texto tem o assunto no título, no começo ou no fim de uma frase;
- fora das definições, os pesos são os da v132, sem mudança.
Desenvolvimento: definições 97%; unidade 1, 102 de 108; outras perguntas, 406 contra 408 em 600.

Prova nova: 1.000 artigos de outras partes da Wikipédia; **os jeitos de perguntar vêm da parte de teste do MASSIVE, escritos por
pessoas** (português de Portugal), e nenhum foi lido. Os termos das unidades 2 a 8 e as outras perguntas são os mesmos (só totais vistos).
**Portões iguais.** Chance estimada: 65% a 80%. É a última tentativa.
