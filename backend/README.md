# Back-end — CTI Insights

API REST responsável por autenticação, autorização, validação definitiva dos dados, persistência no PostgreSQL e execução da análise Python.

## Stack real

- Java 21.
- Spring Boot 4.1.1.
- Spring Web MVC.
- Spring Security com sessão stateless.
- Spring Data JPA/Hibernate.
- Bean Validation.
- JJWT 0.11.5.
- Driver JDBC PostgreSQL.
- Maven Wrapper.

Os anexos da disciplina usam Spring Boot 3.5 como exemplo. Este projeto usa Spring Boot 4.1.1 e registra aqui as versões realmente declaradas em `pom.xml`.

URL local: `http://localhost:8080`

URL de produção no Azure: preencher depois do primeiro deploy.

Health check público: `/api/health`

## Regra de ouro

O servidor nunca confia somente no cliente. Mesmo que o Vue valide a planilha, `ClienteService` confere código, segmento, nível, faturamento, serviços e duplicidade antes de gravar. Rotas privadas exigem um JWT válido.

Nesta implementação, o Java grava:

- `users`: contas e hashes BCrypt.
- `clientes`: linhas validadas da planilha.
- `analises_lote`: JSON das análises produzidas pelo Python.

O Java chama o FastAPI em `POST /etl`, autenticando com `X-ETL-Key`. O Python não recebe credenciais do PostgreSQL; ele processa o lote em memória e devolve o relatório em JSON.

## Arquitetura

```text
backend/src/main/java/com/example/cti/
├── config/       segurança, CORS e tratamento de erros
├── controller/   endpoints HTTP
├── dto/          contratos de entrada e saída de autenticação
├── model/        entidades JPA
├── repository/   interfaces Spring Data
├── security/     filtro e serviço JWT
├── service/      regras de negócio e integração Python
└── CtiApplication.java
```

```mermaid
flowchart LR
    R[Requisição HTTP] --> F[SecurityFilter]
    F --> C[Controller]
    C --> S[Service]
    S --> J[Repository JPA]
    J --> DB[(PostgreSQL)]
    S -->|POST /etl + X-ETL-Key| P[FastAPI]
    P -->|relatório JSON| S
    C --> E[Resposta JSON]
```

Dependências são fornecidas por injeção via construtor. Os DTOs de autenticação são `record`, reduzindo código repetitivo e tornando o contrato imutável. `ApiExceptionHandler` centraliza respostas de validação, regras HTTP e falhas da análise.

## Mapa de classes

| Área | Classes | Papel |
|---|---|---|
| Configuração | `SecurityConfig`, `ApiExceptionHandler` | autorização, CORS e erros JSON |
| Segurança | `SecurityFilter`, `TokenService`, `AuthorizationService` | validação, renovação e usuários do Spring Security |
| Controllers | `AuthController`, `ClienteController`, `AnaliseController`, `HealthController` | interface HTTP |
| Serviços | `ClienteService`, `AnalisePythonService` | validação, persistência e análise |
| DTOs | `AuthenticationDTO`, `LoginResponseDTO` | entrada de credenciais e saída do token |
| Entidades principais | `User`, `Cliente`, `AnaliseLote` | tabelas usadas pelo fluxo atual |
| Entidades de domínio | `Consultor`, `Contrato`, `Insight`, `Servico`, `Telemetria` | modelo ampliado do domínio CTI |
| Repositórios | interfaces em `repository/` | acesso tipado ao PostgreSQL |

## Endpoints

### Públicos

| Método | Rota | Sucesso | Função |
|---|---|---:|---|
| `GET` | `/api/health` | 200 | disponibilidade do serviço |
| `POST` | `/auth/register` | 201 | cria usuário com senha em hash |
| `POST` | `/auth/login` | 200 | autentica e emite JWT |

### Protegidos por `Authorization: Bearer <token>`

| Método | Rota | Função |
|---|---|---|
| `GET` | `/auth/me` | dados do usuário atual |
| `GET` | `/api/clientes` | lista clientes |
| `GET` | `/api/clientes/{id}` | busca cliente |
| `POST` | `/api/clientes` | cria cliente |
| `POST` | `/api/clientes/importar` | valida e grava um lote |
| `PUT` | `/api/clientes/{id}` | atualiza cliente |
| `DELETE` | `/api/clientes/{id}` | remove cliente |
| `POST` | `/api/analise` | executa o pipeline Python e salva o resultado |
| `GET` | `/api/analise/ultima` | retorna a análise mais recente |

Exemplo de login:

```http
POST /auth/login
Content-Type: application/json

{"email":"teste@cti.com","password":"senha-de-teste"}
```

## Persistência

O Hibernate usa `spring.jpa.hibernate.ddl-auto=update`, portanto cria ou atualiza as tabelas no início. Para um ambiente acadêmico isso simplifica o deploy. Em produção de longo prazo, a evolução do esquema deve migrar para Flyway ou Liquibase.

## Configuração local

Crie `backend/application-local.properties`:

```properties
spring.datasource.url=jdbc:postgresql://HOST:5432/BANCO?sslmode=require
spring.datasource.username=USUARIO
spring.datasource.password=SENHA
api.security.token.secret=CHAVE_LONGA_E_ALEATORIA
app.cors.allowed-origins=http://localhost:5173
cti.analytics.url=http://localhost:8000/etl
cti.analytics.key=CHAVE_ETL_LOCAL
```

Esse arquivo está no `.gitignore` e não deve ser commitado.

## Variáveis

| Variável | Padrão local | Uso |
|---|---|---|
| `PORT` | `8080` | porta HTTP |
| `DATABASE_URL` ou `DB_URL` | PostgreSQL local | URL JDBC |
| `DB_USERNAME` ou `DB_USER` | `postgres` | usuário do banco |
| `DB_PASSWORD` | `postgres` | senha do banco |
| `TOKEN_SECRET` ou `JWT_SECRET` | valor apenas de desenvolvimento | assinatura do JWT |
| `TOKEN_EXPIRATION_MS` | `604800000` | validade do token |
| `CORS_ALLOWED_ORIGINS` ou `CORS_ORIGINS` | `http://localhost:5173` | origens separadas por vírgula |
| `ETL_URL` | `http://localhost:8000/etl` | endpoint privado do FastAPI |
| `ETL_KEY` | `cti-local-dev-key` | chave igual a `ETL_API_KEY` do Python |

Em produção, `TOKEN_SECRET` e as credenciais do banco são obrigatórios e não podem usar os padrões locais.

## Execução e testes

Na pasta `backend`:

```powershell
.\mvnw.cmd spring-boot:run
```

Build e testes:

```powershell
.\mvnw.cmd test
.\mvnw.cmd clean package
```

Para que `/api/analise` funcione localmente, inicie antes o FastAPI na porta 8000 e use a mesma chave em `ETL_KEY` e `ETL_API_KEY`.

## Deploy no Azure Web App

Publique esta camada em um Web App Linux com Java 21 e Java SE. O workflow de implantação deve executar Maven dentro de `backend/` e publicar `backend/target/*.jar`.

Após o deploy:

```powershell
Invoke-RestMethod https://SEU-JAVA.azurewebsites.net/api/health
```

Cadastre `DB_URL`, `DB_USER`, `DB_PASSWORD`, `JWT_SECRET`, `ETL_URL`, `ETL_KEY` e `CORS_ORIGINS` no Azure. Depois de publicar o front, ajuste `CORS_ORIGINS` para a URL da Vercel e reinicie o app.
