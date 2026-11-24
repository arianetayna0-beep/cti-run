import logging
import os
from typing import Any

from fastapi import FastAPI, Header, HTTPException
import pandas as pd
from pydantic import BaseModel

import config  # noqa: F401
from analise import calcular
from limpeza import tratar
from main import processar_lote

log = logging.getLogger("analytics")
app = FastAPI(title="CTI Insights — ETL em Python")
_engine = None


class Pedido(BaseModel):
    loteId: int
    recebidas: int
    linhas: list[dict[str, Any]]


def _engine_azure():
    global _engine
    if _engine is None:
        import banco
        _engine = banco.criar_engine()
    return _engine


@app.get("/saude")
def saude() -> dict:
    return {"status": "ok"}


@app.post("/etl")
def etl(pedido: Pedido, x_etl_key: str | None = Header(default=None)) -> dict:
    chave = os.getenv("ETL_API_KEY", "").strip()
    if chave and x_etl_key != chave:
        raise HTTPException(status_code=401, detail="Chave do ETL inválida.")
    if not pedido.linhas:
        raise HTTPException(status_code=422, detail="Nenhuma linha válida foi enviada.")
    ok = processar_lote(_engine_azure(), pedido.loteId, pedido.linhas, pedido.recebidas)
    if not ok:
        raise HTTPException(status_code=500, detail="Falha no ETL (veja o terminal do Python).")
    return {"ok": True, "loteId": pedido.loteId}


@app.post("/testar")
def testar(linhas: list[dict[str, Any]]) -> dict:
    res = tratar(pd.DataFrame(linhas).astype(object))
    return calcular(res, len(linhas))