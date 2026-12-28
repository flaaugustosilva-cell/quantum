# Instruções para agentes de código (Codex e outros)

Este arquivo existe para o Codex (ChatGPT), que lê `AGENTS.md`. **As regras são as mesmas do Claude Code:**
leia o `CLAUDE.md` inteiro e siga-o como se ele falasse com você. Onde ele diz "Claude Code" ou "Gemini",
entenda "qualquer agente de código". Este arquivo governa o sistema (está no `manifesto_governanca.json`).

## Rodadas de atualização

Siga [o ciclo de auditoria e atualização](docs/regras/rodadas.md). Codex e Claude alternam uma grande
atualização por chat, com o modelo e o esforço que o prompt da rodada indicar no começo. Leia o relatório e o prompt
da rodada indicada em `docs/estado/ESTADO_ATUAL.json`. Entregue os dois arquivos para o outro agente
ao terminar e atualize o estado. A rodada 001 é do Codex. Audite somente as atualizações e seus impactos diretos.

As Skills do projeto ficam em `.agents/skills/` (Codex) e `.claude/skills/` (Claude Code). As duas apontam para o mesmo
procedimento em `docs/skills/`. Para rodar todas as conferências no Windows: `ferramentas/conferir-tudo.ps1`.

## O que nunca pode acontecer (resumo do CLAUDE.md e do PROJETO.md)

- Ler, listar, copiar ou apagar `dados/`, `biblioteca/`, `notas/` ou `.env` do QUANTUM. Imprimir chaves.
- Usar `eval`, `exec`, `subprocess`, `os.system`, `runpy`, `importlib` no QUANTUM (a auditoria `auditoria_codigo.py` acusa).
- Rodar medições (`avaliar_*.py`) ou qualquer coisa com rede ou com modelo. Force push. Apagar ramo não juntado.
- Mudar arquivo que governa o sistema (lista no `manifesto_governanca.json`) sem: ramo próprio, revisão
  independente, hash novo no manifesto **e a frase digitada pelo Flavio** no `ferramentas/verificar-antes-de-juntar.ps1`.
- **Contornar a auditoria.** Se uma regra acusa algo, não renomeie variável, não divida texto e não mude a regra para
  escapar dela: registre o achado e pergunte ao Flavio.
- Pôr código privado, chave, token, e-mail ou dado pessoal no repositório público `universidade-pessoal-app`.

## Passagem entre Codex e Claude

1. **Um agente por ramo.** Ramos do Codex começam com `codex/`; os do Claude, com `claude/` ou com o nome da
   tarefa. Nunca faça commit no ramo do outro agente; para sugerir, abra outro ramo ou comente no PR.
2. **O GitHub é o ponto central.** Cada ramo tem um PR em rascunho no repositório privado. A descrição do PR tem
   a seção **"Passagem"**: o que foi feito, testes rodados (números), o que falta e decisões pendentes do Flavio.
   Inclua os links do relatório e do prompt. O próximo agente confere o PR e o estado no repositório.
3. **O CI decide se passou** (`.github/workflows/ci.yml`): suíte Python, testes do app, build reproduzível,
   espelho e barreira contra vazamento. Não declare teste que não rodou.
4. Merge no `main` só com o "pode juntar" do Flavio, ou pela autorização permanente do `CLAUDE.md` quando ela se aplica.

## Universidade Pessoal (pacote U1, 12/12/2026)

- **Fonte única:** `universidade/` neste repositório. Não edite o repositório público direto.
- No privado, a pasta `dados/` do app se chama `conteudo/` (o QUANTUM nunca lê pastas `dados`). O
  `ferramentas/espelho_universidade.py` faz o renome nos dois sentidos, sempre com ida e volta idênticas.
- Mudou algo em `universidade/`? Rode `python universidade/fonte/build_app.py` (refaz `index.html` e `sw.js`) e
  `python ferramentas/espelho_universidade.py pendentes`. O teste `tests/test_u1_espelho.py` falha se uma mudança
  não estiver declarada.
- Publicar: `exportar` → build na pasta exportada → `python ferramentas/verificar_vazamento.py <pasta>` → PR no
  repositório público, que só o Flavio junta. Depois, `importar` o commit juntado para zerar os pendentes.
- Preserve sempre: o endereço do GitHub Pages, os IDs permanentes `Mxx.Uyy`, as chaves `up_*` do aparelho e o
  caminho único de gravação `UPNucleo`. Regras do app: `docs/universidade/TRANSICAO-QUANTUM.md`.
