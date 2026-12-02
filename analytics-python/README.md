# Ciência de dados — CTI Insights

Camada responsável por padronizar os dados, calcular estatísticas descritivas, executar testes estatísticos, produzir insights e gerar gráficos.

## Stack real

- Python 3.10 ou superior.
- pandas e NumPy para tratamento e medidas.
- SciPy para Shapiro-Wilk e qui-quadrado.
- Matplotlib para gráficos.
- OpenPyXL para `.xlsx` e xlrd para `.xls`.

Os materiais de referência descrevem FastAPI, Uvicorn, Pydantic, SQLAlchemy, psycopg e python-dotenv. Esses pacotes não fazem parte desta implementação. O Python é um worker executado pelo Java e não acessa o banco diretamente.

## Interfaces disponíveis

| Interface | Endereço/comando |
|---|---|
| Health check geral | `GET /api/health` no back-end Spring |
| Execução Python | `python cti_insights.py <arquivo> --saida <pasta>` |
| Swagger `/docs` | não se aplica; não há API FastAPI |
| ReDoc `/redoc` | não se aplica; não há API FastAPI |

Essa diferença é intencionalmente documentada para que outro desenvolvedor não procure endpoints que o código não oferece.

## Pipeline em lote

```mermaid
flowchart TD
    J[AnalisePythonService.java] -->|gera CSV temporário| A[cti_insights.py]
    A --> L[limpeza.py]
    L --> N[analise.py]
    N --> I[insights.py]
    N --> G[graficos.py]
    I --> R[relatório JSON no stdout]
    G --> P[arquivos PNG]
    R --> J
    J -->|salva JSON| B[(PostgreSQL / analises_lote)]
```

Arquivos:

| Arquivo | Responsabilidade |
|---|---|
| `cti_insights.py` | argumentos, encadeamento do pipeline e JSON final |
| `limpeza.py` | leitura, aliases, textos, números e datas |
| `analise.py` | estatísticas, testes, agrupamentos e composição do resultado |
| `insights.py` | frases interpretativas baseadas nos dados |
| `graficos.py` | linha temporal, dispersão, histograma e boxplot |

Não existem `api.py`, `main.py` ou `banco.py` nesta versão. As funções equivalentes de entrada e persistência estão, respectivamente, em `cti_insights.py` e no back-end Java.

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

O Spring cria um CSV temporário e inicia:

```text
<PYTHON> <ANALYTICS_SCRIPT> <CSV_TEMPORARIO> --saida <ANALYTICS_OUTPUT>
```

O processo tem limite de 90 segundos. Se terminar com erro, exceder o tempo ou produzir JSON inválido, a API responde com erro padronizado. O CSV temporário é removido ao final.

## Deploy

No Railway, esta camada fica dentro da mesma imagem Docker do back-end. O `Dockerfile` instala `requirements.txt` em `/opt/cti-venv`, configura o executável e usa `/tmp/cti-relatorios` para os gráficos. Nenhuma credencial do banco é exposta ao processo Python.
