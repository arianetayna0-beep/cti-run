"""Leitura e padronização de planilhas CTI."""

import re
import unicodedata
from pathlib import Path

import pandas as pd


ALIASES = {
    "codigo": ["codigocti", "codigocliente", "clientecti", "codigo", "id"],
    "consultor": ["consultor", "consultorresponsavel"],
    "segmento": ["segmento", "segmentoatuacao", "ramo", "setor"],
    "nivel": ["nivel", "nivelcliente", "classificacao"],
    "faturamento": ["faturamentoanual", "faturamento", "faixafaturamento", "faixafaturamentoanual"],
    "servicos": ["servicos", "servicoscontratados", "servicocontratado"],
    "data_contratacao": ["datacontratacao", "datainicio", "data"],
}

SEGMENTOS_CANONICOS = {
    "ind": "Indústria",
    "industrial": "Indústria",
    "industria": "Indústria",
    "indstria": "Indústria",
    "com": "Comércio",
    "comercial": "Comércio",
    "comercio": "Comércio",
    "comrcio": "Comércio",
    "serv": "Serviços",
    "servico": "Serviços",
    "servicos": "Serviços",
    "servio": "Serviços",
    "servios": "Serviços",
    "saude": "Saúde",
    "sade": "Saúde",
    "educacao": "Educação",
    "educao": "Educação",
    "tecnologia": "Tecnologia",
}


def chave(valor: object) -> str:
    texto = unicodedata.normalize("NFKD", str(valor)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", texto)


def ler_planilha(caminho: Path) -> pd.DataFrame:
    if caminho.suffix.lower() == ".csv":
        bruto = pd.read_csv(caminho, sep=None, engine="python")
    elif caminho.suffix.lower() in {".xlsx", ".xls"}:
        bruto = pd.read_excel(caminho)
    else:
        raise ValueError("Formato inválido. Use XLSX, XLS ou CSV.")

    return limpar_dataframe(bruto)


def limpar_dataframe(bruto: pd.DataFrame) -> pd.DataFrame:
    """Aplica a mesma normalização a planilhas e lotes recebidos pela API."""
    por_chave = {chave(coluna): coluna for coluna in bruto.columns}
    renomear = {}
    for destino, nomes in ALIASES.items():
        origem = next((por_chave[nome] for nome in nomes if nome in por_chave), None)
        if origem is not None:
            renomear[origem] = destino
    df = bruto.rename(columns=renomear)
    for coluna in ["codigo", "consultor", "segmento", "nivel", "servicos"]:
        if coluna not in df:
            df[coluna] = ""
        df[coluna] = df[coluna].fillna("").astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    if "faturamento" not in df:
        df["faturamento"] = pd.NA
    def numero(valor: object):
        texto = re.sub(r"[^\d,.-]", "", str(valor))
        if "," in texto and "." in texto:
            texto = texto.replace(".", "").replace(",", ".")
        elif "," in texto:
            texto = texto.replace(",", ".")
        return texto
    df["faturamento"] = pd.to_numeric(df["faturamento"].map(numero), errors="coerce")
    df["segmento"] = df["segmento"].map(
        lambda valor: SEGMENTOS_CANONICOS.get(chave(valor), valor.strip().capitalize())
        if valor.strip() else "Não informado"
    )
    df["nivel"] = df["nivel"].str.upper().replace("", "Não informado")
    df["consultor"] = df["consultor"].str.title().replace("", "Não informado")
    df["servicos"] = df["servicos"].str.replace(r"\s*[;,]\s*", ";", regex=True).str.strip(";")
    if "data_contratacao" in df:
        df["data_contratacao"] = pd.to_datetime(df["data_contratacao"], errors="coerce", dayfirst=True)
    return df.dropna(how="all").reset_index(drop=True)
