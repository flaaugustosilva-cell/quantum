# Etapa 03 — Trilha da Universidade, Laboratório e Biblioteca organizada (19/12/2026)

Implementa o parecer da Biblioteca v1.3 aprovado pelo Flavio em 19/12/2026 e a estrutura da trilha (prompts 03 e 03A).
Piloto: M01.U01. Conteúdo final da unidade virá depois da curadoria.

## O que o estudante vê

- **Trilha** (nova aba, a primeira): botão **Continuar**, caminho principal em nós (visual da trilha de Idiomas),
  aprofundamento opcional, recuperação específica (aparece quando há erro), **Acompanhamento** e **Laboratório** do módulo.
- Cada etapa mostra ID, objetivo, duração, instrução, recurso, ferramenta e evidência.
- A primeira resposta fica guardada como **original**; correções e ajudas ficam à parte, com data.
- **Acompanhamento**: conclusão (administrativa), domínio NA/D0–D5 por objetivo (D3 ou mais só com evidência de tarefa
  inédita feita sem ajuda relevante), retenção (revisões em 1, 7, 30 e 90 dias, **ajustáveis**) e transferência (T0–T4).
- **Copiar resumo para avaliação**: unidade, objetivos, atividades, fontes, respostas, dúvidas e ajudas. Não lê chaves,
  ponte, configurações nem anotações livres da Biblioteca. Depois: "Pronto, estudei" no ChatGPT e registro da devolutiva.
- **Biblioteca**: itens agrupados por decisão (Essenciais, Complementares, Em revisão, Realocados), destino no Currículo
  v1.3, **Próximas unidades** (fora das tarefas atuais), **Arquivo** reversível com busca própria, correções da auditoria
  (o original aparece em "Detalhes"), pendências explícitas.
- **Exercícios → Atividades**: Wason com enunciado separado e solução oculta até a primeira resposta; atividades de
  unidades futuras em "Próximas".
- Sem XP na Universidade. Tudo funciona sem IA e sem internet (o debate com o Q é opcional).

## Onde fica cada coisa

| Arquivo | Papel |
|---|---|
| `conteudo/materiais-decisoes.js` | Decisão por ID (A–E), destinos, correções e pendências. Não altera `complementos.js` |
| `app/materiais.js` | Funções puras: juntar catálogo e decisões, organizar, contar, validar |
| `conteudo/percursos/*.js` | Um percurso por unidade (formato em `conteudo/percursos/LEIA-ME.md`) |
| `app/percurso.js` | Trilha, etapas, Laboratório, acompanhamento e resumo |
| `fonte/build_app.py` | Recusa decisão ou percurso inválido antes de gerar o app |

Dados do estudante: dentro de `up_universidade_v1` (`percurso`, `bibRestaurados`; preferências `pcUn` e `pcPasso`),
cobertos pelo backup integral e pela restauração (o backup valida o formato da trilha).

## Preservado

IDs, vínculos antigos (`etapas`), status e anotações dos 46 materiais; registros de domínio, revisões, cartões,
mapas, contribuições, Idiomas, Libras, Trilha de idiomas, recomendações, configurações e o botão Q. Nenhum dado é
apagado; não há fluxo de reinicialização.

## Como reverter

- **Código:** o ramo não foi juntado. Depois de juntado, `git revert` do merge volta ao comportamento anterior.
- **Dados:** os campos novos ficam no registro e são ignorados pela versão anterior; nada antigo foi alterado.
  Para tirar só a organização da Biblioteca, basta não carregar `conteudo/materiais-decisoes.js`: a Biblioteca volta a
  ser montada como antes.
