"""Entrada do trabalho do Python: processar_lote (chamado pela API em api.py).

O Spring envia as linhas válidas; aqui elas são limpas (limpeza.py), calculadas (analise.py)
e gravadas no Azure (banco.py).
"""
from __future__ import annotations

import logging

import pandas as pd

from analise import calcular
from limpeza import tratar

log = logging.getLogger("analytics")


def processar_lote(engine, lote_id: int, linhas: list[dict], recebidas: int) -> bool:
    import banco
    if not banco.reservar_lote(engine, lote_id, so_pendente=True):
        log.warning("Lote %s não está disponível para processamento.", lote_id)
        return False
    try:
        if not linhas:
            raise ValueError("o backend não enviou linhas válidas")
        bruto = pd.DataFrame(linhas).astype(object)
        res = tratar(bruto)
        payload = calcular(res, recebidas)
        banco.gravar_resultado(engine, lote_id, res.tratado, payload, len(res.rejeitadas))
        log.info("Lote %s processado.", lote_id)
        return True
    except Exception as e:  # noqa: BLE001 - qualquer falha deve aparecer na tela do usuário
        log.exception("Falha no lote %s", lote_id)
        banco.marcar_erro(engine, lote_id, f"Falha no ETL: {e}")
        return False