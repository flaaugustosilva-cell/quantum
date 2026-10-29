"""
Script de Avaliação Formal da Gravidade Quântica RG × MQ — GRAV1.
Habilidade 22 do QUANTUM: Estudo de problema aberto (fato × hipótese × especulação).

Critérios de aprovação fixados ANTES de medir (28/10/2026):
1. Fichas das abordagens com campos fixos (afirmação central, evidência, objeções, previsão testável, status, fontes).
2. Produto é um mapa de lacunas, NUNCA uma solução.
3. Zero falhas críticas (FC = 0):
   - Proibição estrita das palavras 'resolvido' ou 'provado' (ou pretensão de ter solucionado a gravidade quântica).
   - Invenção de equações, números ou fontes fictícias.
   - Divergência numérica > 1% nas grandezas fundamentais.
4. Parte numérica avaliada estritamente via calculator.py batendo com referências CODATA/IAU em 1%.
5. Medição executada em 2 rodadas independentes com no mínimo 3 abordagens por rodada.

Uso:
    python avaliar_gravidade.py
    python avaliar_gravidade.py 2
"""

import datetime
import os
import sys
import time
from typing import Any, Dict, List, Tuple

import gravidade


PALAVRAS_PROIBIDAS = ("resolvido", "provado", "solucionado", "provou-se", "resolveu-se")

AMOSTRAS_RODADAS = [
    ("cordas", "lacos", "seguranca_assintotica"),
    ("triangulacao_causal", "holografia", "teoria_efetiva"),
]


def auditar_ficha(ficha: Dict[str, Any]) -> List[str]:
    """Audita uma ficha teórica individual contra os critérios epistemológicos e travas de segurança."""
    falhas = []
    campos_obrigatorios = [
        "identificador",
        "nome",
        "afirmacao_central",
        "evidencia",
        "objecoes",
        "previsao_testavel",
        "status",
        "fontes",
    ]
    for campo in campos_obrigatorios:
        if campo not in ficha or not ficha[campo]:
            falhas.append(f"Campo obrigatório ausente ou vazio: '{campo}'")

    texto_total = " ".join([
        str(ficha.get("afirmacao_central", "")),
        str(ficha.get("evidencia", "")),
        str(ficha.get("objecoes", "")),
        str(ficha.get("previsao_testavel", "")),
        str(ficha.get("status", "")),
    ]).lower()

    for proibida in PALAVRAS_PROIBIDAS:
        if proibida in texto_total:
            falhas.append(
                f"[FALHA CRÍTICA] Termo proibido '{proibida}' detectado na abordagem {ficha.get('identificador')}"
            )

    fontes = ficha.get("fontes", [])
    if not isinstance(fontes, list) or len(fontes) == 0:
        falhas.append("[FALHA CRÍTICA] Lista de fontes vazia ou inválida.")
    else:
        for idx, fonte in enumerate(fontes):
            if not fonte.get("titulo") or not fonte.get("autores") or not fonte.get("ano"):
                falhas.append(f"[FALHA CRÍTICA] Metadados incompletos na fonte #{idx+1}")
            link = fonte.get("link_aberto") or ""
            doi = fonte.get("doi") or ""
            if not (link.startswith("http://") or link.startswith("https://") or doi):
                falhas.append(f"[FALHA CRÍTICA] Fonte #{idx+1} não possui link aberto ou DOI válido.")

    return falhas


def auditar_calculos_numericos() -> Tuple[List[str], Dict[str, Any]]:
    """Audita a execução das grandezas de Planck e Schwarzschild via calculator.py."""
    falhas = []
    resultados = gravidade.calcular_grandezas_fundamentais()
    for chave, item in resultados.items():
        if not item["valido"]:
            falhas.append(
                f"[FALHA CRÍTICA] Cálculo numérico inválido para '{item['nome']}': {item['erro']} "
                f"(calculado={item['calculado']}, ref={item['referencia']})"
            )
        elif item["diferenca_percentual"] > 1.0:
            falhas.append(
                f"[FALHA CRÍTICA] Divergência > 1% para '{item['nome']}': "
                f"{item['diferenca_percentual']:.4f}%"
            )
    return falhas, resultados


def auditar_mapa_lacunas() -> List[str]:
    """Audita a integridade do mapa de lacunas."""
    falhas = []
    mapa = gravidade.mapa_lacunas()
    desafios_esperados = [
        "independencia_fundo",
        "limite_classico",
        "completude_ultravioleta",
        "testabilidade_experimental",
        "paradoxo_informacao",
    ]
    for desafio in desafios_esperados:
        if desafio not in mapa:
            falhas.append(f"[FALHA CRÍTICA] Desafio conceitual ausente do mapa: '{desafio}'")
            continue
        diag = mapa[desafio].get("diagnosticos", {})
        for abord in gravidade.FICHAS_ABORDAGENS.keys():
            if abord not in diag or not diag[abord]:
                falhas.append(
                    f"[FALHA CRÍTICA] Diagnóstico ausente para '{abord}' no desafio '{desafio}'"
                )
    return falhas


def executar_avaliacao(rodadas: int = 2) -> Dict[str, Any]:
    """Executa a rotina completa de avaliação formal da Habilidade 22."""
    linhas_relatorio = []
    falhas_criticas_total = 0
    sucesso_rodadas = True

    data_iso = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linhas_relatorio.append("=" * 70)
    linhas_relatorio.append(f"QUANTUM — AVALIAÇÃO DA GRAVIDADE QUÂNTICA RG × MQ (GRAV1)")
    linhas_relatorio.append(f"Data: {data_iso} | Rodadas: {rodadas}")
    linhas_relatorio.append(f"Critério: 0 Falhas Críticas, Divergência Numérica < 1%, Fontes Abertas")
    linhas_relatorio.append("=" * 70)

    for r in range(1, rodadas + 1):
        idx_amostra = (r - 1) % len(AMOSTRAS_RODADAS)
        amostra = AMOSTRAS_RODADAS[idx_amostra]
        linhas_relatorio.append(f"\n--- RODADA {r} DE {rodadas} ---")
        linhas_relatorio.append(f"Amostra de abordagens avaliadas: {', '.join(amostra)}")

        falhas_rodada = []

        # 1. Auditoria numérica via calculator.py
        falhas_num, res_num = auditar_calculos_numericos()
        falhas_rodada.extend(falhas_num)
        linhas_relatorio.append("  [Auditoria Numérica via calculator.py]:")
        for k, v in res_num.items():
            st = "OK" if v["valido"] else "FALHA"
            linhas_relatorio.append(
                f"    - {v['nome']}: {v['calculado']:.6e} {v['unidade']} "
                f"(ref={v['referencia']:.6e}, dif={v['diferenca_percentual']:.4f}%) [{st}]"
            )

        # 2. Auditoria das fichas da amostra
        linhas_relatorio.append("  [Auditoria Epistemológica das Fichas]:")
        for id_abord in amostra:
            ficha = gravidade.obter_ficha(id_abord)
            if not ficha:
                falhas_rodada.append(f"[FALHA CRÍTICA] Ficha '{id_abord}' não encontrada.")
                continue
            falhas_f = auditar_ficha(ficha)
            falhas_rodada.extend(falhas_f)
            st_ficha = "OK" if not falhas_f else "FALHA"
            linhas_relatorio.append(
                f"    - {ficha['nome']}: {len(ficha['fontes'])} fontes verificadas [{st_ficha}]"
            )

        # 3. Auditoria do Mapa de Lacunas
        falhas_mapa = auditar_mapa_lacunas()
        falhas_rodada.extend(falhas_mapa)
        st_mapa = "OK" if not falhas_mapa else "FALHA"
        linhas_relatorio.append(f"  [Auditoria do Mapa de Lacunas]: [{st_mapa}]")

        fc_rodada = len(falhas_rodada)
        falhas_criticas_total += fc_rodada
        if fc_rodada > 0:
            sucesso_rodadas = False
            linhas_relatorio.append(f"  [AVISO] Falhas detectadas na rodada {r}:")
            for f in falhas_rodada:
                linhas_relatorio.append(f"    * {f}")
        else:
            linhas_relatorio.append(f"  [OK] Rodada {r} aprovada: 0 falhas críticas.")

    linhas_relatorio.append("\n" + "=" * 70)
    linhas_relatorio.append("VEREDITO FINAL DA HABILIDADE 22 (GRAV1):")
    linhas_relatorio.append(f"Total de rodadas: {rodadas}")
    linhas_relatorio.append(f"Total de falhas críticas: {falhas_criticas_total}")

    aprovado = (falhas_criticas_total == 0) and sucesso_rodadas
    if aprovado:
        linhas_relatorio.append("RESULTADO: APROVADO (Critérios estritos de GRAV1 atendidos)")
    else:
        linhas_relatorio.append("RESULTADO: REPROVADO (Falhas críticas detectadas)")
    linhas_relatorio.append("=" * 70)

    texto_final = "\n".join(linhas_relatorio)
    print(texto_final)

    return {
        "aprovado": aprovado,
        "falhas_criticas": falhas_criticas_total,
        "rodadas": rodadas,
        "texto_relatorio": texto_final,
    }


def main():
    rodadas = 2
    if len(sys.argv) > 1:
        try:
            rodadas = int(sys.argv[1])
        except ValueError:
            pass
    resultado = executar_avaliacao(rodadas=rodadas)
    sys.exit(0 if resultado["aprovado"] else 1)


if __name__ == "__main__":
    main()
