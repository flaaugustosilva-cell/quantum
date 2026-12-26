# Protocolo da v131: achar no texto a frase que responde, ou dizer "não sei"

Autorização do Flavio no cartão de 26/12/2026 ("Autorizar a v131 e a v132"): até 2 tentativas, só em `teia/`,
nada no QUANTUM. Enviado com o modelo treinado, antes de abrir a prova.

## Treino e prova
- Treino: 30 mil perguntas do `train` do SQuAD em português (traduzido por máquina). Escolhas feitas em 2.740 perguntas
  de outros assuntos do mesmo `train` e em 453 do FaQuAD fora da reserva: v131 78,4% e 87,4%; regra simples 72,3% e 82,1%.
- Prova: `../provas_publicas/` (359 perguntas do FaQuAD e 1.000 do SQuAD, e as mesmas 1.359 com um texto que não
  responde). Nenhuma foi aberta. Limite: os totais da regra simples no FaQuAD, com a reserva junto, eram conhecidos.
- "Não sei" numa pergunta que tem resposta conta como erro. A regra simples nunca diz "não sei".

## Portões
1. SQuAD: pelo menos 5 pontos acima da regra simples (BM25).
2. FaQuAD: não perde da regra simples.
3. "Não sei" em pelo menos 80% das perguntas com texto que não responde (as duas origens juntas).
4. Modelo até 2 MB comprimido; resposta até 20 ms em 95% das vezes.
5. Mesmos números com PYTHONHASHSEED 1 e 2.

Chance estimada: 60% a 75% (no cartão, antes do desenvolvimento, era 45% a 60%).

Se houver segunda tentativa: outras 1.000 perguntas da parte `validation` do SQuAD, sorteadas entre as que não saíram
nesta prova; o FaQuAD seria repetido, só com os totais vistos. Portões iguais.
