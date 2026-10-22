import { defineStore } from 'pinia'
import api from '../services/api.js'

export const useAuthStore = defineStore('auth', {
  // STATE = dados que ficam guardados enquanto a aplicação está em uso.
  state: () => ({
    token: localStorage.getItem('cti_token') || '',
    usuario: localStorage.getItem('cti_usuario') || ''
  }),

  // GETTERS = valores calculados a partir do state.
  getters: {
    // só está logado se existe um token de verdade, vindo do backend
    logado: (state) => !!state.token,
    nomeExibicao: (state) => state.usuario || 'Usuário'
  },

  // ACTIONS = ações que alteram o state.
  actions: {
    async login(usuarioOuObj, senha) {
      // Suporta tanto o envio de objeto quanto de parâmetros separados
      const email = typeof usuarioOuObj === 'object' ? usuarioOuObj.email : usuarioOuObj
      const password = typeof usuarioOuObj === 'object' ? usuarioOuObj.password : senha

      // Chama o Spring Boot. Se e-mail ou senha estiverem errados, o backend
      // responde 401, o axios lança erro e cai no catch do LoginView.
      const { data } = await api.post('/auth/login', { email, password })

      this.token = data.token
      this.usuario = email
      localStorage.setItem('cti_token', data.token)
      localStorage.setItem('cti_usuario', email)
    },

    logout() {
      this.token = ''
      this.usuario = ''

      localStorage.removeItem('cti_token')
      localStorage.removeItem('cti_usuario')
      localStorage.removeItem('cti_logado') // sobra do login antigo (simulado)
    }
  }
})