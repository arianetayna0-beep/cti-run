"""Estatísticas descritivas, testes e composição do relatório CTI."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, shapiro

from graficos import gerar_graficos
from insights import gerar_insights


def analisar(df: pd.DataFrame, saida: Path) -> dict:
    num = df["faturamento"].dropna()
    media = float(num.mean()) if len(num) else None
    desvio = float(num.std()) if len(num) > 1 else None
    quartis = np.percentile(num.to_numpy(dtype=float), [25, 50, 75]).tolist() if len(num) else [None, None, None]
    grupos = {}
    for coluna in ("segmento", "nivel"):
        resumo = df.groupby(coluna, dropna=False)["faturamento"].agg(
            quantidade="count", media="mean", mediana="median", desvio_padrao="std", minimo="min", maximo="max"
        ).round(2).reset_index()
        grupos[coluna] = json.loads(resumo.to_json(orient="records"))
    teste = {"nome": "Shapiro-Wilk", "interpretacao": "Amostra insuficiente para avaliar normalidade (mínimo de 3 valores)."}
    if 3 <= len(num) <= 5000:
        estatistica, pvalor = shapiro(num)
        teste = {"nome": "Shapiro-Wilk", "estatistica": round(float(estatistica), 4), "p_valor": round(float(pvalor), 6),
                 "interpretacao": "Não há evidência para rejeitar normalidade (p ≥ 0,05)." if pvalor >= .05 else "A distribuição difere de uma normal (p < 0,05)."}
    cruzamento = pd.crosstab(df["segmento"], df["nivel"])
    associacao = {"nome": "Qui-quadrado de independência", "interpretacao": "Dados insuficientes para o teste."}
    if cruzamento.shape[0] > 1 and cruzamento.shape[1] > 1 and cruzamento.values.sum() > 0:
        chi2, pvalor, gl, _ = chi2_contingency(cruzamento)
        associacao = {"nome": "Qui-quadrado de independência", "estatistica": round(float(chi2), 4), "graus_liberdade": int(gl), "p_valor": round(float(pvalor), 6),
                      "interpretacao": "Há associação estatisticamente detectável entre segmento e nível (p < 0,05)." if pvalor < .05 else "Não há evidência de associação entre segmento e nível (p ≥ 0,05)."}

    gerar_graficos(df, saida)
    insights = gerar_insights(df)
    return {"registros": int(len(df)), "faturamento": {"quantidade": int(len(num)), "media": round(media, 2) if media is not None else None,
            "mediana": round(float(num.median()), 2) if len(num) else None, "desvio_padrao": round(desvio, 2) if desvio is not None else None,
            "minimo": round(float(num.min()), 2) if len(num) else None, "maximo": round(float(num.max()), 2) if len(num) else None,
            "amplitude": round(float(num.max() - num.min()), 2) if len(num) else None,
            "coeficiente_variacao_percentual": round((desvio / media) * 100, 2) if desvio is not None and media not in (None, 0) else None,
            "quartil_1": round(float(quartis[0]), 2) if quartis[0] is not None else None,
            "quartil_2": round(float(quartis[1]), 2) if quartis[1] is not None else None,
            "quartil_3": round(float(quartis[2]), 2) if quartis[2] is not None else None},
            "por_segmento": grupos["segmento"], "por_nivel": grupos["nivel"], "testes": [teste, associacao], "insights": insights,
            "graficos": ["contratacoes_linha.png", "faturamento_dispersao.png", "faturamento_histograma.png", "faturamento_boxplot.png"]}
