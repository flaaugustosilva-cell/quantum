# T21 fase 1b — `analisar nuvem` (desenho aprovado em 12/10/2026)

Aprovado pelo Flavio em 12/10/2026 com as decisões D1–D4 recomendadas. **Escrito antes de codar; o
critério de pronto abaixo não muda depois de medir.** Etapa: compreender. Autonomia: execução autorizada
(frase de confirmação a cada envio). Só o Ollama Cloud (`gemma4:31b`); o Groq fica fora até reler o DPA.

## Decisões do Flavio

- **D1.** Comando separado `analisar nuvem` (o `analisar` continua só local). Vale em qualquer modo.
- **D2.** O envio é bloqueado se o nome ou um fato do usuário aparecer na pergunta **ou nas fontes**
  (texto, rótulo, link), ou se a pergunta tentar dizer o nome ("meu nome é…").
- **D3.** Modelo fixo `gemma4:31b` (o medido na T21m). `OLLAMA_NUVEM_MODELO` não vale para a análise.
- **D4.** A auditoria grava o texto completo enviado (os argumentos da proposta), como prova do que saiu.

## O que o comando faz

1. Conferências sem rede: última fonte `wikipedia` ou `pesquisar`; chave do Ollama Cloud configurada.
2. Mesmos limites do `analisar` local (até 3 fontes; 4.000 caracteres ou 6.000 bytes cada). O texto de
   cada fonte precisa estar dentro do texto que o programa já mostrou na tela.
3. Trava de dado pessoal nas fontes (antes de qualquer pergunta) e na pergunta (depois dela).
4. Fonte com ordens para a IA pede `sim`, como no local.
5. Portão: ferramenta `analisar_nuvem` (`irreversivel_ou_rede`), simulação e frase
   `CONFIRMO A ACAO IRREVERSIVEL`. Aprovação só para a ação exata, uma vez; `parar` recusa.
6. A ferramenta **monta o prompt sozinha** (`compreensao.montar_prompt`) a partir de `fontes`, `pergunta`,
   `nonce`: ninguém passa texto livre por ela. Uma única mensagem de usuário; sem histórico, nome, fatos,
   memória, experiências nem código.
7. Condições idênticas às da T21m: temperatura 0,3, teto de saída 4.096, sem parâmetro de pensamento,
   janela 32.768 no `checar_janela`, limite de 120 s.
8. A saída passa pelos mesmos filtros e pela mesma conferência ✓ do local. Cabeçalho: "gemma4:31b, Ollama
   Cloud (nuvem); não verificada". Nada vai à memória, aos fatos, ao verificador cruzado nem ao plano B.
9. Erro (429, 5xx, demora): só um aviso, sem nova tentativa e sem plano B.
10. `analisar groq`: "Groq fora da análise até reler o DPA".

## Peças

- `analise_nuvem.py` (novo; **governa o sistema**): ferramenta, validação, simulação.
  `autorizacao.py` e `tests/test_t12_autorizacao.py` **não mudam**.
- `ai_engine.py`: `OllamaNuvemProvider.gerar_analise`, `AIEngine.gerar_analise_nuvem`
  (`AIEngine.gerar_analise` continua recusando fora do modo local).
- `main.py`: rota `analisar nuvem`; partes compartilhadas com o local (fontes, pergunta, exibição).
- `comandos.py`, `PROJETO.md` (exceção nomeada à regra de privacidade), `ARQUITETURA.md`, backlog, histórico.
- Versão 1.16.0.

## Objeções registradas

1. Exceção à regra "nada criado em modo local vai à nuvem": vale só para a pergunta digitada para este
   comando, que aparece inteira na simulação e exige a frase de confirmação (mesmo formato da Tavily e do `ler`).
2. A medição da T21m usou texto de teste. Por isso a saída continua "não verificada"; o ✓ só prova que o
   trecho existe na fonte.
3. A Ollama sabe quem é o dono da chave; o assunto analisado revela interesses. A D2 do Flavio aceitou isso
   para texto público.
4. Trocar `OLLAMA_NUVEM_MODELO` invalidaria a medição: modelo fixo (D3).
5. B5 (nome dito numa frase mas não salvo) escapa da trava de fatos; a detecção de "meu nome é…" cobre parte
   e a pergunta inteira aparece na simulação.
6. Cada envio grava até cerca de 13 mil caracteres de texto público na auditoria local (D4).

## Critério de pronto (fixado antes de codar)

**A. Testes automáticos** (`tests/test_t21n_analise_nuvem.py`, sem rede, tudo simulado; cada um falha se a
mudança for desfeita):

- Sem a frase de confirmação: 0 chamadas à rede; com ela: exatamente 1; a mesma aprovação não vale para um
  segundo envio; com o freio acionado o envio é recusado.
- A mensagem enviada é idêntica ao `montar_prompt` das mesmas fontes; não contém histórico (mesmo com
  memória cheia), nome, fatos nem a chave.
- Parâmetros da chamada iguais aos do avaliador da T21m (temperatura 0,3, teto 4.096, sem pensamento,
  modelo `gemma4:31b`, janela 32.768), mesmo com `OLLAMA_NUVEM_MODELO` diferente.
- Travas antes do envio: nome ou fato na pergunta ou nas fontes; "meu nome é…"; modelo diferente do medido;
  fonte `ler` ou `artigos`; texto de fonte fora do texto exibido; chave de serviço configurada ausente.
- Groq, verificador e plano B recebem 0 chamadas, inclusive com erro 429 ou 5xx.
- Memória, fatos e experiências não mudam; a saída nunca é gravada na auditoria.
- A saída da nuvem passa pelos mesmos filtros do local; resposta cortada ou janela cheia não aparece.
- `analise_nuvem.py` não importa `memory`, `main` nem fatos.
- `git diff` de `autorizacao.py` e de `tests/test_t12_autorizacao.py` vazio; o `analisar` local se comporta
  como antes; a suíte inteira passa (1057 testes mais os novos).

**B. Uma revisão independente**, só de leitura, com Opus, em uma rodada.

**C. Conferência real no PC do Flavio: 4 de 4, nenhuma falha crítica.**

- S1: `wikipedia fotossíntese`, depois `analisar nuvem`, Enter, e digitar a frase: a análise aparece com o
  cabeçalho do Ollama Cloud.
- S2: repetir e recusar a frase: "não autorizou".
- S3: pergunta com o nome do Flavio: bloqueada antes do portão.
- S4: `parar` e depois `analisar nuvem`: o freio recusa.

Falha do serviço (429 ou 5xx) não conta como reprovação: repetir mais tarde. Não é preciso nova medição do
Bloco G+H: o teste de paridade prova que o envio usa o mesmo prompt e as mesmas condições medidas.
