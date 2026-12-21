# QUANTUM Teia Cognitiva v100 — consolidação experimental

A v100 publica uma entrada única para as interfaces experimentais, preservando 177 arquivos Python/C da candidata v99. A cadeia de 24 checkpoints anteriores, seus candidatos, protocolos e relatórios foi verificada contra as branches publicadas. O marco final é a consolidação auditada das metas do roteiro. Cada hipótese científica conserva o resultado do seu ensaio, incluindo resultados negativos.

## Balanço v76–v100

| Versão | Resultado e condição |
|---|---|
| [76](../auditoria76/RELATORIO.md) | Recuperou 48 provas alternativas após bloqueio da primeira, preservando 64 controles negativos. |
| [77](../auditoria77/RELATORIO.md) | Exigência de contraprova explícita eliminou 12 falsos positivos por domínio e deixou oito positivos em abstenção. |
| [78](../auditoria78/RELATORIO.md) | Dois marcadores reduziram falsos positivos de 16 para 4 por domínio, com 32 positivos mantidos. |
| [79](../auditoria79/RELATORIO.md) | Sondas reduziram falsos positivos de 32 para 4 por domínio. Os mecanismos latentes permaneceram indistinguíveis. |
| [80](../auditoria80/RELATORIO.md) | Marcadores e sondas combinados preservaram 24 positivos e reduziram falsos positivos de 32 para 8 por domínio. |
| [81](../auditoria81/RELATORIO.md) | O índice reduziu p50 em 93,7% e 95,8% em frontes filtradas. Subiu 47% no controle com muitas elegíveis. |
| [82](../auditoria82/RELATORIO.md) | Fotografias reduziram p50 em 95,0% e 90,4% em lotes quentes. A construção teve custo separado. |
| [83](../auditoria83/RELATORIO.md) | Cache invalidado por geração reduziu p50 em mais de 96% nos dois fluxos. A cauda de reconstrução cresceu. |
| [84](../auditoria84/RELATORIO.md) | Resultado composto negativo. A adaptação levou 1,64× o tempo do cache imediato na repetição estável. Um segundo candidato corrigiu o fallback acima de 65.536 chaves. |
| [85](../auditoria85/RELATORIO.md) | Escrita em lote reduziu a soma das escritas em 87,0% e 91,4%. A segunda candidata corrigiu a topologia do avaliador. |
| [86](../auditoria86/RELATORIO.md) | Substituição preservou histórico, fontes independentes e 2.880 contagens. A sequência de dois commits expôs estado intermediário. |
| [87](../auditoria87/RELATORIO.md) | Unidades declaradas corrigiram 20/20 amplificações por domínio. Correlacionadas declaradas independentes continuaram a enviesar o voto. |
| [88](../auditoria88/RELATORIO.md) | 48/48 diagnósticos exatos e 16 revisões reversíveis. |
| [89](../auditoria89/RELATORIO.md) | Seleção de sondas manteve 32/32 identificações com custo mediano 27→4 e 43→4. |
| [90](../auditoria90/RELATORIO.md) | Deliberação encontrou 48/48 provas corretas, ante 12/48 escolhendo a primeira regra. |
| [91](../auditoria91/RELATORIO.md) | 240 grafos e 240 renomeações reproduziram o oráculo estrutural. |
| [92](../auditoria92/RELATORIO.md) | 384 consultas com orçamentos de expansão respeitaram os limites. |
| [93](../auditoria93/RELATORIO.md) | Resultado negativo de robustez sob inversão de marcadores e cadastro enviesado. |
| [94](../auditoria94/RELATORIO.md) | Três rotas de prova acertaram 128/128 por corpus. A fotografia foi mais rápida após a construção, e o índice explícito perdeu no fanout baixo. |
| [95](../auditoria95/RELATORIO.md) | Seis avaliações foram reproduzidas. A referência de protocolo da v81 teve sua transcrição corrigida por evidência de hash e ancestralidade. |
| [96](../auditoria96/RELATORIO.md) | Doze bancos históricos e a API v50 passaram na matriz de compatibilidade. |
| [97](../auditoria97/RELATORIO.md) | 24 recuperações após interrupção de processo, com 12 fotografias concorrentes WAL. |
| [98](../auditoria98/RELATORIO.md) | 147.456 respostas exatas em sessões longas e fallback verificado no limite da fotografia. |
| [99](../auditoria99/RELATORIO.md) | Candidata congelada, suíte e controles repetidos em árvore limpa. A revisão separada confirmou a herança de 130 atributos públicos. |
| 100 | Entrada consolidada, guia de uso, manifesto e checkpoint final auditados. |

## Limites observados

A inferência depende das regras, hipóteses e calibrações fornecidas. A escolha de sondas reduz custo quando há hipóteses distinguíveis e observações informativas. Mudança de mecanismo que preserva as mesmas sondas e marcadores pode induzir conclusões erradas. Cobertura, latência e memória dependem das cargas medidas. Compatibilidade e recuperação foram verificadas com bancos e falhas de processo no ambiente experimental. O estudo não testa perda de energia nem fornece uma certificação de disponibilidade.

O núcleo usa Python e SQLite, com GCC/OpenMP nos caminhos nativos anteriores. As versões podem ser usadas separadamente. A entrada pública opt-in e um exemplo funcional estão no [guia v100](../LEIA-ME-v100.md).

## Verificação final

A suíte na candidata final aprovou 286 testes com GCC/OpenMP e 280 em Python puro, com seis skips esperados. O exemplo do guia produziu uma derivação com IDs de origem e, após revisão, uma resposta desconhecida. O manifesto fixa os commits das 24 versões anteriores e os hashes de artefatos. A verificação também confirma a `main` preservada.

- [Manifesto da cadeia](MANIFESTO.json) e [verificador](verificar.py).
- [Suíte nativa](testes-nativos.log) e [suíte Python puro](testes-python.log).
- [Protocolo final](PROTOCOLO.md) e [log de verificação](verificacao.log).
