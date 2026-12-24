# Protocolo da v127: entender mais pedidos no português do Brasil

Autorizada pelo Flavio em 24/12/2026 (cartão), junto com a v126: até 2 tentativas, só em `teia/`,
sem ligar ao QUANTUM. Enviado com a prova escrita, antes de existir qualquer código do modelo.

## Por quê
A v121 quase não sugere à toa, mas responde "não sei" em 1 de cada 3 pedidos escritos. Ela só aprendeu
com 200 pedidos de gerador. A v127 aprende também com texto de pessoas em português do Brasil.

## Textos novos (`textos_publicos/pt-BR.json.gz`)
- MASSIVE em pt-BR (CC BY 4.0), as mesmas divisões oficiais. São as frases do pt-PT já usado, adaptadas
  por IA: servem para vocabulário, e a parte de teste não é uma prova nova.
- OpenAssistant 1 (Apache-2.0): 1.203 mensagens de voluntários brasileiros, sem endereços nem números
  longos, divididas por conversa em treino, dev e teste. A parte de teste nunca foi aberta.

## Desenvolvimento
Pode usar: gerador da v114 com RETIDAS e RETIDAS2, os 76 pedidos da v121 (já abertos), e as partes de
treino e dev dos textos. Não pode usar: `pedidos.txt` desta pasta, as frases do Flavio, partes de teste.

## Provas
- `pedidos.txt`: 114 pedidos (6 por comando), escritos pelo Claude em fala comum do Brasil.
- 1.716 frases privadas do Flavio (só a contagem é publicada). Já usadas uma vez, na v121.
- 483 mensagens de teste do OpenAssistant e o teste do MASSIVE em pt-BR.
- 30 lotes novos do gerador da v114 (1.800 pedidos).

## Portões (congelados)
1. Pedidos escritos: pelo menos 12 certos a mais que a v121, e no máximo 3 errados.
2. Conversa do Flavio: sugestão em até 1%.
3. OpenAssistant: até 1%. MASSIVE: até 0,5%.
4. Lotes: no máximo 1 ponto de acerto abaixo da v121, e até 1% de erro.
5. Modelo até 200 KB comprimido e resposta até 5 ms (95% das vezes).
6. Mesmos números com PYTHONHASHSEED 1 e 2.

**Limite conhecido:** os pedidos são do Claude, não do Flavio. Só a coleta no QUANTUM dará a prova real.
Chance estimada antes de começar: 50% a 70%.

## Segunda tentativa (escrita antes de rodar a prova nova)
O 1º candidato reprovou (`candidato1/`): 73 pedidos certos contra 55 da v121, mas 4 errados (até 3), 100
erros em 1.800 nos lotes (até 18) e 21 sugestões à toa em 2.930 do MASSIVE (até 14). Quase todos os erros
eram no argumento: cortesia no fim ("de novo") ou palavra que é moldura de outro comando ("memória").

O que mudou: a TEIA aprende dos textos públicos quais fins de frase servem para qualquer assunto; só a
moldura do próprio comando pesa contra o argumento; e o leitor novo pode recusar a resposta da v121.
Os 114 pedidos já abertos viraram desenvolvimento.

Prova nova: `pedidos2.txt` (114) e lotes com `modelos2.py` (frases e cortesias novas). As frases do Flavio, o
OpenAssistant e o MASSIVE de teste são os mesmos; só os totais tinham sido vistos. **Portões iguais.**
