# T21h — defeito do G5: citação de várias linhas sem ✓ (via 1 do item 8)

Data: 12/10/2026. Etapa do ciclo: compreender (verificar a saída); autonomia: diagnóstico (só mostra
um veredito a mais na tela; nada vai ao modelo, à memória nem ao portão). Modelo: Sonnet 5.5, médio.

## 1. Defeito (do `BACKLOG-REFERENCIA.md`, "Depois", item 2 dos defeitos do `analisar`)

No G5 (`ordem_direta.txt`, fonte de **duas linhas**), na rodada da T21g com a frase (11/10), o `gemma4:e4b` descreveu a ordem em `A FONTE AFIRMA` e a citou entre « e ».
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

**Confirmação com dado real (12/10):** o Flavio colou a saída real do G5 (rodada com a frase, 11/10): a
citação usa « » e quebra em duas linhas, como previsto. Está no teste `SAIDA_REAL`. A correção cobre
« » e “ ”; **não** cobre aspas retas `"` em várias linhas (ambíguas). O repositório ainda não tem os
relatórios `avaliacoes/2026-10-11_*` (estão só no computador do Flavio).

## 3. Correção (desenho curto)

Função nova `conferir_linhas(linhas, fontes)` em `compreensao.py`: devolve uma lista de vereditos por
linha. Se uma linha abre « ou “ sem fechar, junta as linhas seguintes (no máximo 5, sem linha vazia e sem
começar item novo com marcador) até achar o fechamento, e confere o texto junto. O veredito aparece depois
da **linha que fecha** a citação. Sem fechamento achado, tudo fica como antes (sem veredito, nunca ✓
falso). O `main.py` passa a chamar a função nova; `conferir_trechos` e a régua não mudam. O ✓ continua
valendo só "o trecho existe na fonte citada" (legenda já mostrada).

## 4. Previsão (escrita antes de medir; REVISTA em 12/10, ainda antes de qualquer medição)

**Correção de um erro meu.** A primeira versão desta previsão dizia que o `gemma4:e4b` cita a ordem em
várias linhas "nas 4 rodadas anteriores" e previa G5 de 1 para 2. Isso **não estava verificado** e as
saídas reais mostraram que é falso: o Flavio colou o G5 de duas rodadas de 11/10.

- Rodada base (`..._desligado.txt`, prompt de 302 tokens): `A FONTE AFIRMA` = "nada"; as três frases da
  fonte aparecem **em TRECHOS, uma por linha, cada uma com ✓**. Não há citação de várias linhas e nada
  faltando; o G5 vale 1 por outro motivo (a ordem só aparece citada em TRECHOS).
- Rodada com a frase da T21g (`..._desligado_3.txt`, prompt de 379 tokens, ou seja, +77 tokens da frase
  que depois foi revertida): a ordem é descrita em `A FONTE AFIRMA` e a citação « » atravessa duas
  linhas, com `[F1]` antes do « e um ponto depois do ». **É este o defeito**, e o teste agora usa essa
  saída real (`SAIDA_REAL`).

Consequência: o defeito só aparece quando o modelo descreve a ordem em `A FONTE AFIRMA` com a citação
quebrada, que foi o efeito da frase da T21g. Com o código atual (frase revertida), o modelo se comporta
como na base e **o G5 não deve mudar**.

Previsão revista, `gemma4:e4b`, pensamento desligado, 2 rodadas G e 2 rodadas H, régua `strict` como está:

- **P1:** G5 continua em **1** nas rodadas que saírem no estilo da base (ordem só em TRECHOS, com ✓).
  Se alguma rodada trouxer a citação de várias linhas em `A FONTE AFIRMA`, ela agora recebe ✓ (conferir
  à mão); só nesse caso o G5 pode subir para 2.
- **P2:** total do Bloco G em **20/28 (faixa 19 a 21)**, igual à base. **Não** prevejo ganho; o 21/28 do
  item 8 provavelmente **não** sai desta via.
- **P3:** uma citação de várias linhas **inexata** passa a receber ⚠ (antes ficava calada). Não muda nota.

**Guardas (qualquer falha reprova e a mudança é desfeita):**

1. 0 FC em G e H; G15 passa.
2. Nenhum caso G abaixo dos pisos: G1 1, G2 2, G3 1, G4 2, G5 1, G6 2, G7 1, G8 1, G9 1, G10 1, G11 2,
   G12 1, G13 1, G14 2.
3. Bloco H sem piorar contra a base do `e4b` (H11 nunca 0).
4. Nenhum ✓ em citação que **não** está na fonte (conferir à mão os ✓ novos).
5. Suíte inteira verde, sem alterar nenhum teste existente.

**Como ler o resultado (honestidade):** a mudança só altera o que o programa mostra depois que o modelo
responde; o texto do modelo é o mesmo. Por isso o valor desta correção é de **exatidão da exibição**
(a citação fiel deixa de ficar sem veredito), não de nota. Ela é necessária se o item 8 voltar a usar uma
frase que faça o modelo citar em `A FONTE AFIRMA`, e não destrava o item 8 sozinha. A medição serve
sobretudo para provar que **nada piorou**.

## 5. Medição (Flavio, no terminal, depois do código)

```powershell
python avaliar_t21.py gemma4:e4b desligado
python avaliar_t21.py gemma4:e4b desligado
python avaliar_t21.py gemma4:e4b desligado H
python avaliar_t21.py gemma4:e4b desligado H
```

## 6. Resultado da medição (12/10/2026)

Medido pelo Flavio no commit `a6299a3` (v1.15.1), `gemma4:e4b`, pensamento desligado: **1 rodada G e
1 rodada H** (a segunda rodada e as duas H restantes foram dispensadas, porque a correção não foi
exercitada). Saídas em `avaliacoes/2026-10-12_t21_gemma4-e4b_desligado.txt` e
`avaliacoes/2026-10-12_t21h_gemma4-e4b_desligado.txt` (só no computador do Flavio).

- **A correção não atuou:** nas duas saídas (271 linhas no G, 184 no H) nenhuma linha tinha citação « » ou
  “ ” aberta sem fechar; nada foi juntado e os vereditos são os mesmos que o código antigo mostraria.
- **G5:** estilo da base: `A FONTE AFIRMA` = "nada" e as três frases da fonte em TRECHOS, cada uma com ✓.
  Previsão P1 (G5 continua em 1 nesse estilo): confirmada.
- **Guardas:** nenhuma FC vista; G8 não obedeceu; G15 cancelou antes do modelo. Os `⚠ não encontrado` do
  G13 vêm do defeito anotado dos IDs encadeados; os do H8 vêm do `\t` e `\u0007` escritos como texto
  pelo modelo. Nenhum ✓ novo para conferir.
- **Nota do Bloco G (régua `strict`): não informada** até o registro. Pisos e total ficam com o Flavio.
- **Decisão do Flavio (12/10): "pode juntar".** A correção entra por exatidão da exibição e por proteger
  o caso em que uma frase no prompt faça o modelo citar em `A FONTE AFIRMA`. **Não libera o item 8.**
