# CTI RUN — Insights de Clientes

Aplicação web para importar planilhas de clientes, validar os registros, armazenar os dados corretos e produzir relatórios e indicadores para a CTI Provedor.

## Funcionalidades

- Cadastro, login e rotas protegidas por JWT.
- Sessão renovada durante o uso da aplicação.
- Importação de planilhas Excel `.xlsx` e `.xls` com até 10 MB.
- Validação de colunas obrigatórias, campos ausentes, níveis, faturamento e códigos duplicados.
- Exibição da linha, campo e descrição de cada inconsistência.
- Persistência dos clientes validados no PostgreSQL.
- Análise estatística com Pandas e SciPy.
- Relatório com média, mediana, desvio padrão, agrupamentos, testes e insights.
- Dashboard com clientes, segmentos, níveis, serviços e faturamento.
- Exportação do relatório em Excel.

## Tecnologias

| Camada | Tecnologias |
|---|---|
| Front-end | Vue 3, Vite, Pinia, Axios, Tailwind CSS, Chart.js e SheetJS |
| Back-end | Java 17, Spring Boot, Spring Security, Spring Data JPA e JWT |
| Análise | Python, Pandas, SciPy, Matplotlib e OpenPyXL |
| Banco de dados | PostgreSQL |

## Fluxo dos dados

```text
Planilha Excel
      ↓
Vue valida o arquivo e os registros
      ↓
Spring Boot aplica as regras e grava no PostgreSQL
      ↓
Python calcula estatísticas e gera insights
      ↓
Relatórios, gráficos e dashboard
```

Quando a planilha apresenta qualquer inconsistência, a importação é interrompida e nenhum registro daquele arquivo é gravado.

## Estrutura

```text
Projeto-integrador/
├── frontend-vue/       Interface Vue
├── backend/            API Spring Boot
├── analytics-python/   Limpeza, estatística, insights e gráficos
└── planilhas-teste/    Arquivos fictícios para validar o fluxo de importação
```

## Configuração do ambiente

O projeto utiliza variáveis de ambiente para dados sensíveis e configurações específicas de cada instalação.

| Variável | Finalidade |
|---|---|
| `DATABASE_URL` | Endereço JDBC do PostgreSQL |
| `DB_USERNAME` | Usuário do banco |
| `DB_PASSWORD` | Senha do banco |
| `PYTHON` | Comando ou caminho do executável Python |
| `ANALYTICS_SCRIPT` | Caminho do arquivo principal de análise |
| `ANALYTICS_OUTPUT` | Pasta dos gráficos gerados |
| `TOKEN_EXPIRATION_MS` | Validade do token JWT em milissegundos |
| `TOKEN_SECRET` | Chave secreta longa e exclusiva usada para assinar os tokens |
| `CORS_ALLOWED_ORIGINS` | Endereços permitidos do frontend, separados por vírgula |
| `VITE_API_URL` | Endereço público da API usado pelo front-end |

Arquivos `.env` e `application-local.properties` são locais e estão excluídos do Git. Credenciais não devem ser incluídas em commits.

## Formato da planilha

Colunas obrigatórias reconhecidas:

| Coluna | Regra |
|---|---|
| `codigoCTI` | Obrigatório e único |
| `segmento` | Obrigatório |
| `nivel_cliente` | Deve ser A, B ou C |
| `faturamento_anual` | Número maior ou igual a zero |
| `servicos_contratados` | Pelo menos um serviço |

A coluna `nome` é opcional. Os serviços podem ser separados por vírgula ou ponto e vírgula.

## Principais rotas da API

| Método e rota | Responsabilidade |
|---|---|
| `POST /auth/register` | Cadastro de usuário |
| `POST /auth/login` | Autenticação e emissão do token |
| `GET /auth/me` | Dados do usuário autenticado |
| `GET /api/clientes` | Lista de clientes |
| `POST /api/clientes/importar` | Importação dos registros validados |
| `POST /api/analise` | Execução da análise Python |
| `GET /api/analise/ultima` | Última análise armazenada |

## Dados de teste

A pasta `planilhas-teste` contém somente dados fictícios. Ela inclui casos de sucesso, campos ausentes, inconsistências, colunas incorretas, planilha vazia e formato não permitido.

## Segurança

- Senhas armazenadas com BCrypt.
- Rotas privadas protegidas por JWT.
- Renovação do token em requisições autenticadas.
- Credenciais fornecidas por variáveis de ambiente.
- Validação no front-end e no back-end.

Este projeto foi desenvolvido para fins acadêmicos. Use somente dados fictícios ou devidamente autorizados.
