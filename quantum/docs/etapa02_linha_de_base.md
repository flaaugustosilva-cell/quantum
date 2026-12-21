# Etapa 02 — linha de base (v1.51.2) e pacote 02.0

Registro pedido pelo Flavio em 10/12/2026 (diretriz A): a v1.51.2 é a referência inicial da Etapa 02.

## Linha de base

| Item | Valor |
|---|---|
| Versão | v1.51.2 (`main.py`, `VERSAO`) |
| Commit do `main` | `2a17c42` (09/12/2026) |
| Suíte antes da 02.0 | 3.080 testes; 22 pulados no Linux da auditoria (no Windows do Flavio o HISTORICO registra 7 ignorados). Com as chaves no ambiente: OK. Sem chaves: 6 falhas e 3 erros (achado R5) |
| Registro do portão | 19 ferramentas: 9 `leitura`, 5 `leitura_externa`, 4 `irreversivel_ou_rede`, 1 `alteracao_reversivel` (`criar_nota`, a única que altera o sistema) |
| Auditoria da Etapa 01 | Claude Doc "QUANTUM — Auditoria da Etapa 01" e `auditoria-etapa-01.md` nos arquivos do Project |

Achados da auditoria que a Etapa 02 trata: R1 (portão no mesmo processo do agente, crítico), R2 (auditoria sem
encadeamento), R3 (lista de arquivos governados só em texto), R4 (sem proteção do `main` nem CI), R5 (suíte não
hermética), R6 (monólito `main.py`).

Regressão do núcleo cognitivo: a suíte inteira é a régua. O número de testes nunca cai abaixo de
`testes_minimos` do `manifesto_governanca.json` (o verificador confere).

## Pacote 02.0 — base de confiança

Ciclo: verificar. Autonomia: nenhuma mudança (o QUANTUM faz exatamente o que fazia).

1. **Os 9 testes que dependiam de chave (R5).** Causa: sem `TAVILY_API_KEY` o pedido de pesquisa segue o caminho
   documentado "nada sairia" (mostra o erro, sem s/n); 6 testes supunham a chave. Sem `OLLAMA_API_KEY` o provedor
   de nuvem recusa (1 teste). O teste de controle do proxy dependia do proxy do PC (1). Nenhum era erro do QUANTUM.
   Correção: `tests/sentinela_ambiente.py` tira chaves, configurações de serviço e as variáveis de proxy do processo de teste
   (o proxy do registro do Windows não é variável: quem o barra é o `trust_env=False` dos clientes e a sentinela de rede), e cada
   teste que precisa de chave declara um valor falso (`com_chave`). Novo teste prova o caminho "sem chave": não
   pergunta nada e não abre conexão.
2. **Camadas de teste.** Unitários e integração local em `tests/` (sem rede, sem chave, sem Ollama); integração
   externa real em `tests_externos/`, fora da suíte, só com `QUANTUM_TESTES_EXTERNOS=1`. Nenhuma falha real é
   mascarada: a camada externa usa a rede e as chaves de verdade.
3. **Manifesto** (`manifesto_governanca.json`) com SHA-256 dos arquivos que governam o sistema (R3).
4. **Trava interina do R1:** teste por AST, nos módulos da raiz fora do `autorizacao.py`, recusa: atributo com nome
   privado do portão; texto igual a nome privado do portão como argumento de qualquer chamada (inclui `setattr`,
   `object.__setattr__`, `attrgetter`, por posição ou palavra-chave); `vars(...)`/`__dict__` em módulo que importa
   `autorizacao`; atribuir ou apagar algo dentro de `autorizacao.` ou `PortaoAutorizacao.`.
5. **Verificador local** (`ferramentas/verificar-antes-de-juntar.ps1`, decisão 3 do Flavio).

Proteção do `main` avaliada: a proteção de ramo do GitHub em repositório privado exige plano pago (Pro); um hook
local do Git é pulado com `--no-verify`. Escolha: verificador local agora; a proteção que o agente não consegue
desligar vem com o guardião (02.3). GitHub Pro fica como opção do Flavio.

Riscos residuais da 02.0: o manifesto e o verificador DETECTAM, não IMPEDEM (quem escreve no repositório muda
código e manifesto juntos; aparece no diff e na frase do verificador). A frase do verificador é lida no terminal,
que um agente de desenvolvimento também alcança. O teste por AST não pega acesso dinâmico com nome montado em
tempo de execução (por exemplo `getattr(p, "_" + "freio")`), nem código fora dos módulos da raiz, nem um ataque
que troque o objeto inteiro por outro. Tudo isso só se resolve com o isolamento por conta do
Windows (02.3).

## Resultado da 02.0 e pendências (11/12/2026)

Juntado no `main` em 11/12/2026 (merge `98ef06d`, ramo no commit `6c70152`). Verificado pelo Flavio no Windows 11,
Python 3.14.8 e Windows PowerShell 5.1: 3.100 testes, 13 arquivos governados listados, frase digitada por ele,
repositório limpo depois. `VERSAO` continua 1.51.2: a 02.0 não muda o que o QUANTUM faz.

Observações do Flavio para aperfeiçoar o verificador (abertas; entram num pacote que já mexa nele):

1. Corrigir a exibição de caracteres acentuados no Windows PowerShell 5.1.
2. Mostrar separados os testes aprovados, pulados e reprovados.
3. Conferir sozinho, depois da suíte, a integridade do repositório (nada mudou) e o commit (o mesmo do início).
4. Manter os riscos residuais registrados até a 02.3.

Riscos residuais em aberto (só a 02.3 resolve): manifesto e verificador detectam, não impedem; a frase é digitada
num terminal que um agente também alcança; a trava AST não pega nome montado em tempo de execução nem código fora
dos módulos da raiz; o portão ainda roda no mesmo processo do agente (R1); a auditoria não é encadeada (R2).

Pacote 02.1 (11/12/2026, ramo `etapa02-1-porta-acao`): as observações 1 a 3 entram num commit separado do
verificador; a 4 continua valendo. A porta de ação não resolve R1: ela roda no mesmo processo. Riscos novos
registrados em `docs/etapa02_porta_acao.md` (chat no modo `usar nuvem`/`usar groq` sem s/n por mensagem; cabeçalho
`Authorization` no cliente local do Ollama).
