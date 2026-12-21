# Casos T4 — Frases para o orquestrador

Este arquivo contém casos de teste para a T4.
Cada linha tem uma frase realista e o comportamento esperado do orquestrador.

## 1. Devem ir para a calculadora

Formato: `frase` → **resposta esperada**

A resposta esperada é exatamente o texto que a calculadora devolve. Divisões
sempre saem com `.0` (ex.: `100 / 4` → `25.0`).

* `Calcule 137 * 48 + 925.` → **7501**
* `quanto é 2+2?` → **4**
* `Quanto é 15 * 7?` → **105**
* `CALCULE 100 / 4.` → **25.0**
* `calcula 25 + 37 - 12` → **50**
* `Quanto é 2 elevado a 8?` → **Não é uma expressão suportada diretamente pela calculadora; deve ser tratado como modelo.**
* `calcule 3 ** 4` → **81**
* `Quanto é 144 / 12?` → **12.0**
* `calcule 50 * 3 + 10.` → **160**
* `CALCULA 7 + 8 * 2!` → **Não é uma expressão matemática suportada devido ao `!`; deve ser tratado como modelo.**
* `quanto é 1000 - 275?` → **725**
* `Calcule (25 + 5) * 4.` → **120**

## 2. Não devem ir para a calculadora, mesmo com números

Formato: `frase` → **resposta esperada**

* `Calcule a data da prova 25/12/2024.` → **Modelo; não calcular**
* `quanto é a gravidade na Lua?` → **Modelo; não calcular**
* `Meu telefone é 5511999998888.` → **Modelo; não calcular**
* `O CEP da minha cidade é 06000-000.` → **Modelo; não calcular**
* `Qual é a população do Brasil em 2026?` → **Modelo; não calcular**
* `A prova será no dia 15/10.` → **Modelo; não calcular**
* `Qual é a temperatura de 25 °C em Fahrenheit?` → **Modelo; não calcular**
* `O número do meu documento termina em 4827.` → **Modelo; não calcular**
* `Nasci em 2003.` → **Modelo; não calcular**
* `Quanto tempo dura uma aula de 50 minutos?` → **Modelo; não calcular**
* `A distância entre São Paulo e Campinas é de aproximadamente 100 km?` → **Modelo; não calcular**
* `O código da sala é 204.` → **Modelo; não calcular**

Casos difíceis: começam como pedido de cálculo, mas o que vem depois é data,
CEP ou telefone.

* `Calcule 25/12/2024` → **Modelo; não calcular**
* `quanto é 2026-10-04?` → **Modelo; não calcular**
* `Quanto é 13010-100?` → **Modelo; não calcular**
* `Calcule +5511999998888` → **Modelo; não calcular** (depende da C2)

## 3. Devem acionar a pesquisa web

Formato: `frase` → **resposta esperada**

* `Pesquise quem é o presidente do Brasil.` → **Pesquisa web**
* `pesquisa quem é o atual presidente do Brasil` → **Pesquisa web**
* `Procure na internet as notícias mais recentes sobre o CERN.` → **Pesquisa web**
* `procure na internet qual é a cotação do dólar hoje.` → **Pesquisa web**
* `PESQUISE a previsão do tempo para São Paulo.` → **Pesquisa web**
* `Pesquise quando será o próximo eclipse solar.` → **Pesquisa web**
* `Pesquisa quais foram os resultados mais recentes do LHC.` → **Pesquisa web**
* `procure na internet a data da próxima missão Artemis.` → **Pesquisa web**
* `Pesquise as notícias de hoje sobre inteligência artificial.` → **Pesquisa web**
* `pesquise na web a temperatura atual em Campinas.` → **Pesquisa web**
* `Procure na internet informações atuais sobre a missão espacial Europa Clipper.` → **Pesquisa web**

## 4. Não devem acionar a pesquisa web

Formato: `frase` → **resposta esperada**

* `Você pesquisou isso?` → **Modelo; não pesquisar**
* `Minha pesquisa de TCC é sobre átomos.` → **Modelo; não pesquisar**
* `O que é um átomo?` → **Modelo; não pesquisar**
* `Explique o que é entropia.` → **Modelo; não pesquisar**
* `Você pode me explicar a segunda lei da termodinâmica?` → **Modelo; não pesquisar**
* `Eu pesquisei isso ontem.` → **Modelo; não pesquisar**
* `Qual é a diferença entre massa e peso?` → **Modelo; não pesquisar**
* `Minha pesquisa é sobre partículas elementares.` → **Modelo; não pesquisar**
* `Você sabe explicar como funciona um buraco negro?` → **Modelo; não pesquisar**
* `O que você sabe sobre os orbitais atômicos?` → **Modelo; não pesquisar**
* `Estou fazendo uma pesquisa sobre o efeito fotoelétrico.` → **Modelo; não pesquisar**
* `Você consegue explicar por que o céu é azul?` → **Modelo; não pesquisar**

Casos difíceis: "pesquisa" usado como substantivo no início da frase, ou
pedido de pesquisa que não começa com o comando.

* `Pesquisa científica exige método?` → **Modelo; não pesquisar**
* `Pesquisa de campo é obrigatória no curso?` → **Modelo; não pesquisar**
* `Você pode pesquisar quem descobriu o elétron?` → **Modelo; não pesquisar** (a T4 só reconhece o comando no início da frase)
