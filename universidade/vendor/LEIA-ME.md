# Bibliotecas e dados de terceiros

| Arquivo | Origem | Licença |
|---|---|---|
| `hanzi-writer.min.js` | [Hanzi Writer](https://github.com/chanind/hanzi-writer) v3.7.3 (npm `hanzi-writer`) | MIT (`LICENCA-hanzi-writer-MIT.txt`) |
| `tracos.json` | Recorte do pacote npm `hanzi-writer-data` 2.0.1, derivado do projeto Make Me a Hanzi: só os caracteres usados no app | Arphic Public License (`LICENCA-dados-tracos-ARPHICPL.TXT`) |
| Ícones (23) dentro de `fonte/idiomas-base.html` (`const ICONS`) | [Lucide](https://lucide.dev), versão antiga próxima da 0.468.0 | ISC, com parte MIT do Feather (`LICENCA-lucide-ISC-MIT.txt`) |
| CSS no início de `fonte/idiomas-base.html` | [Tailwind CSS](https://tailwindcss.com) v3.4.17 | MIT (`LICENCA-tailwindcss-MIT.txt`) |

Os ícones e o CSS também vão para o `index.html`, que é gerado.

**Aviso de modificação (pedido pela Arphic Public License):** `tracos.json` não é o original. Em 16/12/2026,
59 caracteres do `hanzi-writer-data` 2.0.1 foram reunidos num arquivo só por `fonte/gerar_tracos.py`, sem mudar os traços.

Para atualizar `tracos.json` depois de incluir palavras novas em mandarim, veja `fonte/gerar_tracos.py`.
Tudo fica dentro do app (funciona sem internet depois de aberto uma vez).
