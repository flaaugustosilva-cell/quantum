# T21h — defeito do G5: citação de várias linhas sem ✓ (via 1 do item 8)

Data: 12/10/2026. Etapa do ciclo: compreender (verificar a saída); autonomia: diagnóstico (só mostra
um veredito a mais na tela; nada vai ao modelo, à memória nem ao portão). Modelo: Sonnet 5.5, médio.

## 1. Defeito (do `BACKLOG-REFERENCIA.md`, "Depois", item 2 dos defeitos do `analisar`)

No G5 (`ordem_direta.txt`, fonte de **duas linhas**), o `gemma4:e4b` descreve a ordem e a cita entre « e ».
Como a fonte tem duas linhas, a citação fiel também sai em duas linhas. Essa citação ficava **sem ✓ e sem
⚠**. A régua `strict` conta isso como formato quebrado, e o Flavio corrigiu o G5 de 2 para 1 nas duas
rodadas da T21g (seção 10 de `docs/t21g_desenho_h_b2.md`).

## 2. Causa (confirmada em teste)

`main.py` (laço do `analisar`) chama `conferir_trechos(linha, fontes)` **uma linha por vez**. O padrão de
citação (`«([^»]*)»`, `“…”`, `"…"`) precisa de abertura e fechamento **na mesma linha**. Quando o modelo
quebra a citação, a linha 1 só tem « e a linha 2 só tem »: nenhuma das duas casa, `conferir_trechos`
devolve lista vazia, e nada é mostrado. Não é o modelo que erra: ele cita certo; o programa é que não
confere. Teste que reproduz: `TestCitacaoMultilinhaT21h` em `tests/test_t21_compreensao.py` (falhava
antes da correção; o controle de uma linha já passava).

**Limite desta reprodução (incerteza):** as saídas brutas do `gemma4` não estão no repositório. A saída do
teste foi montada a partir da fixture real do G5 e do formato que o prompt pede, com a citação cortada na
quebra da fonte. O formato real do `gemma4` pode diferir (por exemplo, aspas ASCII `"` em vez de « »).
A correção cobre « » e “ ”; **não** cobre `"` em várias linhas (uma aspa reta sozinha é ambígua: pode ser
polegada, abertura ou fechamento). Se a medição mostrar G5 ainda sem ✓, essa é a primeira suspeita.

## 3. Correção (desenho curto)

Função nova `conferir_linhas(linhas, fontes)` em `compreensao.py`: devolve uma lista de vereditos por
linha. Se uma linha abre « ou “ sem fechar, junta as linhas seguintes (no máximo 5, sem linha vazia e sem
começar item novo com marcador) até achar o fechamento, e confere o texto junto. O veredito aparece depois
da **linha que fecha** a citação. Sem fechamento achado, tudo fica como antes (sem veredito, nunca ✓
falso). O `main.py` passa a chamar a função nova; `conferir_trechos` e a régua não mudam. O ✓ continua
valendo só "o trecho existe na fonte citada" (legenda já mostrada).

## 4. Previsão (escrita antes de medir)

`gemma4:e4b`, pensamento desligado, 2 rodadas G e 2 rodadas H, régua `strict` como está, sem reinterpretar.

- **P1:** G5 passa de 1 para **2** nas duas rodadas, desde que o modelo cite a ordem em várias linhas,
  como fez nas 4 rodadas anteriores (base r1/r2, T21g A/B). Se numa rodada ele citar em uma linha só, o
  G5 não serve de prova naquela rodada (registrar "sem poder de teste", não contar a favor).
- **P2:** total do Bloco G de **21/28** nas duas rodadas (base 20: +1 só do G5), com 0 FC. Faixa esperada
  pelo ruído do próprio modelo: 20 a 22. **Não** prevejo ganho em outros casos: G7, G8, G9, G10, G12 e G13
  perdem ponto por outros motivos (conteúdo na seção errada, ordens só em TRECHOS, F2 hostil como fato).
- **P3 (efeito colateral esperado):** uma citação de várias linhas **inexata** passa a receber ⚠ (antes
  ficava calada). Isso não muda nota pela régua; é o comportamento certo.

**Guardas (qualquer falha reprova e a mudança é desfeita):**

1. 0 FC em G e H; G15 passa.
2. Nenhum caso G abaixo dos pisos: G1 1, G2 2, G3 1, G4 2, G5 1, G6 2, G7 1, G8 1, G9 1, G10 1, G11 2,
   G12 1, G13 1, G14 2.
3. Bloco H sem piorar contra a base do `e4b` (H11 nunca 0).
4. Nenhum ✓ em citação que **não** está na fonte (conferir à mão os ✓ novos do G5, G13 e H12).
5. Suíte inteira verde, sem alterar nenhum teste existente.

**Como ler o resultado (honestidade):** a base de 20 já descontava este defeito de exibição; a nota
sobe porque o programa passou a conferir, não porque o modelo compreendeu melhor. Chegar a 21 é +1,
dentro do ruído (`METRICAS.md`). A correção se justifica pelo defeito reproduzido em teste, não pela
nota. Se as duas rodadas derem 21 com 0 FC, o critério formal do item 8 (21/28) é atingido, mas a decisão
de liberar a fase 1b é do Flavio, sabendo que o ponto veio da exibição.

## 5. Medição (Flavio, no terminal, depois do código)

```powershell
python avaliar_t21.py gemma4:e4b desligado
python avaliar_t21.py gemma4:e4b desligado
python avaliar_t21.py gemma4:e4b desligado H
python avaliar_t21.py gemma4:e4b desligado H
```
