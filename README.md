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

Os documentos de referência da disciplina mostram o Python como uma API FastAPI separada. Nesta versão, o Spring executa o Python como um processo interno. Por isso, Java e Python são publicados juntos no Railway. Essa descrição corresponde ao código deste repositório.

```mermaid
flowchart LR
    U[Usuário] -->|HTTPS| F[Vue 3 na Vercel]
    F -->|JSON + JWT| B[Spring Boot no Railway]
    B -->|JPA/JDBC| DB[(PostgreSQL no Azure)]
    B -->|CSV temporário| P[Python no mesmo contêiner]
    P -->|JSON com estatísticas| B
    B -->|clientes e análises| DB
    B -->|JSON| F
```

Fluxo de uma planilha válida:

1. O Vue aceita somente Excel, confere assinatura, tamanho, colunas e valores.
2. O front envia as linhas para `POST /api/clientes/importar` com o JWT.
3. O Spring repete as regras importantes e grava os clientes no PostgreSQL.
4. O front solicita `POST /api/analise`.
5. O Spring cria um CSV temporário e chama `analytics-python/cti_insights.py`.
6. O Python devolve o relatório em JSON e o Spring armazena a análise.
7. O navegador abre diretamente `/relatorios`.

## Tecnologias

| Camada | Tecnologias usadas no código |
|---|---|
| Front-end | Vue 3, Composition API, Vite 5, Pinia, Vue Router, Axios, Tailwind CSS 4, Chart.js e SheetJS |
| Back-end | Java 17, Spring Boot 4.1.1, Spring MVC, Security, Data JPA/Hibernate, Bean Validation, JJWT e PostgreSQL JDBC |
| Ciência de dados | Python 3, pandas, NumPy, SciPy, Matplotlib, OpenPyXL e xlrd |
| Banco | PostgreSQL hospedado no Azure |
| Produção proposta | Vercel para o front-end e Railway para Java + Python |

## URLs

| Recurso | Local | Produção |
|---|---|---|
| Front-end | `http://localhost:5173` | preencher após publicar na Vercel |
| API | `http://localhost:8080` | preencher após publicar no Railway |
| Health check | `http://localhost:8080/api/health` | `<URL_RAILWAY>/api/health` |
| Banco | configurado por variáveis | PostgreSQL no Azure |

O Python desta versão não publica `/docs` ou `/redoc`, pois não é um serviço FastAPI. Sua interface é o script de linha de comando documentado no README da camada.

## Pré-requisitos locais

- Node.js 20 ou superior e npm.
- JDK 17 ou superior.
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
| `DATABASE_URL` | Railway | sim | URL JDBC `jdbc:postgresql://...` |
| `DB_USERNAME` | Railway | sim | usuário do PostgreSQL |
| `DB_PASSWORD` | Railway | sim | senha do PostgreSQL |
| `TOKEN_SECRET` | Railway | sim | chave longa para assinar JWT |
| `CORS_ALLOWED_ORIGINS` | Railway | sim | URL exata da Vercel, sem `/` final |
| `TOKEN_EXPIRATION_MS` | Railway | não | padrão: `604800000` |
| `PORT` | Railway | automática | porta fornecida pelo provedor |
| `PYTHON` | contêiner | definida no Dockerfile | executável Python |
| `ANALYTICS_SCRIPT` | contêiner | definida no Dockerfile | script principal |
| `ANALYTICS_OUTPUT` | contêiner | definida no Dockerfile | pasta temporária dos gráficos |
| `VITE_API_URL` | Vercel | sim | URL do Railway, sem `/api` |

## Deploy

### Railway: back-end e Python

1. No Railway, crie um projeto e escolha **Deploy from GitHub repo**.
2. Selecione `arianetayna0-beep/cti-run` e mantenha a raiz como diretório do serviço.
3. O Railway usará `Dockerfile` e `railway.json` automaticamente.
4. Cadastre `DATABASE_URL`, `DB_USERNAME`, `DB_PASSWORD` e `TOKEN_SECRET`.
5. No primeiro deploy, use temporariamente `CORS_ALLOWED_ORIGINS=http://localhost:5173`.
6. Gere um domínio público e confirme `<dominio>/api/health`.

### Vercel: front-end

1. Importe o mesmo repositório na Vercel.
2. Defina **Root Directory** como `frontend-vue`.
3. Confirme framework Vite, build `npm run build` e saída `dist`.
4. Cadastre `VITE_API_URL` com o domínio do Railway, sem barra final e sem acrescentar `/api`.
5. Faça o deploy e copie a URL da Vercel.
6. Volte ao Railway e altere `CORS_ALLOWED_ORIGINS` para a URL exata da Vercel.
7. Gere um novo deploy do Railway e teste cadastro, login, upload e relatório.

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
