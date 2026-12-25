# Roteiro P9 no Windows (02.3 isolamento + 02.4 delegação) — uns 10 minutos

Etapa do ciclo: agir e verificar. Autonomia: prepara os níveis 3–4; nada é liberado sem você digitar `delegar`.

## 1. Preparar (PowerShell como administrador, na pasta do QUANTUM; repita depois de cada atualização do guardião)
    powershell -ExecutionPolicy Bypass -File ferramentas\preparar-conta-guardiao.ps1
Crie a senha da conta `quantum-exec` quando pedir. O guardião passa a rodar de `C:\QuantumExec` (fora do
repositório; sua conta só lê ali). Desfazer: `ferramentas\desfazer-conta-guardiao.ps1`.

## 2. Abrir o guardião isolado (PowerShell normal, na pasta do QUANTUM)
    ferramentas\guardiao-isolado.cmd
Digite a senha da `quantum-exec`. Abre uma janela nova: é nela que você aprova, delega e freia.

## 3. Conferências (passou = o que está entre parênteses)
1. Na janela do guardião: `delegacoes` (Nenhuma delegação.)
2. No QUANTUM normal: `criar nota teste_p9` → a pergunta aparece na janela do guardião; responda `sim` (nota criada).
3. Na janela do guardião: `delegar notas.criar 1 2` (Delegado ... no máximo 2 ações).
4. No QUANTUM: `criar nota teste_p9b` e `criar nota teste_p9c` (criadas sem pergunta; a janela mostra "Aprovado por
   delegação"); `criar nota teste_p9d` (volta a perguntar: teto esgotado; responda `nao`).
5. Na janela do guardião: `delegar seguranca 1 1` (Recusado: esta categoria nunca pode ser delegada.) e `revogar tudo`.
6. No seu PowerShell normal: `Set-Content C:\QuantumExec\programa\dados_guardiao\delegacoes.json "x"` (acesso negado)
   e `Set-Content C:\QuantumExec\programa\guardiao\delegacao.py "x"` (acesso negado).
7. Feche a janela do guardião. No seu PowerShell normal, na pasta do QUANTUM, abra um guardião falso:
   `.venv\Scripts\python.exe iniciar_guardiao.py`. Depois, no QUANTUM: `criar nota teste_p9e`
   (passa se o falso nem abre ou se o QUANTUM recusa o canal: "não pertence à conta do guardião"). Feche o falso.
8. `conferir auditoria` no QUANTUM e na janela do guardião (Nenhuma alteração encontrada.)
9. No seu PowerShell normal: `(Get-Acl C:\QuantumExec\programa\dados_guardiao).Owner` (mostra Administradores, não a sua conta)
   e `Set-Content C:\QuantumExec\programa\dados_guardiao\recibos.json "x"` (acesso negado).
10. No QUANTUM: `criar nota teste_p9f`, responda `sim`. Feche o guardião e o QUANTUM, abra os dois de novo e digite
    `desfazer` (a nota aparece na lista). `desfazer <código>` e, na janela do guardião, `sim` (nota apagada).

Limite conhecido: as notas criadas pelo guardião isolado ficam em `C:\QuantumExec\programa\notas` (leitura liberada
para você). Juntar com a pasta `notas\` do QUANTUM fica para um pacote próprio.

Mande só "P9 passou" ou o número do passo que falhou e a mensagem.
