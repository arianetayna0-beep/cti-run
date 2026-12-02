# Front-end — CTI Insights

Interface responsável pela autenticação, importação de planilhas Excel, apresentação de inconsistências, dashboards, gráficos e relatórios.

## Stack

- Vue 3 com Composition API e componentes `.vue`.
- Vite 5 para desenvolvimento e build.
- Pinia para estado centralizado.
- Vue Router para navegação e proteção de rotas.
- Axios para comunicação HTTP.
- Tailwind CSS 4 para estilos utilitários.
- Chart.js e Vue Chart.js para gráficos.
- SheetJS (`xlsx`) para ler a planilha no navegador.

URL local: `http://localhost:5173`

URL de produção na Vercel: preencher depois do primeiro deploy.

## Responsabilidades

- Cadastro, login, logout e identificação do usuário na sidebar.
- Persistência do JWT no `localStorage` e envio automático no cabeçalho `Authorization`.
- Rotas protegidas sem solicitar novo login durante uma sessão válida.
- Aceitação de arquivos `.xlsx` e `.xls` de até 10 MB.
- Conferência da extensão e da assinatura binária do arquivo.
- Validação de colunas, campos obrigatórios, níveis A/B/C, faturamento e duplicidades.
- Envio das linhas válidas à API.
- Solicitação da análise e navegação direta para `/relatorios` após sucesso.
- Exibição de dashboard, relatório e gráficos.

O front-end nunca acessa o PostgreSQL. Toda leitura ou gravação passa pela API Spring Boot. Validar no navegador fornece retorno rápido e evita uploads inúteis, mas não substitui a validação do servidor, pois o cliente pode ser alterado ou contornado.

## Arquitetura

```mermaid
flowchart LR
    V[View / Component] --> S[Pinia Store]
    S --> H[Service Axios]
    H -->|JSON + JWT| A[API Spring Boot]
    A --> H
    S --> V
```

Princípios aplicados:

- Separação de responsabilidades entre tela, estado, transporte HTTP e API.
- Componentização dos elementos compartilhados, como header, sidebar e upload.
- Estado centralizado para autenticação, planilha e importação.
- Rotas protegidas por metadados e guarda global.
- Tratamento de erro próximo da ação que o usuário executou.

## Estrutura de `src`

```text
src/
├── assets/                 imagens da interface
├── components/
│   ├── Header.vue          cabeçalho
│   ├── Sidebar.vue         menu expansível, usuário e sair
│   └── UploadPlanilha.vue  seleção e validação visual do arquivo
├── layouts/
│   ├── AppLayout.vue
│   └── AuthenticatedLayout.vue
├── router/index.js         rotas e guarda de autenticação
├── services/api.js         instância Axios e interceptadores JWT
├── stores/
│   ├── authStore.js        login, cadastro, sessão e logout
│   ├── spreadsheetStore.js apoio aos dados da planilha
│   └── uploadStore.js      leitura, validação, importação e análise
├── views/                  páginas da aplicação
├── App.vue
├── main.js
└── style.css
```

## Mapa por domínio

| Domínio | Arquivos principais |
|---|---|
| Autenticação | `LoginView.vue`, `CadastroView.vue`, `authStore.js`, `api.js` |
| Navegação | `router/index.js`, `AuthenticatedLayout.vue`, `Sidebar.vue` |
| Importação | `UploadView.vue`, `UploadPlanilha.vue`, `uploadStore.js` |
| Dashboard | `DashboardView.vue`, `spreadsheetStore.js`, `uploadStore.js` |
| Relatórios | `RelatoriosView.vue`, `GraficosView.vue`, `uploadStore.js` |

## Rotas

| Rota | Acesso | Função |
|---|---|---|
| `/` | público | apresentação |
| `/login` | visitante | autenticação |
| `/cadastro` | visitante | criação de conta |
| `/dashboard` | autenticado | indicadores gerais |
| `/upload` | autenticado | importação da planilha |
| `/relatorios` | autenticado | resultado completo da análise |
| `/graficos` | autenticado | visualizações dos dados |

## Validação do Excel

Colunas reconhecidas por aliases:

| Campo interno | Exemplos aceitos |
|---|---|
| código | `codigoCTI`, `codigo`, `id` |
| segmento | `segmento`, `ramo`, `setor` |
| nível | `nivel`, `classificacao` |
| faturamento | `faturamento_anual`, `faixa_faturamento` |
| serviços | `servicos`, `servicos_contratados` |

Uma planilha com qualquer inconsistência não é enviada. A interface informa a linha, o campo e o motivo. A coluna `nome` é opcional.

## Configuração e execução

```powershell
cd frontend-vue
npm install
npm run dev
```

Variável disponível em `.env`:

```dotenv
VITE_API_URL=http://localhost:8080
```

O valor deve ser a raiz da API, sem `/api` no final. O arquivo `.env.example` pode ser versionado, mas `.env` não deve conter credenciais nem ser enviado ao Git.

## Build e verificação

```powershell
npm run build
npm run preview
```

O build de produção é criado em `dist/`.

## Deploy na Vercel

1. Importe o repositório `cti-run`.
2. Use `frontend-vue` como **Root Directory**.
3. Use `npm run build` como comando de build e `dist` como saída.
4. Crie `VITE_API_URL` com a URL pública do Web App Java no Azure.
5. Publique. O `vercel.json` já redireciona rotas do Vue Router para `index.html`.
6. Cadastre a URL final da Vercel em `CORS_ORIGINS` no Web App Java.

## Manutenção da sessão

O interceptador de requisição lê `cti_token` e adiciona `Bearer <token>`. O interceptador de resposta salva um token renovado recebido em `X-Refreshed-Token`. Apenas um `401` de uma requisição autenticada com o token atual encerra a sessão; erros de senha no login são exibidos sem criar redirecionamento em ciclo.
