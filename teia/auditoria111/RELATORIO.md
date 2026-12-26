# v111 — pedidos em português para comandos do QUANTUM (relatório)

**Resultado: negativo nos dois candidatos (portão 1, acerto de 95%).** O segundo candidato acertou
87,9% dos pedidos com frases novas, **sem nenhum comando errado em 1.800** e sem nenhum "criar nota"
indevido; nos outros 12,1% disse "não sei". Ganhou com folga das regras escritas à mão em utilidade
(+5,9 pontos, intervalo de 95%: +3,3 a +8,6), porque as regras erram calado em 9,0% dos pedidos e
sugerem "criar nota" indevido 16 vezes. Autoavaliação.

Protocolo: [PROTOCOLO.md](PROTOCOLO.md) (`8248249`), adendo `8b8e97e`. Candidatos: `e5ac453` e `549a3ac`.

## Números (30 instâncias, 60 pedidos cada)

Acerto / erro calado / não sei, em %.

| Método | 1º candidato, RETIDAS | 2º candidato, RETIDAS2 |
|---|---|---|
| TEIA (`teia1110.py`) | 90,3 / 2,6 / 7,1 | **87,9 / 0,0 / 12,1** |
| busca (frase mais parecida) | 61,5 / 38,5 / 0 | 69,9 / 30,1 / 0 |
| regras (palavras-chave à mão) | 96,1 / 3,9 / 0 | 91,0 / 9,0 / 0 |
| controle (comandos embaralhados) | 3,9 / 49,1 / 46,9 | 3,7 / 50,5 / 45,8 |

Comandos indevidos: TEIA 2,6% e depois **0,0%**; regras 3,9% e 6,8%; busca 38,5% e 30,1%.
"Criar nota" indevido: TEIA 0 e 0; regras 19 e 16; busca 14 e 0.

Portões do 2º candidato: 1 (acerto ≥ 95%) **reprovado**; 2 (indevidos ≤ 1%), 3 (nenhuma nota indevida),
4 (utilidade: +48,0 pontos sobre a busca, +5,9 sobre as regras), 5 (controle 3,7%) e 6 (custo)
aprovados. Custo: modelo de 17 KB, treino de 4 ms, resposta de 0,17 ms (p95 0,44 ms), pico de 0,5 MB.

Técnico: respostas iguais com `PYTHONHASHSEED` 1 e 2; suíte da TEIA com 371 testes nas duas
modalidades; sem dependência nova; sem `eval` nem `exec`; a TEIA não importa o QUANTUM.
Recontagem separada: [revisao_separada.py](revisao_separada.py) e [revisao.log](revisao.log), que
conferem com `avaliar.py`.

Comparação externa (fora dos portões): o reconhecedor A2 do QUANTUM (`proposta_comando.py`), rodado a
partir da raiz sobre as mesmas frases, acertou 5,6% e 4,8%. Ele foi feito para poucas frases fixas e
manda o resto para a conversa; os 4,9% de "indevidos" dele são argumentos mais longos ("tudo sobre
fotossíntese").

## O que deu errado

- **1º candidato:** quase todo o erro veio de uma frase: "Me mostra como anda o computador agora."
  virou `status`, porque "agora" só aparecia em frases de `status` e uma palavra própria decidia sozinha.
- **2º candidato:** a palavra repartida e a conferência pelos pedaços zeraram o erro, mas o "não sei"
  subiu. Ele vem de três frases do teste: "Esse link é seguro mesmo? …" (uma palavra nova, "mesmo",
  entre "seguro" e o link), "Diz a versão, por favor." e as frases com "por favor" no meio. "por" é a
  palavra que vem antes do argumento em "Já passei por …" (experiências); com "por favor", a TEIA vê
  duas leituras possíveis e prefere não responder.

## Lição

Para comandos, a TEIA já é segura: nas duas medições, zero "criar nota" indevido, e no segundo
candidato zero comando errado, com 0,2 ms por pedido e 17 KB. O que falta é tolerar palavras de
cortesia e de reforço ("por favor", "mesmo", "tudo") entre a palavra-guia e o argumento. Caminho
sugerido: aprender quais palavras aparecem em frases de muitos comandos (cortesia) e ignorá-las na
busca do argumento, e medir com frases que tenham essas palavras em lugares novos.

O módulo é opcional e não está ligado ao QUANTUM.
