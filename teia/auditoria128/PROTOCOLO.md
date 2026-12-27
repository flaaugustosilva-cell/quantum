# Protocolo da v128: onde começa e termina o assunto do pedido

Escolha do Flavio no cartão de 24/12/2026 ("Corrigir os pedidos primeiro"): até 2 tentativas, só em `teia/`,
nada no QUANTUM. Enviado com a prova, antes do modelo.

## Por quê
A v127 entendeu 85 de 114 pedidos (v121: 64), mas reprovou porque errava o assunto: "Procura logo vulcões
ativos na internet" virava "logo vulcões ativos". A v128 só mexe nisso e no corte das sugestões à toa.

## Desenvolvimento
Pode usar tudo que já foi aberto nas provas da v121 e da v127 (pedidos e modelos de frase), as partes de
treino e dev dos textos públicos e as classes de palavra anotadas por pessoas nos textos UD (partes de treino).
Não pode usar: `pedidos.txt` e `modelos.py` desta pasta, as frases do Flavio, as partes de teste.

## Provas
- `pedidos.txt`: 114 pedidos novos, escritos pelo Claude, muitos com palavras soltas ("logo", "aí", "pra mim").
- 30 lotes (1.800 pedidos) com os modelos e cortesias novos de `modelos.py`.
- 1.716 frases privadas do Flavio, 483 mensagens do OpenAssistant e 2.930 do MASSIVE pt-BR: as mesmas da
  v127, em que só vi os totais. Reusar a prova é um limite, e o relatório precisa dizer isso.

## Portões (os mesmos da v127, congelados)
1. Pedidos escritos: pelo menos 12 certos a mais que a v121, e no máximo 3 errados.
2. Conversa do Flavio: sugestão em até 1%.
3. OpenAssistant: até 1%. MASSIVE: até 0,5%.
4. Lotes: no máximo 1 ponto de acerto abaixo da v121, e até 1% de erro.
5. Modelo até 200 KB comprimido e resposta até 5 ms (95% das vezes).
6. Mesmos números com PYTHONHASHSEED 1 e 2.

Chance estimada antes de começar: 50% a 65%.

## Segunda tentativa (escrita antes de rodar a prova nova)
O 1º candidato reprovou por pouco (`candidato1/`): 80 certos contra 69 da v121 (pedia 12 a mais), 15 sugestões à
toa em 2.930 do MASSIVE (até 14) e 42 erros nos lotes (até 18), quase todos de "quando puder" e "pra gente".

O que mudou: endereço, arquivo e código contam como pista do comando; oração sem palavra de pedido ("Olha,")
não conta; "quando puder" e parecidos saem do fim; "na Chapada" (nome próprio) fica; cortes de nota ajustados.
Os 114 pedidos e os modelos já abertos viraram desenvolvimento.

Prova nova: `pedidos2.txt` (114) e lotes com `modelos2.py`. As frases do Flavio, o OpenAssistant e o MASSIVE são os
mesmos (só os totais foram vistos). **Portões iguais.** É a última tentativa.
