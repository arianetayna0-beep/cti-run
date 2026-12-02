# Back-end — CTI Insights

API REST responsável por autenticação, autorização, validação definitiva dos dados, persistência no PostgreSQL e execução da análise Python.

## Stack real

- Java 17, executável também em JDK 21.
- Spring Boot 4.1.1.
- Spring Web MVC.
- Spring Security com sessão stateless.
- Spring Data JPA/Hibernate.
- Bean Validation.
- JJWT 0.11.5.
- Driver JDBC PostgreSQL.
- Maven Wrapper.

Os anexos da disciplina usam Java 21 e Spring Boot 3.5 como exemplo. Este README registra as versões realmente declaradas em `pom.xml`.

URL local: `http://localhost:8080`

URL de produção no Railway: preencher depois do primeiro deploy.

Health check público: `/api/health`

## Regra de ouro

O servidor nunca confia somente no cliente. Mesmo que o Vue valide a planilha, `ClienteService` confere código, segmento, nível, faturamento, serviços e duplicidade antes de gravar. Rotas privadas exigem um JWT válido.

Nesta implementação, o Java grava:

- `users`: contas e hashes BCrypt.
- `clientes`: linhas validadas da planilha.
- `analises_lote`: JSON das análises produzidas pelo Python.

Isso difere do exemplo anexado em que o Java gravaria apenas usuários e o Python acessaria o banco. Aqui o Python não recebe credenciais do PostgreSQL; ele recebe um CSV temporário do Java e devolve JSON pela saída padrão.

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
    S -->|ProcessBuilder| P[cti_insights.py]
    P -->|JSON| S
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
```

Esse arquivo está no `.gitignore` e não deve ser commitado.

## Variáveis

| Variável | Padrão local | Uso |
|---|---|---|
| `PORT` | `8080` | porta HTTP |
| `DATABASE_URL` | PostgreSQL local | URL JDBC |
| `DB_USERNAME` | `postgres` | usuário do banco |
| `DB_PASSWORD` | `postgres` | senha do banco |
| `TOKEN_SECRET` | valor apenas de desenvolvimento | assinatura do JWT |
| `TOKEN_EXPIRATION_MS` | `604800000` | validade do token |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173` | origens separadas por vírgula |
| `PYTHON` | `python` | comando do Python |
| `ANALYTICS_SCRIPT` | `analytics-python/cti_insights.py` | entrada do pipeline |
| `ANALYTICS_OUTPUT` | `analytics-python/relatorio-cti` | saída dos gráficos |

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

Para que `/api/analise` funcione localmente, instale antes `analytics-python/requirements.txt` e confirme que o comando definido em `PYTHON` encontra o interpretador correto.

## Deploy no Railway

O `Dockerfile` da raiz compila o JAR, instala o ambiente Python e copia os scripts para a mesma imagem. O Railway fornece `PORT`; as demais variáveis devem ser cadastradas no painel. O health check configurado em `railway.json` usa `/api/health`.

Após o deploy:

```powershell
Invoke-RestMethod https://SEU-DOMINIO.up.railway.app/api/health
```

Depois de publicar o front, ajuste `CORS_ALLOWED_ORIGINS` para a URL da Vercel e refaça o deploy.
