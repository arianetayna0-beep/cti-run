# CTI Insights — CTI RUN

Aplicação web acadêmica para importar planilhas de clientes da CTI Provedor, validar os registros, persistir os dados corretos e transformar a base em indicadores, gráficos e insights comerciais.

[![Front-end](https://img.shields.io/badge/front--end-Vercel-000000?style=flat-square)](https://frontend-vue-opal.vercel.app)
[![Java](https://img.shields.io/badge/API%20Java-Azure-0078D4?style=flat-square)](https://ctirun-backend-java.azurewebsites.net/api/health)
[![FastAPI](https://img.shields.io/badge/FastAPI-Azure-009688?style=flat-square)](https://ctirun-analytics-python-dybgaehjb6a8dyds.chilecentral-01.azurewebsites.net/docs)

Repositório: [github.com/arianetayna0-beep/cti-run](https://github.com/arianetayna0-beep/cti-run)

## Produção

| Serviço | URL | Verificação |
|---|---|---|
| Aplicação Vue | [frontend-vue-opal.vercel.app](https://frontend-vue-opal.vercel.app) | abrir no navegador |
| API Java | [ctirun-backend-java.azurewebsites.net](https://ctirun-backend-java.azurewebsites.net) | [`GET /api/health`](https://ctirun-backend-java.azurewebsites.net/api/health) |
| API FastAPI | [ctirun-analytics-python…azurewebsites.net](https://ctirun-analytics-python-dybgaehjb6a8dyds.chilecentral-01.azurewebsites.net) | [`GET /saude`](https://ctirun-analytics-python-dybgaehjb6a8dyds.chilecentral-01.azurewebsites.net/saude) |
| Swagger Python | — | [`GET /docs`](https://ctirun-analytics-python-dybgaehjb6a8dyds.chilecentral-01.azurewebsites.net/docs) |
| ReDoc Python | — | [`GET /redoc`](https://ctirun-analytics-python-dybgaehjb6a8dyds.chilecentral-01.azurewebsites.net/redoc) |
| Banco | PostgreSQL Flexible Server no Azure | acesso restrito por credenciais e firewall |

## Camadas e pastas

| Pasta | Responsabilidade | Documentação |
|---|---|---|
| `frontend-vue/` | Interface, autenticação, Excel, validação imediata, dashboards e relatórios | [Front-end](frontend-vue/README.md) |
| `backend/` | API REST, JWT, validação definitiva, PostgreSQL e integração com o FastAPI | [Back-end](backend/README.md) |
| `analytics-python/` | API FastAPI, limpeza, estatística, insights e gráficos temporários | [Ciência de dados](analytics-python/README.md) |
| `planilhas-teste/` | Sete casos fictícios de sucesso e falha para validar a importação | [Casos de teste](#planilhas-de-teste) |

> A atividade usa `frontend/` como nome genérico. Neste repositório a pasta real é `frontend-vue/`.

## Arquitetura final

```mermaid
flowchart LR
    U[Usuário] -->|HTTPS| F[Vue 3<br/>Vercel]
    F -->|JSON + JWT| J[Java 21 / Spring Boot<br/>Azure App Service]
    J -->|JPA / JDBC| DB[(PostgreSQL<br/>Azure)]
    J -->|POST /etl<br/>X-ETL-Key| P[FastAPI / Python 3.12<br/>Azure App Service]
    P -->|JSON: medidas, grupos e insights| J
    J -->|clientes e análise| DB
    J -->|JSON| F
```

O navegador não acessa o banco nem o FastAPI diretamente. A API Java é a fronteira pública de negócio: autentica o usuário, repete as validações importantes, persiste os clientes e encaminha o lote ao Python. O FastAPI processa os dados em memória e devolve o resultado; o Java grava esse JSON em `analises_lote`.

### Fluxo de uma planilha

```mermaid
sequenceDiagram
    actor Usuario
    participant Vue as Vue / Vercel
    participant Java as Spring Boot / Azure
    participant Python as FastAPI / Azure
    participant DB as PostgreSQL / Azure

    Usuario->>Vue: seleciona .xlsx ou .xls
    Vue->>Vue: valida formato, assinatura, colunas e linhas
    alt há inconsistências
        Vue-->>Usuario: mostra linha, campo e motivo
    else planilha válida
        Vue->>Java: POST /api/clientes/importar + JWT
        Java->>Java: valida novamente
        Java->>DB: grava clientes
        Vue->>Java: POST /api/analise + JWT
        Java->>Python: POST /etl + X-ETL-Key
        Python->>Python: limpa, agrupa, calcula e gera insights
        Python-->>Java: relatório JSON
        Java->>DB: grava analises_lote
        Java-->>Vue: relatório JSON
        Vue-->>Usuario: abre /relatorios
    end
```

## Tecnologias realmente usadas

| Camada | Tecnologias |
|---|---|
| Front-end | Vue 3.5, Composition API, Vite 5, Pinia 4, Vue Router 4, Axios, Tailwind CSS 4, Chart.js 4, Vue Chart.js e SheetJS |
| Back-end | Java 21, Spring Boot 4.1.1, Spring Web MVC, Spring Security, Spring Data JPA/Hibernate, Bean Validation, JJWT 0.11.5, Lombok e PostgreSQL JDBC |
| Ciência de dados | Python 3.12 em produção, FastAPI, Uvicorn, Pydantic 2, pandas, NumPy, SciPy, Matplotlib, OpenPyXL, xlrd e python-dotenv |
| Banco | PostgreSQL Flexible Server no Azure |
| Hospedagem | Vercel para Vue; Azure App Service Linux F1 para Java e Python |

### Diferenças em relação aos modelos anexos

Os arquivos fornecidos pela disciplina são referências, não uma descrição automática deste código. A versão final deste repositório possui as seguintes decisões:

- usa **Spring Boot 4.1.1**, embora o enunciado cite 3.5;
- o **Java grava usuários, clientes e o JSON das análises**;
- o FastAPI **não acessa o PostgreSQL**, portanto não usa SQLAlchemy nem psycopg;
- não existem `main.py` ou `banco.py`; `api.py` recebe o lote e usa `limpeza.py`, `analise.py`, `insights.py` e `graficos.py`;
- não há aprovação administrativa de contas: cadastro válido já permite login;
- a produção está na **Azure e Vercel**, não em Render, Neon ou Railway.

Documentar essas diferenças é necessário para que os READMEs sejam reproduzíveis e consistentes com o código-fonte.

## Estrutura do repositório

```text
cti-run/
├── frontend-vue/          aplicação Vue e configuração da Vercel
│   └── src/               views, componentes, layouts, stores e serviços
├── backend/               API Spring Boot e Maven Wrapper
│   └── src/               código Java e testes
├── analytics-python/      FastAPI e pipeline analítico
├── planilhas-teste/       arquivos fictícios para testes funcionais
├── .gitignore
└── README.md
```

## Banco de dados

O Hibernate usa `spring.jpa.hibernate.ddl-auto=update`, criando ou ajustando as tabelas mapeadas quando o back-end inicia.

```mermaid
erDiagram
    USERS {
        bigint id PK
        varchar name
        varchar email
        varchar password
    }
    CLIENTES {
        bigint id PK
        varchar codigo_cti UK
        varchar nome
        varchar segmento
        varchar nivel
        double faixa_faturamento
        varchar servicos_contratados
        bigint consultor_id FK
    }
    CONSULTORES ||--o{ CLIENTES : atende
    ANALISES_LOTE {
        bigint id PK
        timestamp gerado_em
        text resultado
    }
```

O fluxo principal escreve em `users`, `clientes` e `analises_lote`. O modelo Java também contém entidades para `consultores`, `contratos`, `servicos`, `insights` e `telemetrias`; elas representam a expansão do domínio, mas não possuem controllers específicos no fluxo atual.

## Pré-requisitos locais

- Node.js 20 ou superior e npm;
- JDK 21;
- Maven 3.9+ ou o Maven Wrapper do repositório;
- Python 3.10+ (produção: Python 3.12);
- PostgreSQL local ou remoto acessível.

## Configuração local

### 1. Banco e Java

Crie `backend/application-local.properties`. O arquivo é ignorado pelo Git:

```properties
spring.datasource.url=jdbc:postgresql://HOST:5432/BANCO?sslmode=require
spring.datasource.username=USUARIO
spring.datasource.password=SENHA
api.security.token.secret=CHAVE_JWT_COM_PELO_MENOS_32_CARACTERES
app.cors.allowed-origins=http://localhost:5173
cti.analytics.url=http://localhost:8000/etl
cti.analytics.key=CHAVE_ETL_LOCAL
```

### 2. Python

Copie `analytics-python/.env.example` para `analytics-python/.env`:

```dotenv
ETL_API_KEY=CHAVE_ETL_LOCAL
```

`ETL_API_KEY` e `cti.analytics.key`/`ETL_KEY` precisam ser iguais.

### 3. Front-end

Copie `frontend-vue/.env.example` para `frontend-vue/.env`:

```dotenv
VITE_API_URL=http://localhost:8080
```

## Execução local

A ordem é: **PostgreSQL disponível → FastAPI → Spring Boot → Vue**.

### Terminal 1 — FastAPI

```powershell
cd analytics-python
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

Confirme `http://localhost:8000/saude` e `http://localhost:8000/docs`.

### Terminal 2 — Spring Boot

```powershell
cd backend
.\mvnw.cmd spring-boot:run
```

Confirme `http://localhost:8080/api/health`.

### Terminal 3 — Vue

```powershell
cd frontend-vue
npm install
npm run dev
```

Acesse `http://localhost:5173`.

## Variáveis de ambiente

| Variável | Serviço | Obrigatória em produção | Função |
|---|---|---:|---|
| `VITE_API_URL` | Vercel/Vue | sim | raiz da API Java, sem `/api` |
| `DB_URL` ou `DATABASE_URL` | Java | sim | URL JDBC do PostgreSQL |
| `DB_USER` ou `DB_USERNAME` | Java | sim | usuário do banco |
| `DB_PASSWORD` | Java | sim | senha do banco |
| `JWT_SECRET` ou `TOKEN_SECRET` | Java | sim | assinatura do JWT |
| `TOKEN_EXPIRATION_MS` | Java | não | duração do token; padrão 7 dias |
| `CORS_ORIGINS` ou `CORS_ALLOWED_ORIGINS` | Java | sim | origens permitidas, separadas por vírgula |
| `ETL_URL` | Java | sim | URL completa do endpoint Python `/etl` |
| `ETL_KEY` | Java | sim | chave enviada em `X-ETL-Key` |
| `ETL_API_KEY` | Python | sim | chave esperada pelo FastAPI |
| `PORT` | Java/Azure | automática | porta fornecida pelo ambiente |

Nunca versione `.env`, `application-local.properties`, senhas, chaves JWT ou chaves ETL.

## Testes e build

```powershell
# Front-end
npm.cmd --prefix frontend-vue run build

# Back-end (requer as configurações do banco usadas pelo contexto Spring)
cd backend
.\mvnw.cmd test
cd ..

# Pipeline Python isolado
python analytics-python\cti_insights.py planilhas-teste\01_sucesso_completo.xlsx --saida relatorio-teste
```

O teste `AnalisePythonServiceTests` sobe um servidor HTTP falso e confirma o cabeçalho `X-ETL-Key`, o contrato JSON e a persistência do resultado.

## Planilhas de teste

| Arquivo | Resultado esperado |
|---|---|
| `01_sucesso_completo.xlsx` | importa, analisa e abre `/relatorios` |
| `02_dados_faltando.xlsx` | informa campos obrigatórios ausentes |
| `03_dados_inconsistentes.xlsx` | informa níveis, valores ou duplicidades inválidos |
| `04_colunas_incorretas.xlsx` | informa colunas obrigatórias ausentes |
| `05_planilha_vazia.xlsx` | informa que não existem registros |
| `06_formato_nao_permitido.csv` | rejeita porque o site aceita somente Excel |
| `07_arquivo_renomeado.xlsx` | rejeita porque a assinatura binária não é de Excel |

Use apenas dados fictícios. Reimportar `01_sucesso_completo.xlsx` sem trocar os códigos gera conflito, pois `codigoCTI` é único no banco.

## Deploy resumido

1. FastAPI: Azure Web App Linux/Python 3.12, `analytics-python/`, startup `python -m uvicorn api:app --host 0.0.0.0 --port 8000`.
2. Java: Azure Web App Linux/Java SE 21, publicação do JAR gerado em `backend/target/`.
3. Vue: Vercel com Root Directory `frontend-vue`, build `npm run build` e saída `dist`.
4. Configure `ETL_KEY` = `ETL_API_KEY`, `ETL_URL=<URL_PYTHON>/etl`, `VITE_API_URL=<URL_JAVA>` e `CORS_ORIGINS=<URL_VERCEL>`.

Detalhes de deploy e manutenção estão nos READMEs de cada camada.

## Segurança e manutenção

- senhas de usuários são armazenadas com BCrypt;
- a API usa sessão stateless e JWT em `Authorization: Bearer <token>`;
- o servidor repete validações críticas: **never trust the client**;
- o FastAPI compara a chave interna com `secrets.compare_digest`;
- CORS aceita apenas as origens configuradas;
- o Axios encerra a sessão somente quando um token autenticado deixa de ser aceito;
- `ddl-auto=update` é adequado ao contexto acadêmico; uma evolução de produção deve usar Flyway ou Liquibase.

## Documentação por camada

- [Front-end Vue](frontend-vue/README.md)
- [Back-end Java](backend/README.md)
- [Ciência de dados / FastAPI](analytics-python/README.md)
