# Habilidades do QUANTUM · desenho técnico

Isto é um **desenho**, sem código em uso. Trata das habilidades do próprio QUANTUM, diferentes das Skills que orientam o
Codex e o Claude. Origem: pedido do Flavio de 27/12/2026. Base: a ficha única da tarefa 6 (`botoes_janela.py`).

## Problema

O planejador recebe todas as ferramentas de uma vez, e o que ele sabe sobre uma tarefa inteira (por exemplo, "conferir por que
o PC está lento") está espalhado. Um modelo pequeno, como o `gemma4:e2b`, erra mais quando há muitas opções. A hipótese é que
mostrar só o grupo certo melhora o acerto e encurta o pedido. Ela ainda não foi medida.

## O que é uma habilidade

Um grupo de fichas que já existem, com uma receita curta. É um dado imutável no código, revisado e testado como o resto.

| Campo | Conteúdo |
|---|---|
| `nome` e `objetivo` | Em português simples, para o menu e a ajuda |
| `sinais` | Palavras e frases que indicam a habilidade, reconhecidas por regra |
| `fichas` | Comandos existentes que ela pode propor. Nome desconhecido impede a abertura |
| `passos` | Ordem sugerida, sem laço e no limite de passos do planejador |
| `cuidados` | O que ela não faz e quando deve perguntar |
| `prova` | Casos fictícios que ela precisa acertar, positivos e negativos |

**Não há campo para permissão, risco, destino, código ou confirmação.** Esses dados continuam só no registro do portão. Uma
habilidade que tente declarar um deles é recusada pelo construtor.

## Como funcionaria

1. A frase chega. Regras fixas procuram os `sinais`. Sem sinal claro, nada muda.
2. O QUANTUM carrega só a habilidade encontrada, e o planejador recebe só as fichas dela.
3. O plano passa pela conferência atual: ferramenta conhecida, argumentos e limites.
4. Cada ação chega ao portão ou ao guardião com o risco do registro, a prévia e a confirmação de sempre.
5. A auditoria grava o que já grava. O nome da habilidade só pode entrar nela depois de uma decisão do Flavio.

## O que ela nunca faz

- Conceder permissão a si mesma, baixar o risco ou pular a pergunta.
- Vir de arquivo, internet, mensagem do celular ou texto do modelo. Ela só existe no código revisado.
- Instalar algo, rodar código ou criar outra habilidade. Isso é a T28, que está na lista de parada.
- Levar dado pessoal à nuvem. O filtro atual vale para cada consulta.

## Exemplos com as fichas atuais

| Habilidade | Fichas | Exemplo de pedido |
|---|---|---|
| Cuidar do PC | `sistema`, `audio`, `seguranca` | "meu PC está lento" |
| Pesquisar com fonte | `pesquisar`, `wikipedia`, `artigos`, `analisar` | "o que há de novo sobre buracos negros" |
| Conferir um risco | `checar link`, `conferir arquivo`, `cve` | "este link é golpe?" |

## Etapas e critérios

| Etapa | Entrega | Critério fixado antes | Depende de |
|---|---|---|---|
| H1 | Tipo `Habilidade`, três exemplos e conferência na abertura, sem comando novo | Mesma ajuda, menu, plano e transcrições. Campo proibido e ficha desconhecida impedem abrir | Integrar 003 e 004 |
| H2 | Catálogo menor para o planejador, com o planejador ligado pelo usuário | Nos casos de `avaliar_planejador.py`, acerto igual ou maior e nenhuma proposta indevida a mais. Até 3 tentativas | Medição do Flavio |
| H3 | Sugestões da janela agrupadas por habilidade | Menos cliques nas mesmas tarefas | H1 |

Estimativa: H1 entre 75% e 90%, impacto médio. H2 entre 40% e 60%, impacto alto. É julgamento, com um caso parecido no
histórico (a tarefa 6). Se a H2 não passar em três tentativas, o caminho muda para sinais por regra, sem o planejador.
