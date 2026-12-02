import axios from 'axios'

// Configuração base do Axios apontando para o backend Spring Boot
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8080',
  headers: {
    'Content-Type': 'application/json'
  }
})

// Interceptor de Requisição: injeta o token JWT automaticamente se ele existir
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('cti_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Interceptor de Resposta: se o token expirou ou é inválido, desloga e volta ao login
api.interceptors.response.use(
  (response) => {
    const refreshedToken = response.headers?.['x-refreshed-token']
    if (refreshedToken) localStorage.setItem('cti_token', refreshedToken)
    return response
  },
  (error) => {
    const status = error.response?.status
    const url = error.config?.url || ''
    const eLogin = url.includes('/auth/login')
    const tokenAtual = localStorage.getItem('cti_token') || ''
    const requestHeaders = error.config?.headers
    const authorization = String(
      requestHeaders?.get?.('Authorization') || requestHeaders?.Authorization || requestHeaders?.authorization || ''
    )
    const tokenDaRequisicao = authorization.startsWith('Bearer ') ? authorization.slice(7) : ''

    // 401 no login = senha errada: deixa o LoginView mostrar o erro, sem redirecionar
    if (status === 401 && !eLogin && tokenAtual && tokenDaRequisicao === tokenAtual) {
      localStorage.removeItem('cti_token')
      localStorage.removeItem('cti_usuario')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default api
