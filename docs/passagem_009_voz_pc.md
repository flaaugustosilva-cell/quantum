# Passagem para a rodada 009: voz e autorização única no PC

28/12/2026. Ramo `claude/project-thread-vy1gk5`, PR 28 (rascunho). Base: `codex/rodada-007` (`d680925`). O número da versão continua 1.5.
O ramo já contém o abrir programas (PR 32) e a parte de voz do PR 51. Nada foi juntado, instalado ou publicado.

## O que está pronto

| Parte | Arquivos | Conferido na nuvem |
|---|---|---|
| Botão Falar e conversa | `voz.py`, `janela.py` | testes com janela de verdade e microfone falso |
| Chamar com "Quantum", janela fechada | `chamada_voz.py`, `chamada_voz.json`, `escuta_lembrada.py` | testes e vozes sintéticas (números em `voz_pc.md`) |
| Resposta em voz alta | `fala.py` | testes; a voz real gerou som em arquivo |
| Pedidos do dia a dia ("que horas são", "abra X e escreva Y") | `pedido_comum.py` | testes |
| Nada ouvido nem falado com Win+L | `tela_travada.py` | testes com lista de processos falsa |
| Abrir programas | `programas_tela.py` | testes com a tela falsa |
| Um sim para o pedido inteiro, menos o que não tem volta | `pedido_unico.py`, `tarefa_tela.py`, `porta_acao.py` | testes com a tela falsa |
| Instalador da voz | `ferramentas/instalar-voz.ps1`, `requirements-voz.txt` | PowerShell no Linux, sem instalar os pacotes |

Suíte: 4.213 testes. Uma falha, `test_visual_janela` na escala 1,5, que também acontece na 007 sem este ramo, nesta nuvem.
Revisão independente: 0 crítico, 3 altos, 8 médios e 8 baixos. Altos corrigidos com testes. As correções não foram revisadas de novo: a 009 deve auditá-las.

## Decisões do Flavio que valem

- A chamada é só "Quantum". No PC, a voz nunca autoriza.
- Autorização única: "Tudo, menos o que não tem volta". Apagar, enviar, publicar e instalar pedem outro sim.
- A escuta volta como ele a deixou.

## Ao juntar com a 008

Listar os arquivos: `git diff --stat origin/codex/rodada-007 origin/claude/project-thread-vy1gk5`.
Onde o conflito é mais provável: `janela.py`, `main.py`, `tarefa_tela.py`, `botoes_janela.py`, `porta_acao.py`, `melhorias.py`, `HISTORICO.md` e `manifesto_governanca.json`.
No manifesto, recalcular os hashes em vez de escolher um lado. A transcrição de referência é `transcricao_v1.5-r2.txt`: só acrescenta `agir programas` à 1.5.

## O que falta

1. Testar no Windows, com o roteiro de `docs/voz_pc.md` e o de `docs/tela_etapa6_autorizacao_unica.md`: microfone, alto-falante, Win+L, Esc, abrir programas e autorização única.
2. O verificador, a frase e o sim do Flavio.
3. Trocar a via do detector se a chamada errar muito com gente falando: as 3 tentativas de treino acabaram. O caminho é usar gravações da voz dele, com o sim dele.

## O que não passa pelos ciclos

- A voz do Flavio, o microfone, os downloads da voz pelo navegador, a senha, o administrador e a frase: só com ele, no PC.
- As vozes sintéticas e o treino do detector ficaram numa máquina temporária. O modelo treinado está no ramo; treinar de novo exige refazer a preparação.

## Ideias que não foram começadas

Começar a falar antes de a resposta terminar; interromper falando; volume, música e outros controles do PC; medir a memória da voz (cerca de 700 MB estimados) no PC dele.

## Limites conhecidos

- Links comuns são clicados sem outra pergunta. Uma busca no navegador costuma pedir o segundo sim, no Enter.
- Frase falada depois de texto digitado no campo troca o conjunto.
- A janela pode parar por um instante ao fechar o microfone.
- O modelo que ouve em português é CC BY-NC: só uso não comercial.
