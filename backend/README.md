# Back-end — CTI Insights

API REST responsável por autenticação, autorização, validação definitiva dos clientes, persistência no PostgreSQL e orquestração da análise FastAPI.

- **Produção:** [https://ctirun-backend-java.azurewebsites.net](https://ctirun-backend-java.azurewebsites.net)
- **Health check:** [GET /api/health](https://ctirun-backend-java.azurewebsites.net/api/health)
- **Local:** `http://localhost:8080`

## Stack real

| Tecnologia | Versão/uso |
|---|---|
| Java | 21 |
| Spring Boot | 4.1.1 |
| Spring Web MVC | controllers REST e `RestClient` |
| Spring Security | API stateless e filtro JWT |
| Spring Data JPA / Hibernate | mapeamento e persistência |
| Bean Validation | infraestrutura de validação HTTP |
| JJWT | 0.11.5, assinatura HS256 |
| PostgreSQL JDBC | conexão com PostgreSQL Azure |
| Lombok | redução de código em entidades auxiliares |
| Maven Wrapper | build reproduzível |

O enunciado cita Spring Boot 3.5 como referência. O `pom.xml` final usa **4.1.1**; esta documentação segue o código executado e publicado.

## Responsabilidades e regra de ouro

> **Never trust the client:** a validação feita no Vue melhora a experiência, mas nunca é suficiente para proteger os dados.

`ClienteService.importar()` repete no servidor as regras essenciais:

- código CTI obrigatório e único;
- segmento obrigatório;
- nível restrito a `A`, `B` ou `C`;
- faturamento finito e maior ou igual a zero;
- ao menos um serviço contratado;
- ausência de código repetido no lote e no banco.

A importação usa `@Transactional`: se uma regra falhar, o lote não é parcialmente gravado.

O back-end também:

- cadastra usuários com senha BCrypt;
- autentica e gera JWT;
- protege todas as rotas, exceto cadastro, login e health check;
- renova o JWT em respostas autenticadas pelo cabeçalho `X-Refreshed-Token`;
- controla CORS por configuração;
- chama o FastAPI em `POST /etl` com `X-ETL-Key`;
- grava o JSON retornado pelo Python.

## Persistência adotada

Os modelos de referência da atividade sugerem que o Java grave apenas `Usuario` e que o Python grave os dados analíticos. **Não é a arquitetura implementada neste repositório.**

Na versão final:

| Tabela | Escrita pelo fluxo atual | Conteúdo |
|---|:---:|---|
| `users` | Java | nome, e-mail e hash BCrypt |
| `clientes` | Java | clientes validados da planilha |
| `analises_lote` | Java | data e relatório JSON devolvido pelo FastAPI |

O FastAPI não recebe credenciais do banco e não persiste dados. Isso reduz o compartilhamento de segredos: somente o Java acessa o PostgreSQL.

As entidades `consultores`, `contratos`, `servicos`, `insights` e `telemetrias` também estão mapeadas e podem gerar tabelas pelo Hibernate, mas não possuem endpoints próprios no fluxo entregue.

## Arquitetura de pacotes

```text
backend/src/main/java/com/example/cti/
├── config/
│   ├── SecurityConfig.java       segurança, CORS e BCrypt
│   └── ApiExceptionHandler.java  erros JSON centralizados
├── controller/
│   ├── AuthController.java
│   ├── ClienteController.java
│   ├── AnaliseController.java
│   └── HealthController.java
├── dto/
│   ├── AuthenticationDTO.java
│   └── LoginResponseDTO.java
├── model/                        entidades JPA
├── repository/                   interfaces Spring Data
├── security/
│   ├── SecurityFilter.java
│   └── TokenService.java
├── service/
│   ├── AuthorizationService.java
│   ├── ClienteService.java
│   └── AnalisePythonService.java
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
    S --> C
    C --> R
```

### Padrões usados

- **injeção por construtor:** controllers e services recebem dependências explicitamente;
- **DTOs imutáveis:** `AuthenticationDTO` e `LoginResponseDTO` são `record`;
- **camadas:** controller recebe HTTP, service aplica regras, repository acessa dados;
- **tratamento centralizado:** `ApiExceptionHandler` padroniza `ResponseStatusException`, validação e `IllegalStateException`;
- **contrato interno explícito:** `AnalisePythonService` usa records privados `ClienteEtl` e `ConsultorEtl`, sem serializar entidades JPA completas.

## Mapa de classes

| Área | Classe | Papel |
|---|---|---|
| Configuração | `SecurityConfig` | sessão stateless, rotas públicas, CORS, BCrypt e filtro JWT |
| Erros | `ApiExceptionHandler` | resposta `{timestamp, status, message}` |
| Segurança | `SecurityFilter` | lê Bearer token, autentica e renova JWT |
| Segurança | `TokenService` | gera e valida JWT HS256 |
| Segurança | `AuthorizationService` | carrega usuário por e-mail para o Spring Security |
| Autenticação | `AuthController` | cadastro, login e usuário atual |
| Clientes | `ClienteController` | CRUD e importação em lote |
| Clientes | `ClienteService` | validação transacional e persistência |
| Análise | `AnaliseController` | executa e consulta a última análise |
| Análise | `AnalisePythonService` | contrato HTTP com FastAPI e gravação do JSON |
| Infraestrutura | `HealthController` | disponibilidade pública |

## Segurança HTTP

Rotas públicas:

- `POST /auth/register`;
- `POST /auth/login`;
- `GET /api/health`;
- preflight `OPTIONS /**`.

Todas as demais exigem:

```http
Authorization: Bearer <token>
```

O token contém o e-mail como `subject`, é assinado com HS256 e expira conforme `TOKEN_EXPIRATION_MS` (padrão: `604800000`, sete dias).

CORS aceita somente as origens configuradas e os métodos `GET`, `POST`, `PUT`, `DELETE` e `OPTIONS`. O cabeçalho `X-Refreshed-Token` é exposto ao navegador.

## Endpoints

### Públicos

| Método | Rota | Sucesso | Função |
|---|---|---:|---|
| `GET` | `/api/health` | 200 | disponibilidade do Java |
| `POST` | `/auth/register` | 201 | cria conta com senha em hash |
| `POST` | `/auth/login` | 200 | autentica e retorna JWT |

### Autenticados

| Método | Rota | Sucesso | Função |
|---|---|---:|---|
| `GET` | `/auth/me` | 200 | retorna `id`, `name` e `email` do usuário atual |
| `GET` | `/api/clientes` | 200 | lista clientes |
| `GET` | `/api/clientes/{id}` | 200 | consulta um cliente |
| `POST` | `/api/clientes` | 201 | cria um cliente individual |
| `POST` | `/api/clientes/importar` | 200 | valida e grava um lote |
| `PUT` | `/api/clientes/{id}` | 200 | substitui dados de um cliente |
| `DELETE` | `/api/clientes/{id}` | 204 | remove cliente |
| `POST` | `/api/analise` | 200 | chama FastAPI e grava o relatório |
| `GET` | `/api/analise/ultima` | 200 | devolve o JSON mais recente ou `null` |

### Autenticação

Cadastro:

```http
POST /auth/register
Content-Type: application/json

{
  "name": "Usuário Teste",
  "email": "teste@example.com",
  "password": "senha-de-teste"
}
```

Respostas relevantes: `201` criado, `400` campos vazios, `409` e-mail já cadastrado.

Login:

```http
POST /auth/login
Content-Type: application/json

{
  "email": "teste@example.com",
  "password": "senha-de-teste"
}
```

Resposta `200`:

```json
{ "token": "<jwt>" }
```

Credenciais incorretas retornam `401`.

### Importação

```http
POST /api/clientes/importar
Authorization: Bearer <token>
Content-Type: application/json

[
  {
    "codigoCTI": "CTI-001",
    "nome": "Cliente Exemplo",
    "segmento": "Tecnologia",
    "nivel": "A",
    "faixaFaturamento": 150000,
    "servicosContratados": "Internet; Backup"
  }
]
```

Código duplicado retorna `409`; demais regras de negócio inválidas retornam `400`.

### Integração Java → FastAPI

`POST /api/analise` recebe a mesma lista de clientes e `AnalisePythonService` a transforma no contrato interno:

```json
{
  "codigoCTI": "CTI-001",
  "nome": "Cliente Exemplo",
  "segmento": "Tecnologia",
  "nivel": "A",
  "faixaFaturamento": 150000,
  "servicosContratados": "Internet; Backup",
  "consultor": null
}
```

O Java envia esse lote para `ETL_URL` com `X-ETL-Key`. Resposta vazia, JSON inválido, HTTP de erro ou indisponibilidade do Python vira `500` com mensagem padronizada.

## Entidades e tabelas

| Entidade | Tabela | Campos principais |
|---|---|---|
| `User` | `users` | `id`, `name`, `email`, `password` |
| `Cliente` | `clientes` | `codigoCTI` único, nome, segmento, nível, faturamento e serviços |
| `AnaliseLote` | `analises_lote` | `geradoEm`, `resultado` em `TEXT` |
| `Consultor` | `consultores` | nome, matrícula e clientes |
| `Servico` | `servicos` | nome, categoria e contratos |
| `Contrato` | `contratos` | cliente, serviço e data |
| `Insight` | `insights` | tipo, descrição e cliente |
| `Telemetria` | `telemetrias` | evento, data/hora e mensagem |

`spring.jpa.hibernate.ddl-auto=update` mantém o esquema no contexto acadêmico. Em evolução de produção, prefira migrações versionadas com Flyway ou Liquibase.

## Configuração

### Arquivo local

Crie `backend/application-local.properties`:

```properties
spring.datasource.url=jdbc:postgresql://HOST:5432/BANCO?sslmode=require
spring.datasource.username=USUARIO
spring.datasource.password=SENHA
api.security.token.secret=CHAVE_JWT_COM_PELO_MENOS_32_CARACTERES
app.cors.allowed-origins=http://localhost:5173
cti.analytics.url=http://localhost:8000/etl
cti.analytics.key=CHAVE_ETL_LOCAL
```

O arquivo é ignorado pelo Git e nunca deve ser enviado ao repositório.

### Variáveis de ambiente

| Variável | Padrão local | Uso |
|---|---|---|
| `PORT` | `8080` | porta HTTP |
| `DATABASE_URL` ou `DB_URL` | `jdbc:postgresql://localhost:5432/cti` | JDBC |
| `DB_USERNAME` ou `DB_USER` | `postgres` | usuário do banco |
| `DB_PASSWORD` | `postgres` | senha do banco |
| `TOKEN_SECRET` ou `JWT_SECRET` | valor somente de desenvolvimento | assinatura JWT |
| `TOKEN_EXPIRATION_MS` | `604800000` | validade do JWT |
| `CORS_ALLOWED_ORIGINS` ou `CORS_ORIGINS` | `http://localhost:5173` | origens, separadas por vírgula |
| `ETL_URL` | `http://localhost:8000/etl` | endpoint do FastAPI |
| `ETL_KEY` | `cti-local-dev-key` | chave igual a `ETL_API_KEY` |

Em produção, não use os valores padrão de senha ou chaves.

## Execução e build

Com PostgreSQL e FastAPI disponíveis:

```powershell
cd backend
.\mvnw.cmd spring-boot:run
```

Build executável:

```powershell
.\mvnw.cmd clean package
java -jar target\cti-0.0.1-SNAPSHOT.jar
```

Testes:

```powershell
.\mvnw.cmd test
```

Testes existentes:

| Teste | Cobertura |
|---|---|
| `CtiApplicationTests` | inicialização do contexto Spring e conexão configurada |
| `AnalisePythonServiceTests` | chave ETL, contrato JSON, resposta FastAPI e persistência do relatório |

## Deploy no Azure App Service

Configuração entregue:

- Web App Linux;
- Java 21 / Java SE;
- plano F1;
- nome `ctirun-backend-java`;
- publicação do JAR com OneDeploy.

Build e publicação manual:

```powershell
.\mvnw.cmd clean package -DskipTests

az webapp deploy `
  --resource-group ctirun `
  --name ctirun-backend-java `
  --src-path target\cti-0.0.1-SNAPSHOT.jar `
  --type jar
```

Variáveis mínimas na Azure: `DB_URL`, `DB_USER`, `DB_PASSWORD`, `JWT_SECRET`, `ETL_URL`, `ETL_KEY` e `CORS_ORIGINS`.

Após publicar:

```powershell
Invoke-RestMethod https://ctirun-backend-java.azurewebsites.net/api/health
```

## Manutenção

- adicione novas regras transacionais em services, não em controllers;
- use DTOs para novos contratos externos, evitando expor entidades JPA;
- mantenha `ClienteEtl` alinhado aos aliases Pydantic de `analytics-python/api.py`;
- alterações de origem da Vercel exigem atualização de `CORS_ORIGINS` e reinício do Web App;
- nunca registre `Authorization`, senha, JWT secret ou ETL key em logs;
- preserve o tratamento de erros centralizado para manter respostas consistentes.
