import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/authStore.js'

// Importação de todas as páginas
import HomeView from '../views/HomeView.vue'
import LoginView from '../views/LoginView.vue'
import CadastroView from '../views/CadastroView.vue' // <-- Importado aqui
import DashboardView from '../views/DashboardView.vue'
import UploadView from '../views/UploadView.vue'
import RelatoriosView from '../views/RelatoriosView.vue'
import GraficosView from '../views/GraficosView.vue'

const routes = [
  { path: '/', name: 'Home', component: HomeView },
  { path: '/login', name: 'Login', component: LoginView },
  { path: '/cadastro', name: 'Cadastro', component: CadastroView }, // <-- Rota adicionada aqui
  
  // Rotas protegidas que exigem login (meta: { requiresAuth: true })
  { 
    path: '/dashboard', 
    name: 'Dashboard', 
    component: DashboardView, 
    meta: { requiresAuth: true } 
  },
  { 
    path: '/upload', 
    name: 'Upload', 
    component: UploadView, 
    meta: { requiresAuth: true } 
  },
  { 
    path: '/relatorios', 
    name: 'Relatorios', 
    component: RelatoriosView, 
    meta: { requiresAuth: true } 
  },
  { 
    path: '/graficos', 
    name: 'Graficos', 
    component: GraficosView, 
    meta: { requiresAuth: true } 
  }
]

const router = createRouter({ 
  history: createWebHistory(), 
  routes 
})

// Guarda de navegação para bloquear utilizadores não autenticados
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()

  // Se a rota exige autenticação e o utilizador não está logado, manda para o login
  if (to.meta.requiresAuth && !authStore.logado) {
    next({ name: 'Login' })
  } else {
    next() // Segue normalmente
  }
})

export default router