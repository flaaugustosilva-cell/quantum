# Item 22d — `desfazer` depois de reiniciar o guardião (desenho)

Desenho de 22/12/2026, sobre `d4aca58`. Achado M7 da auditoria de marco nº 2.

**Autorizado pelo Flavio em 22/12/2026** (cartão "Sim, as duas") e programado no mesmo dia. **Falta o teste no Windows.**
Precisou do "sim" porque três regras tratam disto (as duas primeiras em `docs/regras/governa-o-sistema.md`):
- o `desfazer` é "só para recibos desta sessão", com o recibo "só na memória" (regras do portão, que nenhuma mudança
  pode enfraquecer);
- "ampliar [...] o que o `desfazer` apaga é ampliar o que o QUANTUM pode alterar" (`notas.py`), e isso está na lista de
  parada, item (a), do `CLAUDE.md`;
- a decisão D3 da auditoria de marco, escrita no `autorizacao.py`: os recibos são "nunca lidos de arquivo", porque "um
  arquivo de registro não decide o alvo de uma ação". **Esta proposta muda a D3.**

A D9, aprovada em 17/12/2026, autorizou **gravar** os recibos para o `desfazer` "continuar possível depois de uma queda".
O texto das regras não foi mudado depois disso. Com regras divergentes, o `PROJETO.md` manda valer a mais restritiva.

## Hoje

O recibo está em `dados_guardiao/recibos.json`, mas o `desfazer` só olha a memória. Depois de reiniciar o guardião, a lista
vem vazia e a nota fica lá. Para apagá-la é preciso ser administrador ou
usar a conta `quantum-exec`, porque a conta do Flavio só lê aquela pasta. Nada se perde.

## Proposta

1. Ao abrir, **só o guardião isolado** (`C:\QuantumExec`) lê os recibos ativos. Fora dele, o arquivo pode ser editado pela
   conta do Flavio e continua sem valer.
2. O recibo lido passa por `validar_recibo` (só `notas/<nome>.md`, formato fechado). Arquivo corrompido: nenhum recibo vale.
3. `PortaoAutorizacao` ganha `recibos_iniciais`, entregue só na criação e só para ferramenta com `reverter`. Depois de
   criado, ninguém acrescenta recibo. O resto do `desfazer` não muda: mostra o recibo, pede `sim`, audita antes, confere
   tamanho e SHA-256 e só então apaga.
4. A tela diz "nota criada antes de o guardião reiniciar" e mostra o caminho.
5. As três regras acima passam a dizer "desta sessão ou, no guardião isolado, dos recibos gravados (D9)".

Uma nota editada depois de criada continua protegida: o SHA-256 não confere e nada é apagado.

## Decisão

- **D1. O `desfazer` pode usar os recibos gravados do guardião isolado, com o mesmo `sim`?** Recomendo **sim**. O motivo da
  D3 era o arquivo poder ser adulterado, e no guardião isolado a conta do Flavio não o grava. É também o motivo da
  D9, e pesa mais com a delegação, que cria notas sem pergunta.

Alternativa descartada: uma ferramenta nova para apagar notas antigas. Evita mexer no `autorizacao.py`, mas cria um segundo
caminho para apagar arquivos.

## Estimativa e pronto

- **Chance: 70% a 85%; impacto médio**, habilidade 10. Julgamento calibrado: um caso parecido (T29).
- Testes: reiniciar e desfazer; nota editada; recibo adulterado ou corrompido; guardião não isolado; freio; sem `sim`; recibo usado
  uma vez só, mesmo reiniciando de novo.
- No Windows: criar a nota, fechar e abrir o guardião, `desfazer`, conferir a pasta.
- Revisão independente sem achado crítico ou alto em aberto. Desenho e revisão: Opus alto. Código: Sonnet alto.
