"""Interpretações descritivas dos dados tratados."""

import pandas as pd


def gerar_insights(df: pd.DataFrame) -> list[str]:
    freq_segmento = df["segmento"].value_counts()
    num = df["faturamento"].dropna()
    insights = [f"{freq_segmento.index[0]} é o segmento mais frequente ({int(freq_segmento.iloc[0])} clientes)."] if len(freq_segmento) else []
    niveis = df["nivel"].value_counts()
    if len(niveis):
        insights.append(f"O nível {niveis.index[0]} é o mais comum ({int(niveis.iloc[0])} clientes).")
    if len(num):
        insights.append(f"O faturamento médio dos {len(num)} registros numéricos é R$ {num.mean():,.2f}.")
    if df["faturamento"].isna().any():
        insights.append(f"{int(df['faturamento'].isna().sum())} registros não têm faturamento numérico e ficaram fora dessas medidas.")
    if "data_contratacao" not in df or df["data_contratacao"].notna().sum() == 0:
        insights.append("A planilha não tem datas válidas de contratação; não é possível concluir tendência temporal.")
    return insights
