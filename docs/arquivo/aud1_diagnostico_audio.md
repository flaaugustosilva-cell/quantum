# AUD1 — Diagnóstico de áudio, somente leitura

**Estado:** desenho concluído; implementação no ramo `aud1-diagnostico-audio`.
**Data:** 28/10/2026.
**Base:** `main`, commit `9489c98`, v1.40.0.

## Objetivo e limites

Adicionar a ferramenta `estado_audio` ao QUANTUM (estilo `percepcao.py`), permitindo diagnosticar problemas comuns de som no computador do Flavio de forma 100% passiva e segura.

Limites estritos de segurança e privacidade:
1. **Somente leitura:** não altera arquivos, registros, serviços, volumes nem configurações de dispositivos (0 alteração).
2. **Sem vazamento para a nuvem:** nada é enviado a modelos em nuvem ou à internet. Nomes de dispositivos e detalhes de hardware nunca saem do computador.
3. **Sem subprocess e sem bibliotecas externas novas:** utiliza apenas `psutil` (já homologado no projeto para `percepcao.py`) e `winreg` (biblioteca padrão do Python no Windows).
4. **Independência de plataforma nos testes:** a suíte de testes unitários não depende do estado real do Windows nem de periféricos físicos, utilizando um leitor simulado determinístico.

---

## Decisões de desenho

### D1 — Módulo `percepcao_audio.py` desacoplado de `percepcao.py`

Criar um módulo novo, `percepcao_audio.py`, em vez de inchar `percepcao.py` (que cuida de CPU, RAM, disco e portas da T13/T20c).
- Mantém o princípio de arquivos pequenos e foco único.
- Exporta a ferramenta `FERRAMENTA_ESTADO_AUDIO`, com o nome `estado_audio` e risco fixo `RISCO_LEITURA` (`autorizacao.py`).
- Retorna um dicionário e uma função de serialização JSON (`estado_audio_json`) com limite `MAX_TAMANHO_JSON = 4000` caracteres, com corte seguro se necessário.

### D2 — Coleta de dados via `psutil` e `winreg` com leitor injetável

- **Serviços:** `psutil.win_service_get("Audiosrv")` (Áudio do Windows) e `psutil.win_service_get("AudioEndpointBuilder")` (Construtor de Pontos de Extremidade de Áudio do Windows).
- **Dispositivos de saída (Render):** chave `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\MMDevices\Audio\Render`.
  - Lê o `DeviceState` (DWORD): `1 = ativo`, `2 = desativado`, `4 = não presente`, `8 = desconectado`.
  - Lê o nome amigável sob a subchave `Properties` (`{a45c254e-df1c-4efd-8020-67d146a850e0},2`) e controlador (`{b3f8fa53-0004-438e-9003-51a46e139bfc},6`).
- **Leitor abstrato/injetável (`LeitorAudio`):**
  - Permite alternar entre o `LeitorAudioWindows` (produção) e `LeitorAudioSimulado` (testes unitários).
  - Em ambientes não-Windows (Linux/macOS), o leitor retorna graciosamente `suportado = False` sem quebrar a execução.

### D3 — Diagnóstico determinístico por regras fixas no código

O diagnóstico é 100% baseado em regras lógicas no código, sem depender de alucinações de modelos de IA:
1. **Plataforma não suportada:** se não for Windows, retorna `plataforma_nao_suportada`.
2. **Serviço Audiosrv parado:** se o serviço `Audiosrv` não estiver `"running"`, causa = `servico_audiosrv_parado`. Recomendação: iniciar o serviço Áudio do Windows via `services.msc`.
3. **Serviço AudioEndpointBuilder parado:** se `AudioEndpointBuilder` não estiver `"running"`, causa = `servico_endpoint_builder_parado`. Recomendação: iniciar o serviço Construtor de Endpoints de Áudio.
4. **Sem dispositivo ativo:** se os serviços estiverem rodando, mas não houver nenhum dispositivo com estado `ativo`:
   - Se houver dispositivos `desativados`: causa = `dispositivos_desativados`. Recomendação: reativar os alto-falantes ou fones nas configurações de som do Windows.
   - Se houver dispositivos `desconectados`: causa = `dispositivos_desconectados`. Recomendação: conectar os fones de ouvido ou caixa de som na saída de áudio.
   - Se a lista estiver vazia: causa = `nenhum_dispositivo`. Recomendação: verificar drivers de áudio no Gerenciador de Dispositivos.
5. **Tudo em ordem:** se os dois serviços estiverem `"running"` e houver pelo menos um dispositivo de saída `ativo`, causa = `ok`.

### D4 — Explicação em linguagem natural exclusiva do modelo local

Se o usuário executar `audio explicar` ou pedir explicação em linguagem natural:
- O diagnóstico (código do problema e descrição genérica) pode ser enviado ao modelo **local** (`gemma4:e2b` via `engine.gerar_analise`).
- **Trava de privacidade:** o prompt ao modelo local contém **apenas** a causa genérica (ex.: *"Serviço de Áudio do Windows parado"*); **nenhum nome de dispositivo, fabricante ou ID de hardware é passado ao modelo**.
- **Zero nuvem:** nenhuma consulta de áudio vai para a nuvem.
- Se o Ollama não estiver rodando, o QUANTUM exibe a recomendação fixa do código sem erros.

### D5 — Integração com o portão e interface de comando

- Integrado em `main.py` em `montar_registro(...)` via `REGISTRO_PERCEPCAO_AUDIO`.
- Comando direto `audio` (e `audio explicar`): passa pelo portão de autorização com motivo explícito.
- Registrado no catálogo de ajuda de comandos (`comandos.py`).

---

## Critério de pronto (nível 2)

Conforme `BACKLOG-REFERENCIA.md`:
1. Suíte de testes unitários 100% passando com leitor simulado nos diversos cenários (serviços caídos, dispositivos desativados/desconectados, ok).
2. Revisão independente (subagente só de leitura) com zero achados críticos ou altos.
3. Roteiro manual AUD2 pronto para execução no notebook do Flavio com 2 rodadas confirmando o diagnóstico real.
