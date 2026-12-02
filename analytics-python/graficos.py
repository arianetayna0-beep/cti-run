"""Geração dos gráficos PNG do relatório."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def gerar_graficos(df: pd.DataFrame, saida: Path) -> None:
    saida.mkdir(parents=True, exist_ok=True)
    num = df["faturamento"].dropna()
    freq_segmento = df["segmento"].value_counts()
    plt.figure(figsize=(8, 4))
    plt.bar(freq_segmento.index, freq_segmento, color="#16866b")
    plt.title("Clientes por segmento")
    plt.ylabel("Clientes")
    plt.tight_layout()
    plt.savefig(saida / "clientes_por_segmento.png")
    plt.close()
    datas = df.loc[df.get("data_contratacao", pd.Series(dtype="datetime64[ns]")).notna()] if "data_contratacao" in df else pd.DataFrame()
    plt.figure(figsize=(8, 4))
    if not datas.empty:
        datas.groupby(datas["data_contratacao"].dt.to_period("M")).size().sort_index().plot(kind="line", marker="o", color="#16866b")
    else:
        plt.text(.5, .5, "Sem datas de contratação na planilha", ha="center", va="center", transform=plt.gca().transAxes)
    plt.title("Contratações por mês")
    plt.ylabel("Contratações")
    plt.tight_layout()
    plt.savefig(saida / "contratacoes_linha.png")
    plt.close()
    plt.figure(figsize=(8, 4))
    plt.scatter(
        df["faturamento"],
        df["servicos"].str.count(";").add(df["servicos"].ne("").astype(int)),
        alpha=.7,
        color="#16866b",
    )
    plt.title("Faturamento e quantidade de serviços")
    plt.xlabel("Faturamento (R$)")
    plt.ylabel("Serviços")
    plt.tight_layout()
    plt.savefig(saida / "faturamento_dispersao.png")
    plt.close()
    plt.figure(figsize=(8, 4))
    if not num.empty:
        num.plot(kind="hist", bins=10, color="#16866b")
    else:
        plt.text(.5, .5, "Sem faturamentos numéricos", ha="center", va="center", transform=plt.gca().transAxes)
    plt.title("Distribuição do faturamento")
    plt.xlabel("Faturamento (R$)")
    plt.tight_layout()
    plt.savefig(saida / "faturamento_histograma.png")
    plt.close()
    plt.figure(figsize=(8, 4))
    if not num.empty:
        df.boxplot(column="faturamento", by="segmento", rot=35)
    else:
        plt.text(.5, .5, "Sem faturamentos numéricos", ha="center", va="center", transform=plt.gca().transAxes)
    plt.suptitle("")
    plt.title("Faturamento por segmento")
    plt.tight_layout()
    plt.savefig(saida / "faturamento_boxplot.png")
    plt.close()
