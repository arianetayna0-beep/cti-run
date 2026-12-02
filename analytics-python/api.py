"""API HTTP da camada de ciência de dados do CTI Insights."""

from __future__ import annotations

import os
import secrets
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from fastapi import FastAPI, Header, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from dotenv import load_dotenv

from analise import analisar
from limpeza import limpar_dataframe

load_dotenv()


class ConsultorEntrada(BaseModel):
    nome: str | None = None


class ClienteEntrada(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    codigo_cti: str = Field(alias="codigoCTI")
    nome: str | None = None
    segmento: str
    nivel: str
    faturamento: float = Field(alias="faixaFaturamento")
    servicos: str = Field(alias="servicosContratados")
    consultor: ConsultorEntrada | None = None


app = FastAPI(
    title="CTI Insights Analytics",
    description="Limpeza, estatística e insights para os lotes enviados pelo back-end Java.",
    version="1.0.0",
)


def validar_chave(chave_recebida: str | None) -> None:
    chave_esperada = os.getenv("ETL_API_KEY", "cti-local-dev-key")
    if not chave_recebida or not secrets.compare_digest(chave_recebida, chave_esperada):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Chave ETL inválida.")


@app.get("/saude", tags=["infraestrutura"])
def saude() -> dict[str, str]:
    return {"status": "ok", "service": "cti-insights-analytics"}


@app.post("/etl", tags=["análise"])
def executar_etl(
    clientes: list[ClienteEntrada],
    x_etl_key: str | None = Header(default=None, alias="X-ETL-Key"),
) -> dict:
    validar_chave(x_etl_key)
    if not clientes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="O lote não contém clientes.")

    registros = [
        {
            "codigo": cliente.codigo_cti,
            "consultor": cliente.consultor.nome if cliente.consultor else "",
            "segmento": cliente.segmento,
            "nivel": cliente.nivel,
            "faturamento": cliente.faturamento,
            "servicos": cliente.servicos,
        }
        for cliente in clientes
    ]

    try:
        dataframe = limpar_dataframe(pd.DataFrame(registros))
        with TemporaryDirectory(prefix="cti-relatorio-") as pasta:
            return analisar(dataframe, Path(pasta))
    except (ValueError, TypeError) as erro:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(erro)) from erro
