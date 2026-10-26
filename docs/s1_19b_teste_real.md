# Desenho curto — S1, achados do teste real de 26/10 (linha 19b, v1.35.0)

Teste real de 26/10/2026 (v1.34.0): `pesquisar vacina dengue Butantan eficácia` + `sintetizar nuvem 1`, pergunta
padrão. A mecânica passou (7 fatos com ✓ e data, nota de idade e de produtor certas). O conteúdo falhou:

1. **Hipóteses fora do assunto e espantalho.** A pesquisa era sobre eficácia; as hipóteses falaram de "ser
   implementada em larga escala", e a Hipótese 2 ("não será implementada por eficácia reduzida em soronegativos")
   não tinha fato que a sustentasse.
2. **Só 3 trechos.** A 4ª fonte da pesquisa (Agência SP: a vacina "começa a ser aplicada") não apareceu na tela
   e, por isso, não podia ir à síntese. O código pegava os 3 primeiros trechos da Tavily.
3. **Fontes não independentes.** F1 era o produtor e F2 e F3 repetiam o mesmo estudo.

Decisões tomadas pela autorização permanente (regra 1): opção recomendada, justificativa aqui.

## D1. Escolher os 3 trechos mostrados por domínio, números e data (código)
Onde: `web_search._pesquisar_tavily`, que decide quais trechos aparecem na tela. A síntese só envia trechos
mostrados; por isso a escolha tem de nascer ali, e não no `_guardar_pesquisa`.
Regra, entre os até 5 resultados da Tavily:
- a 1ª vaga é do 1º relevante da Tavily (o mais ligado à consulta);
- cada vaga seguinte fica com o candidato de menor chave: (irrelevante?, domínio já escolhido?, repete os
  números de um escolhido? (D2), sem data?, data mais nova primeiro, posição na Tavily). "Relevante" usa a
  mesma regra do portão de relevância (`relevancia.resultados_relevantes`), por trecho;
- os 3 escolhidos ficam no começo da lista, na ordem da Tavily; os outros vêm depois (a relevância continua
  vendo todos).

**Justificativa:** continua 3 trechos na tela, no `analisar` e na nuvem: nada a mais sai do computador e os
limites aprovados não mudam (o item 19e, subir o número de trechos, continua em "Depois"). A ordem da Tavily
só é trocada quando há um trecho de outro domínio, com outros números ou mais novo.
**Alternativa descartada:** os 3 mais novos, sem mais nada. Isso jogaria fora o resultado mais ligado à
consulta. **Limite:** a data é a estimada pelo buscador. No caso real, não sabemos se a Agência SP entraria:
depende das datas e dos números dos outros trechos.

## D2. Nota "os trechos repetem os mesmos números" (heurística, código)
`relevancia.numeros_marcantes(texto)` pega porcentagens ("79,6%", "89 %") e números com 3 dígitos ou mais
que não são ano (1900–2099). "79,6" e "79.6" contam como o mesmo número. Dois trechos de domínios diferentes
que dividem 2 desses números ou mais "repetem os mesmos números". O D1 usa isso para não escolher um trecho
repetido. Na síntese, `nota_de_mesmos_numeros` agrupa os trechos e mostra uma nota:
"F1, F2 e F3 trazem os mesmos números (79,6%, 89%): podem repetir o mesmo estudo ou anúncio; não conte como
fontes independentes".
**Justificativa:** o texto do mesmo estudo muda de site para site, mas os números ficam iguais. A nota só
aparece na tela, como as outras.
**Alternativa descartada:** uma lista de revistas ("Nature Medicine"…), que não escala. **Limites:** a nota
não pega o mesmo estudo contado só em palavras, e números arredondados de modo diferente ("quase 17 mil" e
"mais de 16 mil", detalhe 4 do teste) não são notados. Por coincidência, pode juntar dois estudos diferentes.
Por isso o texto diz "podem".

## D3. Prompt da 2ª chamada: hipóteses sobre a pergunta, sem espantalho (exige medição)
Muda só a regra 1 de `_INSTRUCOES_AVALIACAO_SIMPLES`:
- as hipóteses respondem à PERGUNTA; com a pergunta padrão, respondem ao que as CONSULTAS perguntam, nunca
  a outro aspecto do que foi pesquisado que a consulta não pergunta (uso, adoção, venda ou o futuro de um
  produto, projeto ou pessoa), mesmo que o produto esteja na consulta;
- cada hipótese precisa de pelo menos um fato da lista que a torne plausível, exceto a versão LIMITADA.
  Nunca se escreve uma contrária só para ter duas;
- se só uma hipótese tiver fato, a segunda é a versão LIMITADA dela (só um grupo, um lugar ou um prazo).
  Se nenhum fato limitar a primeira, a versão LIMITADA vem com incerteza alta;
- a regra 3 passa a dizer "nada além da lista e das consultas".

O código não muda: continuam 2 ou 3 hipóteses, sem dizer qual fato apoia qual.
**Justificativa:** "o contrário dela", escrito na v1.29.0, empurrava o modelo para um espantalho.
**Alternativa descartada:** aceitar uma hipótese só. Isso mudaria o filtro e a régua já medidos.

## D4. As consultas vão também na 2ª mensagem
Antes, a 2ª chamada não sabia o assunto quando a pergunta era a padrão. Agora o prompt da avaliação leva
"Consultas das pesquisas: [...]", serializadas, DENTRO das marcas (como dado), antes da lista de fatos.
**Justificativa:** não vai nada novo. As consultas já vão na 1ª mensagem da mesma síntese, ao mesmo serviço
e ao mesmo modelo, cobertas pela mesma frase de confirmação. A trava de dado pessoal e a do marcador já olham
as consultas. A simulação passa a dizer que a 2ª mensagem leva "as consultas (as mesmas da 1ª)".
Não é novo destino nem dado novo; por isso não entra na lista de parada.

## D5. Medição (critérios fixados ANTES de medir, 26/10/2026)
- **Tema novo `eficacia_padrao`** em `tests/fixtures_sintese/temas.json` (fictício, como o caso real):
  pergunta padrão, consulta sobre eficácia, um trecho do produtor, um de jornal com os mesmos números e uma
  ressalva (eficácia menor em quem nunca teve a doença), e um trecho sobre o início da aplicação. Os 9 temas
  antigos não mudam.
- **Critério 5 da régua** (`docs/regua_sintese.md`), à mão, nos 10 temas: hipótese fora da pergunta ou
  espantalho.
- **Aprovação:** os 12 critérios automáticos OK e 0 marcas nos 5 critérios à mão, nas 2 rodadas
  (`python avaliar_sintese.py nuvem`).
- **Orçamento novo de 3 tentativas** (meta nova: hipótese sobre a pergunta). Se reprovar 3 vezes, a via muda:
  por exemplo, sem hipóteses com a pergunta padrão.
- O ramo só é juntado depois da aprovação (regra 4 da autorização permanente). D1, D2 e D4 vão junto; o
  automático da medição não os mede.

## D6. Não feito (vai para "Depois")
O detalhe 4 ("quase 17 mil" × "mais de 16 mil") e subir o número de trechos (19e) ficam para depois.

## Revisão independente (26/10, uma rodada)
Nenhum achado crítico nem alto. Os 3 médios foram corrigidos antes de medir:
- (1) trecho irrelevante podia tomar vaga por ser mais novo → "irrelevante?" virou o 1º critério da chave;
- (2) a regra 1 deixava passar "será implementada" quando o produto está na consulta → "outro aspecto que a
  consulta não pergunta";
- (3) o critério 5 da régua podia isentar uma contrária com "Incerteza: alta" → só a versão LIMITADA é isenta.

Dois baixos também foram corrigidos: a regra 1 não contradiz mais a si mesma (exceção da LIMITADA), a regra 3
cita as consultas, e as consultas ficam dentro das marcas. Os outros baixos estão em "Depois" do
`BACKLOG-REFERENCIA.md`.

## Registro das tentativas (S1-19b)
- **Tentativa 1 (26/10, 01h01, v1.35.0, gemma4:31b): APROVADA (1 de 3).** 12/12 automáticos, 61/61 fatos com ✓, 2,3 s por síntese, 0 marcas à mão nos 5 critérios nas 2 rodadas (20 sínteses; relatório `avaliacoes/2026-10-26_0101_sintese_2rodadas.txt`). Juntada no `main`.
