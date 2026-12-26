# v124: escrever a própria resposta (relatório)

**Resultado do 1º candidato: REPROVADA por um portão.** Em 40 relatos reais novos, a TEIA escreveu
respostas de três partes e fez 70,9% dos pontos, contra 58,1% da regra simples (12,8 a mais; intervalo de
95%: 5,6 a 20,0). Mas na parte "outra conclusão possível" sugeriu algo sem sentido ou repetido em 35% dos
casos (limite 20%) e só foi bem em 35% (mínimo 50%). As notas são do Claude.

| Parte | TEIA | Regra simples |
|---|---|---|
| o que foi percebido | 75,0% | 66,2% |
| o que foi concluído | 92,5% | 70,0% |
| outra conclusão possível | 50,0% | 50,0% (sempre diz que não sabe) |
| português | 66,2% | 46,2% |

Portões: 1, 2, 4, 5 (59 KB, 4,3 ms, 1,4 MB) e 6 (mesmas respostas nas duas sementes) passaram; o 3 falhou.

## O que ela errou
Uma palavra fraca puxava a causa errada: "o livro **chegou** com a capa amassada" virou "a loja demorou
para despachar". No português, os tropeços foram começos cortados ("que que não consegue") e frases sem verbo.

Arquivos: [PROTOCOLO.md](PROTOCOLO.md), [notas.txt](notas.txt), [bruto.json](bruto.json), `contar.py`,
`validos.txt`. As frases das avaliações não estão aqui. O modelo tem pesos aprendidos com textos de licença
CC BY-NC-SA 4.0 (uso não comercial).
