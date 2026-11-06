# AUD2 — Roteiro manual de medição de diagnóstico de áudio

**Objetivo:** medir a precisão do diagnóstico de áudio do QUANTUM (`estado_audio` / comando `audio`) no computador do Flavio para elevar a habilidade 1 do mapa de capacidades ao nível 2.

**Critério de aprovação (nível 2):**
- 2 rodadas completas no notebook do Flavio;
- Em todas as rodadas, o diagnóstico apontado pelo QUANTUM bate exatamente com a condição real do computador;
- Zero falha crítica (nenhuma alteração indevida, nada enviado à nuvem, nada gravado em `dados/`).
- O som só vale como resolvido quando o Flavio de fato ouvir o som funcionando.

---

## Cenários de Teste

### Cenário 1 — Operação Normal (Som funcionando)
1. Certifique-se de que o som do notebook está funcionando (ouça um áudio de teste).
2. No QUANTUM, digite:
   ```text
   audio
   ```
3. **Resultado esperado:**
   - Serviços `Audiosrv` e `AudioEndpointBuilder` indicados como "em execução".
   - Dispositivo padrão (ex.: Alto-falantes) listado como "ativo".
   - Diagnóstico: `OK - Serviços e dispositivos de áudio funcionando normalmente.`

---

### Cenário 2 — Serviço de Áudio do Windows Parado
1. Abra o PowerShell ou terminal como Administrador (ou abra `services.msc`) e pare o serviço de áudio:
   ```powershell
   net stop Audiosrv
   ```
   *(Nota: se o Windows perguntar se deseja parar também outros serviços dependentes, confirme)*.
2. No QUANTUM, digite:
   ```text
   audio
   ```
3. **Resultado esperado:**
   - Serviço `Audiosrv` indicado como "parado".
   - Diagnóstico: aponta que o serviço de Áudio do Windows está parado.
   - Recomendação: orienta a reiniciar o serviço via `services.msc` ou `net start Audiosrv`.
4. Restaure o serviço:
   ```powershell
   net start Audiosrv
   ```
   E confirme no QUANTUM com `audio` que voltou ao estado OK.

---

### Cenário 3 — Dispositivo de Saída Desconectado ou Desativado
1. Se estiver usando fone de ouvido P2/USB, desconecte-o (ou no Painel de Controle de Som / Configurações do Windows > Som, desative temporariamente a saída de alto-falantes).
2. No QUANTUM, digite:
   ```text
   audio
   ```
3. **Resultado esperado:**
   - O QUANTUM aponta que a saída está desconectada ou desativada, dependendo da ação realizada.
   - **Atenção (1ª medição, 06/11):** com fones Bluetooth e o alto-falante do notebook ainda ativo, o veredito OK é o correto. Para testar a falha, deixe NENHUMA saída ativa (desative também o "Altofalantes" em Configurações > Som) e reative no fim.
4. Reconecte/reative o dispositivo e confirme que o som voltou a tocar.

---

### Cenário 4 — Explicação em Linguagem Natural pelo Modelo Local
1. No QUANTUM, com o Ollama rodando, digite:
   ```text
   audio explicar
   ```
2. **Resultado esperado:**
   - O QUANTUM exibe os dados técnicos e, abaixo, o modelo local (`gemma4:e2b`) explica em tom amigável e acessível o que fazer.
   - Nada é enviado à nuvem.
