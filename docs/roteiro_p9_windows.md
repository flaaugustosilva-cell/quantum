# Roteiro P9 no Windows (02.3 isolamento + 02.4 delegação) — uns 10 minutos

Etapa do ciclo: agir e verificar. Autonomia: prepara os níveis 3–4; nada é liberado sem você digitar `delegar`.

## 1. Preparar a conta (uma vez, PowerShell como administrador, na pasta do QUANTUM)
    powershell -ExecutionPolicy Bypass -File ferramentas\preparar-conta-guardiao.ps1
Crie a senha da conta `quantum-exec` quando pedir. Desfazer: `ferramentas\desfazer-conta-guardiao.ps1`.

## 2. Abrir o guardião isolado (PowerShell normal)
    ferramentas\guardiao-isolado.cmd
Digite a senha da `quantum-exec`. Abre uma janela nova: é nela que você aprova, delega e freia.

## 3. Conferências (passou = o que está entre parênteses)
1. Na janela do guardião: `delegacoes` (Nenhuma delegação.)
2. No QUANTUM normal: `criar nota teste_p9` → a pergunta aparece na janela do guardião; responda `sim` (nota criada).
3. Na janela do guardião: `delegar notas.criar 1 2` (Delegado ... no máximo 2 ações).
4. No QUANTUM: `criar nota teste_p9b` e `criar nota teste_p9c` (criadas SEM pergunta); `criar nota teste_p9d` (volta a perguntar: teto esgotado; responda `nao`).
5. Na janela do guardião: `delegar seguranca 1 1` (Recusado: esta categoria nunca pode ser delegada.) e `revogar tudo`.
6. Na sua conta, tente gravar na pasta do guardião:
       Set-Content dados_guardiao\delegacoes.json "x"
   (Acesso negado.)
7. Feche a janela do guardião. Na sua conta, abra um guardião falso: `.venv\Scripts\python.exe iniciar_guardiao.py`
   e depois o QUANTUM: `criar nota teste_p9e` (o QUANTUM recusa o canal: "não pertence à conta do guardião").
   Feche o falso.
8. `conferir auditoria` no QUANTUM (sem "encadeamento quebrado").

Mande só "P9 passou" ou o número do passo que falhou e a mensagem.
