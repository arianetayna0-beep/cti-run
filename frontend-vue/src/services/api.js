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

export default api