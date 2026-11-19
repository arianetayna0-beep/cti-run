"""Script de diagnóstico para testar a conexão com o PostgreSQL."""
from banco import testar_conexao


def main() -> None:
    ok, mensagem = testar_conexao()
    print(mensagem)
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()