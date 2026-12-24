# v107 — responder em português a partir da relação (protocolo)

Dentro do lote v103 a v107, autorizado pelo Flavio em 22/12/2026 (ver `ESTADO_ERA_II.json`). Base: `cdad9be`. A v106 foi negativa; se a v107 também for, o lote para.

## Pergunta

Treinada com 60 respostas alinhadas (a resposta como árvore formal e o português certo) e as partes de cada uma, a TEIA escreve em português correto respostas com combinações que nunca viu, encaixando moldes, sem escolher palavra por palavra?

- **Nula:** menos de 11 em 12 (91,7%) frases exatamente certas em alguma das três formas, ou erro calado acima de 3%.
- **Alternativa:** pelo menos 91,7% em cada forma, com erro calado de até 3%.

"Certa e legível" quer dizer igual, letra por letra, à frase do gerador. Uma frase com o número certo e o nome errado conta como erro.

## Dados

`respostas.py` sorteia respostas de três formas, com a conta da relação e os valores (seções 13 e 40 do Plano Mestre):

| Forma | Exemplo |
|---|---|
| valor | "O comprimento de onda final é 20 m/s ÷ 10 Hz = 2 m." |
| com premissa | "Com a velocidade constante, o período final é 1 ÷ 50 Hz = 0,02 s." |
| falta | "Falta saber a velocidade final. Supondo que não mude, o comprimento de onda final será 2 m." |

| Desenvolvimento (treino) | Retidas (teste final) |
|---|---|
| grandeza pedida: λ ou T | grandeza pedida: f ou v |
| premissa: v | premissa: f, λ ou T |
| o que falta: v | o que falta: f, λ ou T |

Os nomes e unidades de todas as grandezas aparecem no treino (sozinhos e dentro das contas), mas nunca nos papéis em que o teste os põe. Os números do teste são novos. O treino traz as partes de cada resposta alinhadas (como "q(20;m/s)" ↔ "20 m/s"), como na v105.

**Controle:** as mesmas instâncias com os textos do treino embaralhados entre as formas.

Sementes finais: `<sha256 de teia1070.py>:<0 a 29>`, 30 instâncias com 12 respostas por forma (1.080 frases). Autoavaliação: a mesma IA escreve o gerador, o candidato e a avaliação.

## Linha de base no desenvolvimento (24 instâncias)

Acerto / erro calado / não sei, em %. [Arquivo](linha-de-base.txt).

| Forma | copia (texto da resposta mais parecida) | troca (a mais parecida da mesma forma, com os números trocados) |
|---|---|---|
| valor | 18,1 / 81,9 / 0 | 100 / 0 / 0 |
| com premissa | 8,7 / 91,3 / 0 | 100 / 0 / 0 |
| falta | 17,0 / 83,0 / 0 | 100 / 0 / 0 |

No desenvolvimento, trocar os números basta, porque os nomes se repetem. O teste retido troca os nomes de papel.

## Portões, fixados antes do candidato

**Técnico:** suíte sem regressão nas duas modalidades; respostas iguais com outro `PYTHONHASHSEED`; nenhuma dependência nova; módulos anteriores intactos; sem `eval` nem `exec`.

**Científico, todos obrigatórios, no teste retido:**
1. Pelo menos 91,7% (11 em 12) de frases exatamente certas em cada forma.
2. Erro calado médio de até 3%.
3. Utilidade (acertos menos erros calados) acima da copia e da troca, com os dois intervalos de 95% acima de zero.
4. Controle: acerto de até 5%.
5. Representação mediana de até 64 KiB, treino p95 de até 2 s, escrita p95 de até 20 ms por frase e pico de memória do treino mais 36 frases de até 32 MiB (medido com `tracemalloc`).

**Estimativa:** entre 45% e 65%. Julgamento calibrado, não teste estatístico; a v105, com o mesmo mecanismo de moldes no sentido contrário, foi aprovada (97,5%), mas aqui a frase inteira precisa sair exata e as grandezas mudam de papel. Riscos: moldes gerais de duas lacunas podem faltar para formas que aparecem pouco (inverso, falta); moldes específicos demais podem ganhar dos gerais e escrever a grandeza errada.

## Adendo: segundo candidato (antes de escrevê-lo)

O primeiro candidato (`a96081e`) reprovou nos portões 1 e 5: 100% de frases certas na forma "valor", 0% na forma "com premissa" (só "não sei") e 65,6% na forma "falta", sem nenhum erro calado; a escrita p95 foi de 45 ms. [Saída](bruto-candidato1.json).

Olhei só as médias por forma, não as frases retidas. A causa está no treino: a premissa e o que falta são sempre a velocidade, então o molde geral "com(#1;#2)" nunca junta dois exemplos diferentes e não é aceito. O segundo candidato aceita trocar por lacuna um item do léxico fixo dentro de um molde já apoiado por recheios diferentes. As retidas continuam as mesmas (não há outra divisão possível das quatro grandezas); as sementes mudam com o novo SHA-256.

**Correção na medição de custo, declarada:** o primeiro candidato teve o tempo medido com o `tracemalloc` ligado, o que deixa o Python duas a três vezes mais lento. Para o segundo, o tempo é medido sem ele e o pico de memória numa passada separada. Os limites não mudam. Pelo tempo medido com `tracemalloc`, o primeiro candidato também reprovaria no custo; isso fica registrado.

**Estimativa para o segundo candidato:** entre 55% e 75%.
