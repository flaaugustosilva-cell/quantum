# QUANTUM Teia Cognitiva v100

`teia1000.Teia` reúne as interfaces acumuladas do projeto. O núcleo executa operações relacionais explícitas sobre observações e regras. As políticas experimentais são ativadas pelas fábricas e métodos escolhidos pelo chamador. As rotinas legadas permanecem disponíveis.

## Uma prova revisável

```python
from teia1000 import RegraDeComposicao, Teia

registro = Teia.abrir_registro_deliberativo(":memory:")
try:
    registro.observar_lote([
        ("e1", ("oficina", "peca", "integra", "modulo"), 1, "inventario"),
        ("e2", ("oficina", "modulo", "instalado_em", "setor"), 1, "mapa"),
    ])
    regra = RegraDeComposicao("integra", "instalado_em", "localizada_em")
    chave = ("oficina", "peca", "localizada_em", "setor")
    leitura = registro.consultar_derivacao_indexada(chave, [regra])
    print(leitura.estado, [p.identificador for p in leitura.prova.premissas])

    registro.revisar("r1", "e2", ativa=False, autor="operador", motivo="correção")
    print(registro.consultar_derivacao_indexada(chave, [regra]).estado)
finally:
    registro.close()
```

Use um arquivo SQLite dedicado no lugar de `:memory:` para preservar observações e revisões entre sessões. Uma derivação guarda a origem nas premissas da resposta. A revisão da evidência muda a próxima consulta. Fotografias destacadas preservam o estado histórico capturado.

| Recurso | Entrada |
|---|---|
| Aquisição durável e substituição atômica | `observar_lote`, `substituir` |
| Prova de duas premissas em SQLite | `consultar_derivacao_indexada` |
| Exceções e transferência de regra | `consultar_alternativas`, `consultar_conservador`, `consultar_marcadores`, `consultar_transferencia`, `consultar_integrado` |
| Lote e fotografia | `fotografar_contexto`, `consultar_lote_atual`, `consultar_lote_adaptativo` |
| Unidades de proveniência e hipóteses | `consultar_unidades`, `diagnosticar_hipoteses`, `decidir` |
| Seleção de observação | `Teia.selecionar_sonda` |
| Caminhos de 1 a 8 passos | `Teia.consultar_caminho` sobre fotografia |

As regras, o cadastro das fontes e as hipóteses são definidos pelo chamador. Mudanças de distribuição, exceções invisíveis e cadastro errado podem produzir erros. O relatório distingue as condições em que cada método foi testado. [Relatório consolidado](auditoria100/RELATORIO.md) e [manifesto da cadeia](auditoria100/MANIFESTO.json).
