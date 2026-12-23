# v112 — perguntas sobre o próprio QUANTUM (relatório)

**Resultado: negativo nos dois candidatos (portões 1 e 4).** O segundo candidato respondeu certo 85,7%
das perguntas novas, **sem nenhuma resposta errada em 1.080** (nenhum comando errado, nenhum "não há
comando" falso); no resto disse "não sei". A meta era 91,7%. Nas perguntas finais (`RETIDAS2`) a busca
da pergunta mais parecida acertou 100% e as regras 97,7%: os objetivos novos ficaram parecidos demais com
os do treino, o que favoreceu a busca. Autoavaliação.

Protocolo: [PROTOCOLO.md](PROTOCOLO.md) (`e145cf3`), adendo `6e21054`. Candidatos: `c7a272a` e `6138822`.

## Números (30 instâncias, 36 perguntas cada)

Acerto / erro calado / não sei, em %.

| Método | 1º candidato, RETIDAS | 2º candidato, RETIDAS2 |
|---|---|---|
| TEIA (`teia1120.py`) | 84,3 / 2,7 / 13,1 | **85,7 / 0,0 / 14,3** |
| busca (pergunta mais parecida) | 84,8 / 15,2 / 0 | 100 / 0 / 0 |
| regras (nome do comando ou palavras-chave) | 92,4 / 7,6 / 0 | 97,7 / 2,3 / 0 |
| controle (respostas embaralhadas) | 59,5 / 1,6 / 38,9 | 5,4 / 3,5 / 91,1 |

Portões do 2º candidato: 1 (acerto ≥ 91,7%) **reprovado**; 2 (comando errado ≤ 1%: 0%), 3 (erro calado
≤ 3%: 0%), 5 (controle 5,4%) e 6 (custo) aprovados; 4 (utilidade) **reprovado**: −14,3 pontos contra a
busca e −9,6 contra as regras. Custo: modelo de 31 KB, treino de 4 ms, resposta de 0,2 ms, pico de 0,8 MB.

Técnico: respostas iguais com `PYTHONHASHSEED` 1 e 2; suíte da TEIA com 379 testes nas duas modalidades;
a v111 não foi mudada (a v112 só a estende); sem dependência nova, `eval` ou `exec`; a TEIA não importa o
QUANTUM (o manual é cópia de texto da ajuda). Recontagem separada: [revisao_separada.py](revisao_separada.py)
e [revisao.log](revisao.log), que conferem com `avaliar.py`.

## O que deu errado

- **1º candidato:** a busca do nome do comando no manual achou o verbo "ler" em "ler sobre um termo na
  Wikipédia" e respondeu `ler`; "pedir comida" virou `propor melhorias` só pela palavra "pedir". Como a
  busca de nomes não depende do treino, o controle também acertava muito (59,5%).
- **2º candidato:** sem a busca de nomes e com a trava "palavra sozinha fraca não decide", o erro foi a
  zero, mas a TEIA ficou cautelosa demais: "Preciso ler um link que recebi. Como faço?", "O que acontece
  se eu digitar ajuda?" e "Preciso pedir uma auditoria do seu código" viraram "não sei".
- **Desenho do teste:** os objetivos de `RETIDAS2` ficaram próximos dos do treino ("criar uma nota nova"
  e "criar uma nota"), e por isso a busca acertou tudo. O teste mediu menos generalização do que devia.

## Lição

Nas duas versões do lote, a TEIA aprendeu a não errar (zero resposta errada nos segundos candidatos),
mas ainda diz "não sei" demais com frases novas. Nos dois casos, o que falta é separar as palavras de
moldura ("preciso", "como faço", "o que acontece se", "por favor") das palavras de conteúdo, aprendendo
quais palavras aparecem com muitos comandos. Um teste futuro deve medir a distância entre as frases do
teste e as do treino antes de rodar, para que a busca não ganhe por semelhança.

O módulo é opcional e não está ligado ao QUANTUM.
