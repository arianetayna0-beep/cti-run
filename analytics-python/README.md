# Ciência de dados — CTI Insights

Camada responsável por padronizar os dados, calcular estatísticas descritivas, executar testes estatísticos, produzir insights e gerar gráficos.

- **Produção:** [https://ctirun-analytics-python-dybgaehjb6a8dyds.chilecentral-01.azurewebsites.net](https://ctirun-analytics-python-dybgaehjb6a8dyds.chilecentral-01.azurewebsites.net)
- **Health check:** [GET /saude](https://ctirun-analytics-python-dybgaehjb6a8dyds.chilecentral-01.azurewebsites.net/saude)
- **Swagger:** [GET /docs](https://ctirun-analytics-python-dybgaehjb6a8dyds.chilecentral-01.azurewebsites.net/docs)
- **ReDoc:** [GET /redoc](https://ctirun-analytics-python-dybgaehjb6a8dyds.chilecentral-01.azurewebsites.net/redoc)
- **Local:** `http://localhost:8000`

## Stack real

- Python 3.10 ou superior.
- FastAPI, Uvicorn e Pydantic para a API HTTP e os contratos de entrada.
- python-dotenv para carregar `.env` somente no desenvolvimento local.
- pandas e NumPy para tratamento e medidas.
- SciPy para Shapiro-Wilk e qui-quadrado.
- Matplotlib para gráficos.
- OpenPyXL para `.xlsx` e xlrd para `.xls`.

Esta camada é um serviço FastAPI separado. O Java envia o lote por HTTP e continua responsável pelo PostgreSQL; por isso SQLAlchemy e psycopg não são necessários nesta implementação.

## Interfaces disponíveis

| Interface | Endereço/comando |
|---|---|
| Health check | `GET /saude` |
| Pipeline protegido | `POST /etl`, cabeçalho `X-ETL-Key` |
| Swagger | `GET /docs` |
| ReDoc | `GET /redoc` |
| OpenAPI | `GET /openapi.json` |
| Execução isolada | `python cti_insights.py <arquivo> --saida <pasta>` |

`/saude`, `/docs` e `/redoc` são públicos. `/etl` exige a mesma chave configurada como `ETL_API_KEY` no Python e `ETL_KEY` no Java.

## Pipeline em lote

```mermaid
flowchart TD
    J[AnalisePythonService.java] -->|POST /etl + X-ETL-Key| A[api.py / FastAPI]
    A -->|Pydantic + DataFrame| L[limpeza.py]
    L --> N[analise.py]
    N --> I[insights.py]
    N --> G[graficos.py]
    I --> R[relatório JSON HTTP]
    G --> P[arquivos PNG]
    R --> J
    J -->|salva JSON| B[(PostgreSQL / analises_lote)]
```

Arquivos:

| Arquivo | Responsabilidade |
|---|---|
| `api.py` | FastAPI, modelos Pydantic, autenticação interna e endpoint `/etl` |
| `cti_insights.py` | argumentos, encadeamento do pipeline e JSON final |
| `limpeza.py` | leitura, aliases, textos, números e datas |
| `analise.py` | estatísticas, testes, agrupamentos e composição do resultado |
| `insights.py` | frases interpretativas baseadas nos dados |
| `graficos.py` | linha temporal, dispersão, histograma e boxplot |

Não existe `banco.py`: a persistência permanece no Spring Boot. `api.py` atende o fluxo web e `cti_insights.py` mantém uma entrada de linha de comando para testes isolados.

## Limpeza e normalização

### Nomes de colunas

A função `chave` remove acentos, espaços e símbolos e converte para minúsculas. Assim, `Faixa de Faturamento` e `faixa_faturamento` podem ser comparadas pelos aliases configurados.

### Textos

- Remove espaços nas extremidades e reduz espaços repetidos.
- Segmentos conhecidos recebem forma canônica.
- Níveis são convertidos para maiúsculas.
- Consultores usam capitalização de nomes.
- Campos textuais vazios tornam-se `Não informado` onde a análise aceita ausência.

| Antes | Depois |
|---|---|
| `  industria ` | `Indústria` |
| `COMERCIO` | `Comércio` |
| ` b ` | `B` |
| `maria   silva` | `Maria Silva` |

Preposições de nomes, como `de`, `da` e `dos`, não recebem uma regra especial nesta versão. O uso de `title()` pode capitalizá-las; isso não altera os cálculos.

### Serviços

Vírgulas e pontos e vírgulas são aceitos como separadores. Espaços extras são removidos e a representação interna usa `;`.

| Antes | Depois |
|---|---|
| `Internet , Telefonia;  Cloud` | `Internet;Telefonia;Cloud` |

Não há dicionário de sinônimos de serviços no Python. A camada preserva o nome informado para não unir produtos diferentes sem regra de negócio aprovada.

### Valores

Símbolos monetários e caracteres não numéricos são removidos. Vírgula decimal é convertida para ponto.

| Antes | Depois |
|---|---:|
| `R$ 25.000,50` | `25000.50` |
| `15000` | `15000.00` |
| `não informado` | valor ausente (`NaN`) |

### Datas

Quando `data_contratacao` existe, `pandas.to_datetime` usa `dayfirst=True`. Datas impossíveis tornam-se ausentes e não entram no gráfico temporal.

| Antes | Depois |
|---|---|
| `31/10/2026` | data `2026-10-31` |
| `31/02/2026` | data ausente |

## Regras de descarte

- Linhas completamente vazias são descartadas.
- Valores de faturamento não numéricos não entram nos cálculos numéricos, mas a linha pode contribuir para contagens categóricas quando a execução ocorre isoladamente.
- Datas inválidas não entram na série temporal.
- No fluxo web normal, o front e o back bloqueiam código vazio, segmento vazio, nível fora de A/B/C, faturamento inválido ou negativo, serviços vazios e códigos duplicados antes de chamar o Python.

## Estatísticas

O bloco `faturamento` do JSON contém:

- quantidade de valores numéricos;
- média e mediana;
- desvio padrão amostral;
- mínimo, máximo e amplitude (`máximo - mínimo`);
- coeficiente de variação percentual (`desvio / média × 100`), quando a média não é zero;
- primeiro, segundo e terceiro quartis.

Também são gerados resumos por segmento e por nível com quantidade, média, mediana, desvio padrão, mínimo e máximo.

Testes disponíveis:

- Shapiro-Wilk para normalidade com 3 a 5.000 valores.
- Qui-quadrado para associação entre segmento e nível quando a tabela tem dimensões suficientes.

Os testes são evidências estatísticas, não garantias causais. O JSON inclui uma interpretação baseada em `p = 0,05`.

## Instalação

Na pasta `analytics-python`:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Execução isolada

A partir da raiz do repositório:

```powershell
python analytics-python/cti_insights.py planilhas-teste/01_sucesso_completo.xlsx --saida analytics-python/relatorio-teste
```

O relatório JSON é escrito no terminal e os PNGs são criados na pasta escolhida. Pastas `relatorio-*` estão ignoradas pelo Git.

## Execução integrada

Inicie a API na pasta `analytics-python`:

```powershell
$env:ETL_API_KEY="cti-local-dev-key"
python -m uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

Verifique `http://localhost:8000/saude` e `http://localhost:8000/docs`. O Java usa por padrão `http://localhost:8000/etl` e a mesma chave local.

## Deploy

No Azure, publique `analytics-python/` em um Web App Linux com Python 3.12. Use o comando de inicialização:

```text
python -m uvicorn api:app --host 0.0.0.0 --port 8000
```

Cadastre `ETL_API_KEY` nas variáveis do Web App. A API não precisa das credenciais do PostgreSQL.
