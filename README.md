# CTI Insights — CTI RUN

Sistema web acadêmico para importar planilhas de clientes da CTI Provedor, validar os registros, persistir os dados corretos e apresentar indicadores que apoiam decisões comerciais.

Repositório: [github.com/arianetayna0-beep/cti-run](https://github.com/arianetayna0-beep/cti-run)

## Camadas do projeto

| Pasta | Responsabilidade | Documentação |
|---|---|---|
| `frontend-vue/` | Interface, autenticação, leitura do Excel, mensagens de validação, dashboard e relatórios | [README do front-end](frontend-vue/README.md) |
| `backend/` | API REST, segurança JWT, validação de servidor, persistência e orquestração da análise | [README do back-end](backend/README.md) |
| `analytics-python/` | Limpeza, estatística, testes, insights e geração de gráficos | [README da ciência de dados](analytics-python/README.md) |
| `planilhas-teste/` | Casos fictícios de sucesso e erro para testar a importação | arquivos `.xlsx`, `.xls` e arquivo inválido |

## Arquitetura real

O sistema possui três serviços separados. O navegador acessa somente o Spring Boot; o back-end valida e persiste os dados e chama a API FastAPI por HTTP para executar o pipeline analítico.

```mermaid
flowchart LR
    U[Usuário] -->|HTTPS| F[Vue 3 na Vercel]
    F -->|JSON + JWT| B[Spring Boot no Azure]
    B -->|JPA/JDBC| DB[(PostgreSQL no Azure)]
    B -->|POST /etl + X-ETL-Key| P[FastAPI no Azure]
    P -->|JSON com estatísticas| B
    B -->|clientes e análises| DB
    B -->|JSON| F
```

Fluxo de uma planilha válida:

1. O Vue aceita somente Excel, confere assinatura, tamanho, colunas e valores.
2. O front envia as linhas para `POST /api/clientes/importar` com o JWT.
3. O Spring repete as regras importantes e grava os clientes no PostgreSQL.
4. O front solicita `POST /api/analise`.
5. O Spring chama `POST /etl` na API FastAPI usando uma chave interna.
6. O FastAPI aplica limpeza, estatística e insights; o Spring armazena o JSON retornado.
7. O navegador abre diretamente `/relatorios`.

## Tecnologias

| Camada | Tecnologias usadas no código |
|---|---|
| Front-end | Vue 3, Composition API, Vite 5, Pinia, Vue Router, Axios, Tailwind CSS 4, Chart.js e SheetJS |
| Back-end | Java 21, Spring Boot 4.1.1, Spring MVC, Security, Data JPA/Hibernate, Bean Validation, JJWT e PostgreSQL JDBC |
| Ciência de dados | Python 3, FastAPI, Uvicorn, Pydantic, pandas, NumPy, SciPy, Matplotlib, OpenPyXL e xlrd |
| Banco | PostgreSQL hospedado no Azure |
| Produção proposta | Vercel para o front-end e dois Azure Web Apps para Java e Python |

## URLs

| Recurso | Local | Produção |
|---|---|---|
| Front-end | `http://localhost:5173` | preencher após publicar na Vercel |
| API Java | `http://localhost:8080` | preencher após publicar no Azure |
| API Python | `http://localhost:8000` | preencher após publicar no Azure |
| Health Java | `http://localhost:8080/api/health` | `<URL_JAVA>/api/health` |
| Health Python | `http://localhost:8000/saude` | `<URL_PYTHON>/saude` |
| Swagger Python | `http://localhost:8000/docs` | `<URL_PYTHON>/docs` |
| ReDoc Python | `http://localhost:8000/redoc` | `<URL_PYTHON>/redoc` |
| Banco | configurado por variáveis | PostgreSQL no Azure |

O FastAPI é chamado apenas pelo Java. O endpoint `/etl` exige `X-ETL-Key`; `/saude`, `/docs` e `/redoc` são públicos para verificação e documentação.

## Pré-requisitos locais

- Node.js 20 ou superior e npm.
- JDK 21 ou superior.
- Python 3.10 ou superior.
- PostgreSQL acessível localmente ou no Azure.

## Configuração

Crie `backend/application-local.properties` sem enviá-lo ao Git:

```properties
spring.datasource.url=jdbc:postgresql://SERVIDOR:5432/BANCO?sslmode=require
spring.datasource.username=USUARIO
spring.datasource.password=SENHA
api.security.token.secret=UMA_CHAVE_LONGA_E_ALEATORIA
app.cors.allowed-origins=http://localhost:5173
cti.analytics.url=http://localhost:8000/etl
cti.analytics.key=UMA_CHAVE_ETL_LOCAL
```

Para outra API no front, copie `frontend-vue/.env.example` para `frontend-vue/.env` e altere `VITE_API_URL`.

## Execução local

A ordem recomendada é banco, Python, back-end e front-end.

### 1. Preparar o Python

```powershell
cd analytics-python
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cd ..
```

Inicie o FastAPI no primeiro terminal:

```powershell
cd analytics-python
python -m uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

Teste `http://localhost:8000/saude` e abra `http://localhost:8000/docs`.

### 2. Iniciar o back-end

Em um novo terminal, na raiz:

```powershell
cd backend
.\mvnw.cmd spring-boot:run
```

Teste `http://localhost:8080/api/health`. A resposta esperada contém `"status":"ok"`.

### 3. Iniciar o front-end

Em outro terminal:

```powershell
cd frontend-vue
npm install
npm run dev
```

Acesse `http://localhost:5173`, cadastre um usuário e use uma planilha de `planilhas-teste/`.

## Variáveis de ambiente

| Variável | Serviço | Obrigatória em produção | Finalidade |
|---|---|---:|---|
| `DB_URL` ou `DATABASE_URL` | Java/Azure | sim | URL JDBC `jdbc:postgresql://...` |
| `DB_USER` ou `DB_USERNAME` | Java/Azure | sim | usuário do PostgreSQL |
| `DB_PASSWORD` | Java/Azure | sim | senha do PostgreSQL |
| `JWT_SECRET` ou `TOKEN_SECRET` | Java/Azure | sim | chave longa para assinar JWT |
| `CORS_ORIGINS` ou `CORS_ALLOWED_ORIGINS` | Java/Azure | sim | URL exata da Vercel, sem `/` final |
| `ETL_URL` | Java/Azure | sim | URL completa `<URL_PYTHON>/etl` |
| `ETL_KEY` | Java/Azure | sim | mesma chave definida em `ETL_API_KEY` |
| `ETL_API_KEY` | Python/Azure | sim | protege o endpoint `/etl` |
| `TOKEN_EXPIRATION_MS` | Java/Azure | não | padrão: `604800000` |
| `VITE_API_URL` | Vercel | sim | raiz da URL Java, sem `/api` |

## Deploy

### Azure: Python

1. Crie um Web App Linux Python 3.12 no plano gratuito F1.
2. Configure o comando `python -m uvicorn api:app --host 0.0.0.0 --port 8000`.
3. Na implantação, use `analytics-python/requirements.txt` e compacte o conteúdo de `analytics-python/`.
4. Cadastre `ETL_API_KEY` com uma chave longa e confirme `/saude`, `/docs` e `/redoc`.

### Azure: Java

1. Crie um Web App Linux Java 21, Java SE, no mesmo plano F1.
2. Gere e publique `backend/target/*.jar`.
3. Cadastre banco, JWT, CORS, `ETL_URL=<URL_PYTHON>/etl` e `ETL_KEY` igual à chave do Python.
4. Confirme `<URL_JAVA>/api/health`.

### Vercel: front-end

1. Importe o mesmo repositório na Vercel.
2. Defina **Root Directory** como `frontend-vue`.
3. Confirme framework Vite, build `npm run build` e saída `dist`.
4. Cadastre `VITE_API_URL` com a raiz do domínio Java, sem barra final e sem acrescentar `/api`.
5. Faça o deploy e copie a URL da Vercel.
6. Volte ao Web App Java e altere `CORS_ORIGINS` para a URL exata da Vercel.
7. Reinicie o Java e teste cadastro, login, upload e relatório.

## Testes de entrega

```powershell
# Front-end
npm --prefix frontend-vue run build

# Back-end
cd backend
.\mvnw.cmd test
cd ..

# Python isolado
python analytics-python/cti_insights.py planilhas-teste/01_sucesso_completo.xlsx --saida analytics-python/relatorio-teste

# API Python
cd analytics-python
python -m uvicorn api:app --host 127.0.0.1 --port 8000
```

| Arquivo | Resultado esperado |
|---|---|
| `01_sucesso_completo.xlsx` | importa, analisa e abre o relatório |
| `02_dados_faltando.xlsx` | mostra campos e linhas ausentes; não importa |
| `03_dados_inconsistentes.xlsx` | mostra nível, faturamento ou duplicidade inválidos |
| `04_colunas_incorretas.xlsx` | informa as colunas obrigatórias ausentes |
| `05_planilha_vazia.xlsx` | informa que a planilha está vazia |
| `06_formato_nao_permitido.csv` | rejeita o formato |
| `07_arquivo_renomeado.xlsx` | rejeita porque a assinatura não é de Excel |

## Segurança e manutenção

- Senhas de usuários são armazenadas com BCrypt.
- Rotas privadas exigem JWT e o token é enviado automaticamente pelo Axios.
- O front melhora a experiência, mas o servidor repete as validações críticas: nunca confie apenas no cliente.
- Credenciais ficam em variáveis de ambiente e arquivos locais ignorados pelo Git.
- Use somente dados fictícios ou autorizados.
