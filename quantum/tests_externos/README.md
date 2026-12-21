# Testes de integração externa (Etapa 02, pacote 02.0)

O QUANTUM tem três camadas de teste:

| Camada | Pasta | Rede | Chaves | Quando roda |
|---|---|---|---|---|
| Unitários | `tests/` | bloqueada (`tests/sentinela_rede.py`) | retiradas (`tests/sentinela_ambiente.py`) | sempre; é a suíte oficial |
| Integração local (núcleo inteiro com modelo simulado, portão, janela) | `tests/` | bloqueada | retiradas | sempre |
| Integração externa (Ollama de verdade, Tavily de verdade) | `tests_externos/` | **liberada** | as reais do PC | **só quando o Flavio pede** |

A suíte oficial (`python -m unittest discover -s tests -t .`) não entra nesta pasta: ela não
depende de internet, de chave nem do Ollama, e o resultado é o mesmo em qualquer PC.

Para rodar esta camada (usa a rede e as chaves do PC; a Tavily recebe só a consulta fixa
"fotossíntese"; nada é gravado em `dados/`):

```powershell
$env:QUANTUM_TESTES_EXTERNOS = "1"
python -m unittest discover -s tests_externos -t . -v
Remove-Item Env:QUANTUM_TESTES_EXTERNOS
```

Sem a variável, todos os testes daqui são pulados. Uma falha aqui é falha real do serviço ou da
integração: não se esconde, não se "conserta" com simulação.
