"""Tratamento e análise descritiva da planilha CTI para a entrega do PI2."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from analise import analisar
from limpeza import ler_planilha


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("planilha", type=Path)
    parser.add_argument("--saida", type=Path, default=Path("relatorio-cti"))
    args = parser.parse_args()
    resultado = analisar(ler_planilha(args.planilha), args.saida)
    print(json.dumps(resultado, ensure_ascii=False, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
