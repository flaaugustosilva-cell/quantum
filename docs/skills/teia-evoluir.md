# teia-evoluir

## Objetivo

Avançar a TEIA sem estragar os marcos já medidos.

## Quando usar

Trabalhar na TEIA, o modelo próprio do projeto: integração, manutenção, documentação ou proposta de pesquisa.

## Procedimento

1. Leia `teia/ESTADO_ATUAL.json`, `teia/AGENTS.md` e `teia/LIMITES_DE_AUTONOMIA.md`. Marcos e pesos são congelados.
2. Pode, sem nova autorização: integração no QUANTUM, testes, documentação e correção que não muda resultado.
3. Compare sempre com as regras existentes nos mesmos casos: a TEIA acrescenta algo?
4. Ideia de pesquisa vira proposta escrita, com critério fixado antes de medir.

## Limites

- Não inicie versão nova nem treino, e não mude critérios, sem o sim do Flavio.
- Não edite os arquivos congelados. Falha de reprodução em outro sistema é registrada, não maquiada.
- Limites gerais: `CLAUDE.md`, a lista de parada e o manifesto. Esta Skill não dá permissão nova.

## Validação

- `python -m unittest discover` dentro de `teia/` e `git diff --stat teia/`.

## Resultado esperado

Avanço compatível ou proposta pronta para a decisão.
