"""Camada de persistência (L do ETL): único arquivo que conversa com o PostgreSQL."""
from __future__ import annotations

from datetime import datetime, timezone
import json
from typing import Any

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from config import database_url


def criar_engine() -> Engine:
    """Cria o engine de conexão com o banco usando as configurações do .env."""
    return create_engine(database_url(), pool_pre_ping=True, future=True)


def testar_conexao() -> tuple[bool, str]:
    """Executa um SELECT 1 simples para verificar se o banco responde."""
    engine = criar_engine()
    try:
        with engine.connect() as conn:
            valor = conn.execute(text("SELECT 1")).scalar()
            return True, f"Conectou! (SELECT 1 -> {valor})"
    except Exception as exc:
        return False, f"Falha na conexão: {exc}"
    finally:
        engine.dispose()


def _garantir_tabelas_etl(conn: Any) -> None:
    """Garante as tabelas previstas na aula caso ainda não existam no banco."""
    conn.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS upload_lote (
                id BIGSERIAL PRIMARY KEY,
                arquivo_nome VARCHAR(255) NOT NULL DEFAULT 'planilha',
                status VARCHAR(30) NOT NULL DEFAULT 'PROCESSANDO',
                total_linhas INT NOT NULL DEFAULT 0,
                linhas_validas INT NOT NULL DEFAULT 0,
                linhas_invalidas INT NOT NULL DEFAULT 0,
                com_aviso INT NOT NULL DEFAULT 0,
                mensagem TEXT,
                atualizado_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );
            """
        )
    )
    conn.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS segmento (
                id BIGSERIAL PRIMARY KEY,
                nome VARCHAR(120) UNIQUE NOT NULL
            );
            """
        )
    )
    conn.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS consultor (
                id BIGSERIAL PRIMARY KEY,
                nome VARCHAR(160) UNIQUE NOT NULL
            );
            """
        )
    )
    conn.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS servico (
                id BIGSERIAL PRIMARY KEY,
                nome VARCHAR(160) UNIQUE NOT NULL
            );
            """
        )
    )
    conn.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS cliente (
                id BIGSERIAL PRIMARY KEY,
                lote_id BIGINT NOT NULL REFERENCES upload_lote(id) ON DELETE CASCADE,
                codigo_cti VARCHAR(80),
                nome VARCHAR(220),
                cidade VARCHAR(140),
                segmento VARCHAR(120),
                consultor VARCHAR(160),
                faturamento_anual NUMERIC(16, 2),
                data_inicio DATE,
                dados_originais JSONB
            );
            """
        )
    )
    conn.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS contrato (
                id BIGSERIAL PRIMARY KEY,
                lote_id BIGINT NOT NULL REFERENCES upload_lote(id) ON DELETE CASCADE,
                cliente_id BIGINT REFERENCES cliente(id) ON DELETE CASCADE,
                servico_nome VARCHAR(160) NOT NULL
            );
            """
        )
    )
    conn.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS estatistica_lote (
                lote_id BIGINT PRIMARY KEY REFERENCES upload_lote(id) ON DELETE CASCADE,
                resumo_json JSONB NOT NULL,
                processado_em TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );
            """
        )
    )


def criar_lote(
    arquivo_nome: str = "planilha",
    total_linhas: int = 0,
    invalidas: int = 0,
    com_aviso: int = 0,
) -> int:
    """Cria o registro do lote em upload_lote com status PROCESSANDO e retorna o id."""
    engine = criar_engine()
    try:
        with engine.begin() as conn:
            _garantir_tabelas_etl(conn)
            lote_id = conn.execute(
                text(
                    """
                    INSERT INTO upload_lote (
                        arquivo_nome, status, total_linhas, linhas_validas,
                        linhas_invalidas, com_aviso, mensagem, atualizado_em
                    )
                    VALUES (
                        :arquivo_nome, 'PROCESSANDO', :total_linhas, 0,
                        :invalidas, :com_aviso, NULL, :agora
                    )
                    RETURNING id;
                    """
                ),
                {
                    "arquivo_nome": arquivo_nome,
                    "total_linhas": int(total_linhas),
                    "invalidas": int(invalidas),
                    "com_aviso": int(com_aviso),
                    "agora": datetime.now(timezone.utc),
                },
            ).scalar_one()
        return int(lote_id)
    finally:
        engine.dispose()


def gravar_resultado(
    lote_id: int,
    df_limpo: pd.DataFrame,
    analise: dict[str, Any],
) -> dict[str, Any]:
    """Grava dimensões (sem repetir), clientes, contratos, estatística e marca PROCESSADO."""
    engine = criar_engine()
    try:
        with engine.begin() as conn:
            _garantir_tabelas_etl(conn)

            # Evita duplicar dados se o mesmo lote for reprocessado
            conn.execute(text("DELETE FROM contrato WHERE lote_id = :lote_id"), {"lote_id": lote_id})
            conn.execute(text("DELETE FROM cliente WHERE lote_id = :lote_id"), {"lote_id": lote_id})

            for row in df_limpo.to_dict(orient="records"):
                segmento = row.get("segmento")
                consultor = row.get("consultor")
                servicos = row.get("servicos") or []

                if segmento:
                    conn.execute(
                        text("INSERT INTO segmento (nome) VALUES (:nome) ON CONFLICT (nome) DO NOTHING"),
                        {"nome": segmento},
                    )
                if consultor:
                    conn.execute(
                        text("INSERT INTO consultor (nome) VALUES (:nome) ON CONFLICT (nome) DO NOTHING"),
                        {"nome": consultor},
                    )

                cliente_id = conn.execute(
                    text(
                        """
                        INSERT INTO cliente (
                            lote_id, codigo_cti, nome, cidade, segmento,
                            consultor, faturamento_anual, data_inicio, dados_originais
                        )
                        VALUES (
                            :lote_id, :codigo_cti, :nome, :cidade, :segmento,
                            :consultor, :faturamento_anual, :data_inicio, CAST(:dados_originais AS JSONB)
                        )
                        RETURNING id;
                        """
                    ),
                    {
                        "lote_id": lote_id,
                        "codigo_cti": row.get("codigo_cti"),
                        "nome": row.get("nome"),
                        "cidade": row.get("cidade"),
                        "segmento": segmento,
                        "consultor": consultor,
                        "faturamento_anual": row.get("faturamento_anual"),
                        "data_inicio": row.get("data_inicio"),
                        "dados_originais": json.dumps(row, default=str, ensure_ascii=False),
                    },
                ).scalar_one()

                if isinstance(servicos, list):
                    for srv in servicos:
                        nome_srv = str(srv).strip()
                        if not nome_srv:
                            continue
                        conn.execute(
                            text("INSERT INTO servico (nome) VALUES (:nome) ON CONFLICT (nome) DO NOTHING"),
                            {"nome": nome_srv},
                        )
                        conn.execute(
                            text(
                                """
                                INSERT INTO contrato (lote_id, cliente_id, servico_nome)
                                VALUES (:lote_id, :cliente_id, :servico_nome);
                                """
                            ),
                            {
                                "lote_id": lote_id,
                                "cliente_id": int(cliente_id),
                                "servico_nome": nome_srv,
                            },
                        )

            conn.execute(
                text(
                    """
                    INSERT INTO estatistica_lote (lote_id, resumo_json, processado_em)
                    VALUES (:lote_id, CAST(:resumo_json AS JSONB), :processado_em)
                    ON CONFLICT (lote_id) DO UPDATE
                    SET resumo_json = EXCLUDED.resumo_json,
                        processado_em = EXCLUDED.processado_em;
                    """
                ),
                {
                    "lote_id": lote_id,
                    "resumo_json": json.dumps(analise, default=str, ensure_ascii=False),
                    "processado_em": datetime.now(timezone.utc),
                },
            )

            conn.execute(
                text(
                    """
                    UPDATE upload_lote
                    SET status = 'PROCESSADO',
                        linhas_validas = :linhas_validas,
                        mensagem = NULL,
                        atualizado_em = :agora
                    WHERE id = :lote_id;
                    """
                ),
                {
                    "lote_id": lote_id,
                    "linhas_validas": int(len(df_limpo)),
                    "agora": datetime.now(timezone.utc),
                },
            )

        return {
            "lote_id": lote_id,
            "status": "PROCESSADO",
            "linhas_validas": int(len(df_limpo)),
        }
    finally:
        engine.dispose()


def marcar_erro(lote_id: int, mensagem_erro: str) -> None:
    """Atualiza o lote em upload_lote para ERRO com a mensagem resumida da falha."""
    engine = criar_engine()
    try:
        with engine.begin() as conn:
            _garantir_tabelas_etl(conn)
            conn.execute(
                text(
                    """
                    UPDATE upload_lote
                    SET status = 'ERRO',
                        mensagem = :mensagem,
                        atualizado_em = :agora
                    WHERE id = :lote_id;
                    """
                ),
                {
                    "lote_id": lote_id,
                    "mensagem": mensagem_erro[:2000],
                    "agora": datetime.now(timezone.utc),
                },
            )
    finally:
        engine.dispose()