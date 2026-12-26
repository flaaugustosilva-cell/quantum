# Protocolo da v124: escrever a própria resposta

Pedido do Flavio (23/12/2026, 15h19): testar e melhorar até a TEIA passar. Na v123 faltavam as respostas
escritas da unidade 1. Escrito e enviado antes de abrir a metade de prova.

## Tarefa
É a ideia da unidade 1 aplicada a casos reais: dado um relato, escrever (1) o que a pessoa percebeu,
(2) o que ela concluiu e (3) outra conclusão possível, com um jeito de descobrir.

## Dados
303 avaliações públicas de loja (B2W-Reviews01, CC BY-NC-SA 4.0) com alguma palavra de conclusão,
colhidas por `colher.py`. O hash do texto separou 156 para treino e 147 para prova; eu não abri a prova.
- Treino: 119 relatos do treino, com cada pedaço marcado por mim (`rotulos.txt`, só códigos).
- Verbos de "eu" para "você": 277, tirados de textos públicos (UD).
- `causas.txt`: 60 causas possíveis do dia a dia, escritas pelo Claude antes de abrir a prova.
Os textos das avaliações não entram no repositório.

## Prova
1. Abro os 147 relatos e escolho os que servem: contam algum fato e tiram dele uma conclusão. Valem os 40
   primeiros pela ordem do código. A escolha é feita sem ver resposta nenhuma.
2. `gerar.py` escreve as respostas da TEIA e as de uma regra simples (corta na primeira palavra de
   conclusão) e embaralha. Dou as notas sem abrir a chave.
3. Quatro notas de 0 a 2 por resposta:
   - percebido: 2 certo; 1 incompleto ou com opinião junto; 0 errado ou faltando;
   - concluído: 2 certo; 1 em parte; 0 errado ou faltando;
   - outra conclusão: 2 plausível, diferente e com teste que serve; 1 honesta, mas vaga; 0 sem sentido ou repetida;
   - português: 2 claro; 1 com tropeço; 0 confuso. Erro que já estava no relato não conta.

## Portões (congelados)
1. TEIA com pelo menos 70% dos pontos.
2. Pelo menos 10 pontos percentuais acima da regra simples, com intervalo de 95% acima de zero.
3. Outra conclusão: nota 2 em pelo menos metade e nota 0 em até 20%.
4. Nota 0 em percebido e em concluído: até 15% cada.
5. Os dois modelos somados até 100 KB, até 5 ms por resposta e até 50 MB.
6. Mesmo modelo e mesmas respostas com PYTHONHASHSEED 1 e 2.

## Limites já conhecidos
As notas são minhas, e o jeito de escrever pode revelar qual resposta é da TEIA. Passar aqui não conclui a
unidade: a experiência do copo precisa ser feita por uma pessoa, e isto não é uma conversa livre.
