import { defineStore } from 'pinia'
import api from '../services/api.js'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('cti_token') || '',
    usuario: localStorage.getItem('cti_usuario') || ''
  }),
  getters: {
    logado: (state) => Boolean(state.token),
    nomeExibicao: (state) => state.usuario || 'Usuário'
  },
  actions: {
    async login(credentials, senha) {
      const email = typeof credentials === 'object' ? credentials.email : credentials
      const password = typeof credentials === 'object' ? credentials.password : senha
      const { data } = await api.post('/auth/login', { email, password })
      if (!data?.token) throw new Error('A API não retornou o token de acesso.')
      this.token = data.token
      this.usuario = email
      localStorage.setItem('cti_token', data.token)
      localStorage.setItem('cti_usuario', email)
      return data
    },
    async register(payload, email, password) {
      const credentials = typeof payload === 'object'
        ? { name: payload.name || '', email: payload.email, password: payload.password }
        : { email, password }
      return api.post('/auth/register', credentials)
    },
    logout() {
      this.token = ''
      this.usuario = ''
      localStorage.removeItem('cti_token')
      localStorage.removeItem('cti_usuario')
      localStorage.removeItem('cti_logado')
    }
  }
})
