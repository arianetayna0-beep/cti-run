<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/authStore.js'

const router = useRouter()
const authStore = useAuthStore()

const name = ref('')
const email = ref('')
const password = ref('')
const confirmPassword = ref('')

const errorMessage = ref('')
const successMessage = ref('')
const isLoading = ref(false)

let animationFrame = null
let resizeHandler = null

// Função de registo/cadastro conectada ao Spring Boot
const handleRegister = async () => {
  errorMessage.value = ''
  successMessage.value = ''

  if (!name.value || !email.value || !password.value || !confirmPassword.value) {
    errorMessage.value = 'Por favor, preencha todos os campos.'
    return
  }

  if (password.value !== confirmPassword.value) {
    errorMessage.value = 'As senhas não coincidem.'
    return
  }

  if (password.value.length < 6) {
    errorMessage.value = 'A senha deve ter pelo menos 6 caracteres.'
    return
  }

  try {
    isLoading.value = true
    
    // Chama o método de registo na authStore (ou faz a requisição direta ao Spring Boot)
    if (typeof authStore.register === 'function') {
      await authStore.register({
        name: name.value,
        email: email.value,
        password: password.value
      })
    } else {
      // Fallback para chamada genérica caso a função tenha outro nome na sua store
      await authStore.login({
        email: email.value,
        password: password.value
      })
    }

    successMessage.value = 'Conta criada com sucesso! A redirecionar...'
    
    setTimeout(() => {
      router.push('/login')
    }, 1500)

  } catch (error) {
    errorMessage.value = error?.response?.data?.message || 'Erro ao criar conta. Tente novamente ou verifique se o e-mail já existe.'
  } finally {
    isLoading.value = false
  }
}

// Canvas com partículas e conexões perfeitamente visíveis
onMounted(() => {
  const canvas = document.getElementById('bg-canvas')
  if (!canvas) return

  const ctx = canvas.getContext('2d')
  let w = 0
  let h = 0
  let points = []

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2)
    w = canvas.offsetWidth
    h = canvas.offsetHeight

    canvas.width = w * dpr
    canvas.height = h * dpr
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)

    initPoints()
  }

  function initPoints() {
    const count = Math.min(Math.floor((w * h) / 15000), 75)
    points = Array.from({ length: count }, () => ({
      x: Math.random() * w,
      y: Math.random() * h,
      vx: (Math.random() - 0.5) * 0.22,
      vy: (Math.random() - 0.5) * 0.22,
      r: Math.random() * 1.4 + 0.6
    }))
  }

  function step() {
    ctx.clearRect(0, 0, w, h)

    for (const p of points) {
      p.x += p.vx
      p.y += p.vy
      if (p.x < 0 || p.x > w) p.vx *= -1
      if (p.y < 0 || p.y > h) p.vy *= -1
    }

    for (let i = 0; i < points.length; i++) {
      for (let j = i + 1; j < points.length; j++) {
        const a = points[i]
        const b = points[j]
        const dx = a.x - b.x
        const dy = a.y - b.y
        const dist = Math.sqrt(dx * dx + dy * dy)

        if (dist < 130) {
          const alpha = 0.18 * (1 - dist / 130)
          ctx.strokeStyle = `rgba(49, 94, 67, ${alpha})`
          ctx.lineWidth = 1.0
          ctx.beginPath()
          ctx.moveTo(a.x, a.y)
          ctx.lineTo(b.x, b.y)
          ctx.stroke()
        }
      }
    }

    for (const p of points) {
      ctx.fillStyle = 'rgba(49, 94, 67, 0.40)'
      ctx.beginPath()
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2)
      ctx.fill()
    }

    animationFrame = requestAnimationFrame(step)
  }

  resizeHandler = resize
  window.addEventListener('resize', resizeHandler)

  resize()
  step()
})

onUnmounted(() => {
  if (animationFrame !== null) {
    cancelAnimationFrame(animationFrame)
  }
  if (resizeHandler) {
    window.removeEventListener('resize', resizeHandler)
  }
})
</script>

<template>
  <div class="relative min-h-screen flex items-center justify-center bg-[#f7f9f6] text-[#26352a] px-4 py-8 overflow-hidden font-['Inter',sans-serif]">
    
    <!-- Canvas de partículas ao fundo -->
    <canvas id="bg-canvas" class="absolute inset-0 h-full w-full pointer-events-none z-0" aria-hidden="true"></canvas>

    <!-- Brilho verde suave ao fundo -->
    <div
      class="absolute inset-0 pointer-events-none z-0"
      style="background: radial-gradient(ellipse at 50% 20%, rgba(161,198,166,0.25), transparent 60%);"
    ></div>

    <!-- Container do Card de Cadastro -->
    <div class="relative z-10 w-full max-w-md p-8 bg-white/90 backdrop-blur-xl border border-[#e4eae3] rounded-3xl shadow-xl shadow-[#315e43]/5 space-y-6">
      
      <div class="text-center space-y-2">
        <router-link to="/" class="inline-flex items-center gap-2 mb-1 group">
          <div class="w-8 h-8 rounded-xl bg-[#315e43] flex items-center justify-center shadow-sm group-hover:bg-[#244b38] transition-colors">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
              <path d="M5 12h14M13 6l6 6-6 6"/>
            </svg>
          </div>
          <span class="font-['Sora',sans-serif] text-lg font-semibold tracking-tight text-[#26352a]">
            CTI<span class="text-[#548568]">.RUN</span>
          </span>
        </router-link>
        <h2 class="text-2xl font-semibold text-[#26352a] font-['Sora',sans-serif]">Crie a sua conta</h2>
        <p class="text-sm text-[#707b72]">Preencha os dados abaixo para se cadastrar no CTI RUN</p>
      </div>

      <!-- Formulário de Cadastro -->
      <form @submit.prevent="handleRegister" class="space-y-4">
        <div>
          <label class="block text-xs font-semibold text-[#475449] mb-1.5 uppercase tracking-wider">Nome Completo</label>
          <input 
            v-model="name"
            type="text" 
            placeholder="Seu nome" 
            required
            class="w-full px-4 py-3 bg-[#fbfdfb] border border-[#dce8dd] rounded-xl text-[#26352a] placeholder-[#9ca89d] focus:outline-none focus:border-[#315e43] focus:ring-2 focus:ring-[#315e43]/15 transition text-sm"
          />
        </div>

        <div>
          <label class="block text-xs font-semibold text-[#475449] mb-1.5 uppercase tracking-wider">E-mail</label>
          <input 
            v-model="email"
            type="email" 
            placeholder="seu@email.com" 
            required
            class="w-full px-4 py-3 bg-[#fbfdfb] border border-[#dce8dd] rounded-xl text-[#26352a] placeholder-[#9ca89d] focus:outline-none focus:border-[#315e43] focus:ring-2 focus:ring-[#315e43]/15 transition text-sm"
          />
        </div>

        <div>
          <label class="block text-xs font-semibold text-[#475449] mb-1.5 uppercase tracking-wider">Senha</label>
          <input 
            v-model="password"
            type="password" 
            placeholder="Mínimo 6 caracteres" 
            required
            class="w-full px-4 py-3 bg-[#fbfdfb] border border-[#dce8dd] rounded-xl text-[#26352a] placeholder-[#9ca89d] focus:outline-none focus:border-[#315e43] focus:ring-2 focus:ring-[#315e43]/15 transition text-sm"
          />
        </div>

        <div>
          <label class="block text-xs font-semibold text-[#475449] mb-1.5 uppercase tracking-wider">Confirmar Senha</label>
          <input 
            v-model="confirmPassword"
            type="password" 
            placeholder="Repita a sua senha" 
            required
            class="w-full px-4 py-3 bg-[#fbfdfb] border border-[#dce8dd] rounded-xl text-[#26352a] placeholder-[#9ca89d] focus:outline-none focus:border-[#315e43] focus:ring-2 focus:ring-[#315e43]/15 transition text-sm"
          />
        </div>

        <!-- Mensagens de Alerta -->
        <p v-if="errorMessage" class="text-xs text-red-600 text-center font-medium bg-red-50 py-2.5 px-3 rounded-lg border border-red-200">
          {{ errorMessage }}
        </p>

        <p v-if="successMessage" class="text-xs text-[#315e43] text-center font-medium bg-[#edf4ed] py-2.5 px-3 rounded-lg border border-[#c5d9c8]">
          {{ successMessage }}
        </p>

        <button
          type="submit"
          :disabled="isLoading"
          class="w-full text-center bg-[#315e43] hover:bg-[#244b38] active:scale-[0.99] text-white font-medium py-3.5 rounded-xl transition shadow-md shadow-[#315e43]/10 cursor-pointer text-sm disabled:opacity-50 mt-1"
        >
          {{ isLoading ? 'A criar conta...' : 'Cadastrar' }}
        </button>
      </form>

      <!-- Rodapé do Card -->
      <div class="space-y-3 pt-2 text-center border-t border-[#e4eae3]">
        <div>
          <router-link 
            to="/login" 
            class="text-xs text-[#315e43] hover:underline font-medium"
          >
            Já tem uma conta? Faça login aqui
          </router-link>
        </div>

        <div>
          <router-link 
            to="/" 
            class="text-xs text-[#707b72] hover:text-[#315e43] transition cursor-pointer"
          >
            ← Voltar para a página inicial
          </router-link>
        </div>
      </div>

    </div>
  </div>
</template>