# Origens dos componentes

| Pasta | Origem (privada, salvo indicação) | Commit importado | Regra |
|---|---|---|---|
| `teia/` | `flaaugustosilva-cell/QUANTUM-Teia-Cognitiva`, `experimental/v100` | `5609403a9ad63ab00f7fb1bdf6fa462775c10402` | Marco congelado: não editar aqui |
| `quantum/` | `flaaugustosilva-cell/quantum`, `main` | `0d75295217025fb552648de601749e1dbb91df83` | Desenvolver na origem, pelas regras dela |
| App | `quantum/universidade/` (fonte única); espelho público `universidade-pessoal-app` `main` `770dc7e` | incluído acima | Não editar o público |
| Guardião | `quantum/guardiao/` (processo separado) | incluído acima | Arquivo governado |
| Ponte do botão Q | `quantum/ponte/` | incluído acima | Arquivo governado |

`app/` e `guardian/` do Plano Mestre (seção 9) correspondem a `quantum/universidade/` e `quantum/guardiao/`.
Eles não foram movidos: o manifesto de governança, os testes e o espelho do App usam esses caminhos.
Os commits de junção mantêm os dois históricos como ancestrais. O planejamento da Era II fica na origem,
em `planning/era-ii-linguagem` `c74833b` (v100 mais quatro documentos); aqui há só esta referência.
