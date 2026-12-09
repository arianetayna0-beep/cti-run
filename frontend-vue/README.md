# Front-end — CTI Insights

SPA responsável pela autenticação, leitura e validação de planilhas Excel, importação dos clientes e apresentação de dashboards, gráficos e relatórios.

- **Produção:** [https://frontend-vue-opal.vercel.app](https://frontend-vue-opal.vercel.app)
- **Desenvolvimento:** `http://localhost:5173`
- **API consumida em produção:** [https://ctirun-backend-java.azurewebsites.net](https://ctirun-backend-java.azurewebsites.net)

## Stack

As versões abaixo são as faixas declaradas em `package.json`.

| Tecnologia | Versão | Uso |
|---|---:|---|
| Vue | `^3.5.42` | Composition API, `<script setup>` e componentes reativos |
| Vite | `^5.0.0` | servidor local e build de produção |
| Pinia | `^4.0.3` | estado global de autenticação e upload |
| Vue Router | `^4.6.4` | navegação e proteção de rotas |
| Axios | `^1.20.0` | cliente HTTP e interceptadores JWT |
| Tailwind CSS | `^4.3.3` | estilos utilitários via plugin do Vite |
| Chart.js | `^4.5.1` | gráficos do dashboard |
| Vue Chart.js | `^5.3.4` | integração Chart.js/Vue |
| SheetJS (`xlsx`) | `^0.18.5` | leitura e exportação de planilhas no navegador |

## Responsabilidades

- cadastro, login, logout e proteção das páginas autenticadas;
- persistência do JWT e do identificador do usuário no `localStorage`;
- sidebar expansível com usuário logado e botão de sair;
- seleção de `.xlsx` e `.xls` com limite de 10 MB;
- rejeição de CSV, PDF, texto e arquivos apenas renomeados como Excel;
- leitura da primeira aba da planilha pelo navegador;
- aliases de colunas, normalização de segmentos e conversão de faturamento;
- validação por linha com campo e mensagem em português;
- importação dos clientes pela API Java;
- solicitação da análise e redirecionamento para `/relatorios`;
- dashboards, gráficos, filtros, insights e exportação do relatório para Excel.

O front-end **não acessa o PostgreSQL nem o FastAPI**. Toda operação persistente passa pelo Spring Boot.

Validar no navegador melhora a usabilidade porque o usuário recebe feedback antes de enviar a planilha. Essa validação não é uma barreira de segurança: JavaScript pode ser alterado ou contornado. Por isso o Java repete as regras essenciais antes de gravar — **never trust the client**.

## Arquitetura

```mermaid
flowchart LR
    V[View / Component] --> S[Pinia Store]
    S --> H[Axios Service]
    H -->|JSON + Bearer JWT| A[API Spring Boot]
    A --> H
    S --> V
    R[Vue Router] -. guarda requiresAuth .-> S
    L[localStorage] <--> S
```

Princípios usados:

- **separação de responsabilidades:** views renderizam, stores controlam estado e fluxo, `api.js` transporta dados;
- **componentização:** header, sidebar, upload e layouts são reaproveitados;
- **estado centralizado:** sessão e dados importados ficam em stores Pinia;
- **proteção de rotas:** metadados do Router impedem acesso anônimo às telas internas;
- **feedback próximo da ação:** erros da planilha aparecem com linha, campo e motivo;
- **persistência controlada:** apenas token, usuário, dados recentes e última análise ficam no `localStorage`.

## Estrutura de `src/`

```text
src/
├── assets/                     imagens da interface
├── components/
│   ├── Header.vue              cabeçalho público
│   ├── Sidebar.vue             menu, usuário logado e logout
│   └── UploadPlanilha.vue      componente visual de seleção
├── layouts/
│   ├── AppLayout.vue           estrutura pública
│   └── AuthenticatedLayout.vue estrutura das páginas privadas
├── router/
│   └── index.js                rotas e guarda de autenticação
├── services/
│   └── api.js                  Axios, JWT e tratamento de 401
├── stores/
│   ├── authStore.js            login, cadastro, sessão e logout
│   ├── uploadStore.js          Excel, validação, importação e análise
│   └── spreadsheetStore.js     store auxiliar/legada de validação genérica
├── utils/
│   └── textNormalization.js    correção de encoding e segmentos canônicos
├── views/
│   ├── HomeView.vue
│   ├── LoginView.vue
│   ├── CadastroView.vue
│   ├── DashboardView.vue
│   ├── UploadView.vue
│   ├── RelatoriosView.vue
│   └── GraficosView.vue
├── App.vue
├── main.js
└── style.css
```

## Mapa por domínio

| Domínio | Arquivos principais | Responsabilidade |
|---|---|---|
| Sessão | `LoginView.vue`, `CadastroView.vue`, `authStore.js`, `api.js` | cadastro, login, JWT e logout |
| Navegação | `router/index.js`, `AuthenticatedLayout.vue`, `Sidebar.vue` | proteção de rotas e menu autenticado |
| Excel | `UploadView.vue`, `UploadPlanilha.vue`, `uploadStore.js` | leitura, validação e envio |
| Normalização | `textNormalization.js`, `uploadStore.js` | corrigir encoding e unificar segmentos |
| Dashboard | `DashboardView.vue`, `GraficosView.vue` | métricas e visualizações |
| Relatórios | `RelatoriosView.vue`, `uploadStore.js` | análise, filtros, tabela e exportação |

## Rotas da aplicação

| Rota | Acesso | Função |
|---|---|---|
| `/` | público | apresentação do sistema |
| `/login` | visitante | autenticação |
| `/cadastro` | visitante | criação imediata de conta |
| `/dashboard` | autenticado | visão geral dos dados |
| `/upload` | autenticado | seleção, validação e importação |
| `/relatorios` | autenticado | análise, insights e dados importados |
| `/graficos` | autenticado | gráficos e distribuições |

Rotas com `requiresAuth` redirecionam visitantes para `/login`. Rotas com `guestOnly` redirecionam usuários já logados para `/dashboard`.

## Estado Pinia

### `authStore.js`

| Item | Uso |
|---|---|
| `token` | JWT salvo como `cti_token` |
| `usuario` | e-mail exibido na sessão, salvo como `cti_usuario` |
| `logado` | indica se existe token |
| `login()` | chama `POST /auth/login` e salva a sessão |
| `register()` | chama `POST /auth/register` |
| `logout()` | remove dados da sessão local |

### `uploadStore.js`

Controla o arquivo selecionado, registros validados, erros, progresso e dados usados nas demais páginas. O fluxo de `processarArquivo()` é:

1. validar extensão e tamanho;
2. conferir a assinatura binária do Excel;
3. ler a primeira aba com SheetJS;
4. conferir colunas e valores;
5. interromper todo o envio se existir qualquer inconsistência;
6. chamar `POST /api/clientes/importar`;
7. chamar `POST /api/analise`;
8. salvar o resultado recente no navegador.

## Validação da planilha

### Arquivo

- extensões aceitas: `.xlsx` e `.xls`;
- tamanho máximo: 10 MB;
- `.xlsx` deve começar pela assinatura ZIP `PK`;
- `.xls` deve possuir a assinatura OLE correspondente;
- a planilha deve possuir ao menos uma aba e uma linha de dados.

### Colunas

| Campo enviado | Obrigatório | Aliases reconhecidos |
|---|:---:|---|
| `codigoCTI` | sim | `codigocti`, `codigocliente`, `clientecti`, `codigo`, `id` |
| `nome` | não | `nome`, `nomecliente`, `razaosocial`, `cliente` |
| `segmento` | sim | `segmento`, `ramo`, `setor`, `segmentoatuacao`, `categoria` |
| `nivel` | sim | `nivel`, `nivelcliente`, `classificacao` |
| `faixaFaturamento` | sim | `faturamentoanual`, `faturamento`, `faixafaturamento`, `faixafaturamentoanual` |
| `servicosContratados` | sim | `servicos`, `servicoscontratados`, `servicocontratado` |

Os nomes são comparados sem espaços, pontuação ou acentos.

### Regras por linha

- código CTI, segmento, nível, faturamento e serviços não podem ficar vazios;
- nível deve ser `A`, `B` ou `C`;
- faturamento deve ser numérico e maior ou igual a zero;
- códigos não podem se repetir na mesma planilha;
- serviços separados por `;` ou `,` são padronizados;
- segmentos conhecidos são unificados, inclusive textos antigos com acentuação corrompida.

Se houver qualquer erro, nenhuma linha daquele arquivo é enviada. A tela lista `row`, `field` e `message` para correção.

## Comunicação com a API

`services/api.js` cria uma única instância Axios:

- usa `VITE_API_URL` como URL base;
- adiciona `Authorization: Bearer <token>` automaticamente;
- salva um token renovado recebido em `X-Refreshed-Token`;
- não encerra a sessão em um `401` do próprio login;
- encerra a sessão quando uma requisição protegida usa o token atual e recebe `401`.

Rotas Java usadas pelo front:

| Método | Endpoint | Uso |
|---|---|---|
| `POST` | `/auth/register` | cadastro |
| `POST` | `/auth/login` | login |
| `GET` | `/api/clientes` | carregar clientes |
| `POST` | `/api/clientes/importar` | importar lote válido |
| `POST` | `/api/analise` | executar análise |
| `GET` | `/api/analise/ultima` | recuperar último relatório |

## Configuração

Crie `.env` a partir de `.env.example`:

```dotenv
VITE_API_URL=http://localhost:8080
```

O valor é a raiz do Java, sem `/api` e sem `/` final. Variáveis `VITE_*` são incorporadas ao bundle durante o build; depois de alterá-las na Vercel é necessário gerar um novo deploy.

## Instalação e execução

```powershell
cd frontend-vue
npm install
npm run dev
```

O Vite usa normalmente `http://localhost:5173`. Se essa porta estiver ocupada, ele escolhe outra; a nova origem também precisa estar liberada em `CORS_ORIGINS` no Java.

## Build

```powershell
npm run build
npm run preview
```

O build é criado em `dist/`. O aviso de chunk acima de 500 kB não bloqueia a compilação; uma melhoria futura é dividir views com `import()` dinâmico.

## Deploy na Vercel

| Configuração | Valor |
|---|---|
| Repositório | `arianetayna0-beep/cti-run` |
| Root Directory | `frontend-vue` |
| Framework | Vite |
| Build Command | `npm run build` |
| Output Directory | `dist` |
| Variável | `VITE_API_URL=https://ctirun-backend-java.azurewebsites.net` |

`vercel.json` reescreve as rotas para `index.html`, permitindo atualizar diretamente `/dashboard`, `/upload` ou `/relatorios` sem receber 404.

Depois do deploy, a URL `https://frontend-vue-opal.vercel.app` precisa estar em `CORS_ORIGINS` no App Service Java.

## Manutenção

- ao criar uma view protegida, adicione `meta: { requiresAuth: true }`;
- concentre novas chamadas HTTP em stores/services, não em componentes genéricos;
- mantenha aliases de Excel no front alinhados às validações do Java e à limpeza Python;
- nunca coloque senha, chave ETL ou segredo JWT em `VITE_*`: essas variáveis ficam públicas no bundle;
- teste com os sete arquivos de `../planilhas-teste/` antes de publicar.
