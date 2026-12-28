# Dependências e licenças

Conferido em **22/12/2026** no ramo `claude/repositorio-unico` (`ae28234`). Este arquivo é a lista de componentes de
terceiros (SBOM) do QUANTUM, da Universidade, da ponte e da TEIA. O teste `tests/test_dependencias_doc.py` falha se
uma versão mudar no projeto e não mudar aqui. Não é parecer jurídico.

## Resultado

- **Nenhuma falha conhecida que o QUANTUM acione** nos 17 pacotes Python nem nos 4 pacotes npm.
- **Pillow 13.0.0 tem uma falha publicada, ainda sem versão corrigida** (CVE-2026-137940, moderada). Ela está no
  `ImageMath`, que o QUANTUM não usa. Quando sair a correção, atualizar.
- **O Python 3.14.8 do PC está atrasado.** As versões 3.14.9 a 3.14.11 trazem correções de segurança (abaixo).
- **Licenças:** todas permitem o uso atual. Faltava no App a licença dos ícones (Lucide) e do CSS (Tailwind); os textos
  entraram em `universidade/vendor/`, mas só valem no App público depois da próxima publicação.
- **O projeto não tem licença própria.** O App é público; sem licença, os outros podem ver, mas não têm permissão para
  reutilizar. Escolher uma é decisão do Flavio e não bloqueia nada.

## Pacotes Python (`requirements-lock.txt`)

"Direta" está no `requirements.txt`; "indireta" vem junto com uma direta. "Última" é a do PyPI na data da conferência.

| Pacote | Versão | Última | Tipo | Licença | Origem | Falha conhecida |
|---|---|---|---|---|---|---|
| annotated-types | 0.8.0 | 0.8.0 | indireta | MIT | https://github.com/annotated-types/annotated-types | nenhuma |
| anyio | 4.15.1 | 4.16.0 | indireta | MIT | https://github.com/agronholm/anyio | nenhuma |
| certifi | 2026.10.18 | 2026.11.20 | indireta | MPL-2.0 | https://github.com/certifi/python-certifi | nenhuma |
| cffi | 2.1.1 | 2.1.1 | indireta | MIT-0 | https://github.com/python-cffi/cffi | nenhuma |
| cryptography | 51.0.1 | 51.0.1 | direta | Apache-2.0 OR BSD-3-Clause | https://github.com/pyca/cryptography | nenhuma |
| h11 | 0.16.0 | 0.16.0 | indireta | MIT | https://github.com/python-hyper/h11 | nenhuma |
| httpcore | 1.0.9 | 1.0.9 | indireta | BSD-3-Clause | https://github.com/encode/httpcore | nenhuma |
| httpx | 0.28.1 | 0.29.0 | direta | BSD-3-Clause | https://github.com/encode/httpx | nenhuma |
| idna | 3.20 | 3.22 | indireta | BSD-3-Clause | https://github.com/kjd/idna | nenhuma |
| ollama | 0.6.3 | 0.6.5 | direta | MIT | https://github.com/ollama/ollama-python | nenhuma |
| psutil | 7.2.2 | 7.2.2 | direta | BSD-3-Clause | https://github.com/giampaolo/psutil | nenhuma |
| pillow | 13.0.0 | 13.0.0 | direta | MIT-CMU | https://github.com/python-pillow/Pillow | CVE-2026-137940 (não usada) |
| pycparser | 3.12 | 3.12 | indireta | BSD-3-Clause | https://github.com/eliben/pycparser | nenhuma |
| pydantic | 2.13.5 | 2.14.4 | indireta | MIT | https://github.com/pydantic/pydantic | nenhuma |
| pydantic_core | 2.46.5 | 2.50.5 | indireta | MIT | https://github.com/pydantic/pydantic | nenhuma |
| typing-inspection | 0.4.4 | 0.4.5 | indireta | MIT | https://github.com/pydantic/typing-inspection | nenhuma |
| typing_extensions | 4.16.0 | 4.16.0 | indireta | PSF-2.0 | https://github.com/python/typing_extensions | nenhuma |

Entre os pacotes Python, a `certifi` é a única com copyleft (MPL-2.0), que só cria obrigação para quem distribui os arquivos dela. O repositório
não inclui os pacotes: cada um é baixado do PyPI. Se um dia houver um instalador do QUANTUM, ele precisará levar as licenças.

As versões mais novas não corrigem falha conhecida, então não há urgência. O `pydantic` e o `pydantic_core` sobem juntos.

## Comando de voz do PC (opcional)

Só entram no PC com `ferramentas/instalar-voz.ps1`, e só carregam depois de um clique em Falar ou em Chamar pela voz (ou ao abrir, se a escuta da chamada ficou ligada). Conferidos em 24/12/2026.

| Componente | Versão | Uso | Licença | Observação |
|---|---|---|---|---|
| sherpa-onnx | 2.0.4 | transforma a fala em texto | Apache-2.0 | preso por SHA-256 em `requirements-voz.txt` |
| sherpa-onnx-core | 2.0.4 | parte do sherpa-onnx | Apache-2.0 | inclui o ONNX Runtime (MIT) |
| sounddevice | 0.5.6 | lê o microfone e toca a resposta | MIT | inclui o PortAudio (MIT); usa o `cffi` da lista acima |
| onnxruntime | 1.32.0 | roda o detector da chamada "Quantum" | MIT | preso por SHA-256; conferido em 26/12/2026 |
| numpy | 2.5.5 | contas do detector | BSD-3-Clause | preso por SHA-256; conferido em 26/12/2026 |
| speech_embedding do Google (versão do openWakeWord 0.5.1) | 2 arquivos, 2,4 MB | transforma o som em números para o detector | Apache-2.0 | preso por SHA-256 |
| NVIDIA FastConformer pt (int8) | release `asr-models` | modelo de português | **CC BY-NC 4.0** | uso pessoal; não pode ir em produto vendido |
| Supertonic 2 (int8), da Supertone | release `tts-models`, 85 MB | a voz que responde | MIT no pacote; pesos OpenRAIL-M, segundo a página do modelo | permite uso comercial, com usos proibidos (enganar, imitar alguém); preso por SHA-256; conferido em 28/12/2026 |
| Silero VAD | arquivo de `asr-models` | separa fala de silêncio | MIT | preso por SHA-256 |

O modelo de português **não permite uso comercial**. Se um dia o QUANTUM for vendido, ele precisa sair ou ser trocado
(o Whisper, da OpenAI, é MIT). O repositório não inclui o modelo: cada PC baixa o seu.

## Universidade (App) e ponte

| Componente | Versão | Uso | Licença | Conferência |
|---|---|---|---|---|
| hanzi-writer | 3.7.3 | vai no App | MIT | arquivo idêntico ao do npm (SHA-256) |
| hanzi-writer-data | 2.0.1 | vai no App (`tracos.json`) | Arphic Public License | os 59 caracteres são iguais aos do npm |
| Lucide (ícones) | próxima da 0.468.0 | vai no App | ISC e MIT | 22 dos 23 ícones iguais aos da 0.468.0 |
| Tailwind CSS | 3.4.17 | vai no App | MIT | versão escrita no próprio CSS |
| playwright | 1.63.0 | só testes | Apache-2.0 | última: 1.66.1; `npm audit` sem falha |
| axe-core | 4.14.1 | só testes | MPL-2.0 | última; não vai no App |
| playwright-core | 1.63.0 | só testes (indireta) | Apache-2.0 | `npm audit` sem falha |

A ponte (`ponte/`) não tem dependências. A Arphic pede um aviso de modificação em cada arquivo modificado; como JSON não
aceita comentário, o aviso está em `universidade/vendor/LEIA-ME.md`.

## Ferramentas e modelos

| Componente | Versão | Uso | Licença | Observação |
|---|---|---|---|---|
| Python | 3.14.8 (PC) | tudo | PSF-2.0 | última: 3.14.11 |
| Ollama | 0.40.22 (Codespace) | modelos locais | MIT | última: 0.40.25; a versão do PC não foi conferida |
| actions/checkout | v4 | CI | MIT | feita para o Node 20 |
| actions/setup-python | v5 | CI | MIT | feita para o Node 20 |
| actions/setup-node | v4 | CI | MIT | feita para o Node 20 |
| gemma4 | e2b, 31b | local e nuvem | Apache-2.0 | |
| gemma3 | 1b | local | Gemma Terms of Use | não é licença aberta comum; há lista de usos proibidos |
| gpt-oss | 120b, 20b | Groq | Apache-2.0 e política de uso | |
| Qwen3.8 | 27b | Groq (imagens) | Apache-2.0 | licença lida em catálogo de terceiros |

- **Python:** o QUANTUM usa `os.path.realpath` para impedir que um atalho leve a leitura ou a nota para fora da pasta
  (`notas.py`, `biblioteca.py`, `conferir_arquivo.py`). A 3.14.11 corrige um resultado errado dessa função no Windows com
  atalhos quebrados (gh-160506). Não testei se dá para explorar isso aqui. A 3.14.9 também corrige o
  `tempfile` (CVE-2026-12345), usado só em testes e medições. O CI já instala a 3.14 mais recente disponível nele.
- **Ollama:** há 9 avisos na base do Go sem limite de versão. Os avisos correspondentes do GitHub param em 0.20.2 ou
  antes, então não atingem a 0.40.22. O Ollama não pede senha: manter em `127.0.0.1`, como o Codespace já faz.
- **CI:** o GitHub retirou o Node 20 e hoje força essas ações a rodar no Node 24. O CI passa, com aviso.
- **TEIA:** só biblioteca padrão do Python e C com OpenMP. Nenhum pacote de terceiros.

## Serviços de internet

Não são pacotes: valem os termos de cada um, que não foram analisados aqui. São Groq, Ollama Cloud, Tavily, Jina Reader,
Cloudflare, NVD, Wikipédia e as fontes de artigos. O App também usa `translate.googleapis.com/translate_tts` para ouvir
palavras. É um endereço do Google que não encontrei como serviço oficial: pode parar sem aviso e recebe o texto falado.

## Tarefas que saem daqui

1. **Atualizar o Python do PC** para a 3.14.11 e o texto do `PROJETO.md` (governado).
2. **Pillow:** atualizar quando houver versão com a correção da CVE-2026-137940.
3. **CI:** trocar para `checkout@v7`, `setup-python@v7` e `setup-node@v7`, que já usam Node 24. O `ci.yml` é governado.
4. **Rotina:** atualizar as 8 bibliotecas Python atrasadas de uma vez, com a suíte e o teste no PC.
5. **Licença do projeto:** escolha do Flavio.

## Como repetir

Fora do `.venv` do QUANTUM:

```
pip-audit -r requirements-lock.txt --no-deps --disable-pip
```

Na pasta `universidade/`: `npm install --package-lock-only` e `npm audit`. Depois, apagar o `package-lock.json`.

Fontes de 22/12/2026: PyPI, npm e a base OSV completa (`osv-vulnerabilities`, listas PyPI, npm, Go e GitHub Actions).
Duas entradas antigas do Pillow (OSV-2022-1074 e OSV-2022-715) só listam as versões 9.1.0 a 9.2.0 e foram descartadas.
Python: notas das versões 3.14.9 a 3.14.11 no repositório do CPython. Uma busca sem resultado quer dizer "nada publicado",
não "sem falhas".
