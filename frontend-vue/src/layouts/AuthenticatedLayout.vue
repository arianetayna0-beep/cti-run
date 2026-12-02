<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../services/api.js'
import { useAuthStore } from '../stores/authStore.js'

const router = useRouter()
const authStore = useAuthStore()
const expandido = ref(sessionStorage.getItem('cti_menu_expandido') !== 'false')
const menuMovel = ref(false)
const perfil = new AbortController()
const nome = ref('')
const iniciais = computed(() => (nome.value || authStore.nomeExibicao).split('@')[0].slice(0, 2).toUpperCase())

function alternarMenu() {
  if (window.matchMedia('(min-width: 48rem)').matches) {
    expandido.value = !expandido.value
    sessionStorage.setItem('cti_menu_expandido', String(expandido.value))
  } else {
    menuMovel.value = !menuMovel.value
  }
}

function sair() {
  authStore.logout()
  router.replace('/login')
}

defineProps({
  active: {
    type: String,
    required: true
  }
})

const canvasRef = ref(null)
let frame = null
let resizeHandler = null

const navegacao = [
  { to: '/dashboard', nome: 'Dashboard', chave: 'dashboard', icone: ['M3 3h7v9H3z', 'M14 3h7v5h-7z', 'M14 12h7v9h-7z', 'M3 16h7v5H3z'] },
  { to: '/upload', nome: 'Upload', chave: 'upload', icone: ['M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4', 'M17 8l-5-5-5 5', 'M12 3v12'] },
  { to: '/relatorios', nome: 'Relatórios', chave: 'relatorios', icone: ['M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z', 'M14 2v6h6', 'M16 13H8', 'M16 17H8', 'M10 9H8'] },
  { to: '/graficos', nome: 'Gráficos', chave: 'graficos', icone: ['M12 20V10', 'M18 20V4', 'M6 20v-4'] }
]

onMounted(() => {
  api.get('/auth/me', { signal: perfil.signal }).then(({ data }) => {
    nome.value = data?.name || ''
  }).catch(() => {})

  const canvas = canvasRef.value
  if (!canvas) return

  const ctx = canvas.getContext('2d')
  const reduzir = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  let width = 0
  let height = 0
  let pontos = []

  const montar = () => {
    const dpr = Math.min(window.devicePixelRatio || 1, 2)
    width = canvas.clientWidth
    height = canvas.clientHeight
    canvas.width = width * dpr
    canvas.height = height * dpr
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    const quantidade = Math.min(70, Math.round((width * height) / 24000))
    pontos = Array.from({ length: quantidade }, () => ({
      x: Math.random() * width,
      y: Math.random() * height,
      vx: (Math.random() - 0.5) * 0.22,
      vy: (Math.random() - 0.5) * 0.22
    }))
  }

  const desenhar = () => {
    ctx.clearRect(0, 0, width, height)

    for (let i = 0; i < pontos.length; i++) {
      const ponto = pontos[i]
      if (!reduzir) {
        ponto.x += ponto.vx
        ponto.y += ponto.vy
        if (ponto.x < 0 || ponto.x > width) ponto.vx *= -1
        if (ponto.y < 0 || ponto.y > height) ponto.vy *= -1
      }

      ctx.fillStyle = 'rgba(77, 138, 99, 0.35)'
      ctx.beginPath()
      ctx.arc(ponto.x, ponto.y, 1.6, 0, Math.PI * 2)
      ctx.fill()

      for (let j = i + 1; j < pontos.length; j++) {
        const outro = pontos[j]
        const distancia = Math.hypot(ponto.x - outro.x, ponto.y - outro.y)
        if (distancia < 150) {
          ctx.strokeStyle = `rgba(77, 138, 99, ${0.16 * (1 - distancia / 150)})`
          ctx.lineWidth = 1
          ctx.beginPath()
          ctx.moveTo(ponto.x, ponto.y)
          ctx.lineTo(outro.x, outro.y)
          ctx.stroke()
        }
      }
    }

    if (!reduzir) frame = requestAnimationFrame(desenhar)
  }

  resizeHandler = () => {
    montar()
    if (reduzir) desenhar()
  }
  window.addEventListener('resize', resizeHandler)
  montar()
  desenhar()
})

onBeforeUnmount(() => {
  perfil.abort()
  if (frame) cancelAnimationFrame(frame)
  if (resizeHandler) window.removeEventListener('resize', resizeHandler)
})
</script>

<template>
  <div class="cti-fundo relative flex min-h-screen flex-col font-sans md:flex-row text-[#1f2f27]">
    <canvas ref="canvasRef" class="pointer-events-none fixed inset-0 z-0 h-full w-full print:hidden" aria-hidden="true"></canvas>

    <aside class="sticky top-0 z-20 shrink-0 p-2 md:h-screen md:p-4 print:hidden">
      <div
        class="flex flex-col rounded-[24px] bg-[#1f3d2e] p-2 text-white shadow-lg md:h-full md:overflow-y-auto md:p-3 motion-safe:transition-[width]"
        :class="expandido ? 'md:w-64' : 'md:w-[84px]'"
      >
        <div class="flex items-center justify-between gap-2 md:flex-col">
          <router-link to="/" aria-label="CTI.RUN" class="rounded-xl px-3 py-2 font-bold hover:bg-white/10">
            <span class="md:hidden">CTI.RUN</span>
            <span v-if="expandido" class="hidden md:inline">CTI.RUN</span>
            <span v-else class="hidden md:inline" aria-hidden="true">CTI</span>
          </router-link>
          <button
            type="button"
            class="rounded-xl px-3 py-2 text-sm hover:bg-white/10 md:hidden"
            aria-controls="cti-menu"
            :aria-expanded="menuMovel"
            @click="alternarMenu"
          >{{ menuMovel ? 'Fechar menu' : 'Abrir menu' }}</button>
          <button
            type="button"
            class="hidden rounded-xl px-3 py-2 text-lg hover:bg-white/10 md:block"
            aria-controls="cti-menu"
            :aria-expanded="expandido"
            :aria-label="expandido ? 'Recolher menu' : 'Expandir menu'"
            :title="expandido ? 'Recolher menu' : 'Expandir menu'"
            @click="alternarMenu"
          ><span aria-hidden="true">{{ expandido ? '‹' : '›' }}</span></button>
        </div>

        <div id="cti-menu" class="mt-2 flex-1 flex-col gap-4 md:flex" :class="menuMovel ? 'flex' : 'hidden'">
          <nav class="flex flex-col gap-1" aria-label="Principal">
            <router-link
              v-for="item in navegacao"
              :key="item.to"
              :to="item.to"
              :title="item.nome"
              :aria-label="item.nome"
              class="flex min-h-10 items-center gap-3 rounded-xl px-3 py-2 text-sm text-white/80 hover:bg-white/10 hover:text-white"
              :class="[
                active === item.chave ? 'bg-white/15 !text-[#6ee7b7]' : '',
                { 'md:justify-center': !expandido }
              ]"
              @click="menuMovel = false"
            >
              <svg viewBox="0 0 24 24" class="h-5 w-5 shrink-0" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path v-for="path in item.icone" :key="path" :d="path" />
              </svg>
              <span :class="{ 'md:hidden': !expandido }">{{ item.nome }}</span>
            </router-link>
          </nav>

          <div class="mt-auto space-y-2 border-t border-white/15 pt-3">
            <div class="flex items-center gap-2 px-2" :class="{ 'md:justify-center': !expandido }" :title="authStore.nomeExibicao">
              <span class="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-white/15 text-xs font-semibold" aria-hidden="true">{{ iniciais }}</span>
              <div class="min-w-0 text-sm" :class="{ 'md:sr-only': !expandido }">
                <p v-if="nome" class="truncate font-semibold">{{ nome }}</p>
                <p class="truncate text-xs text-white/80">{{ authStore.nomeExibicao }}</p>
              </div>
            </div>
            <button
              type="button"
              class="flex min-h-10 w-full items-center gap-3 rounded-xl px-3 py-2 text-sm text-white/90 hover:bg-white/10"
              :class="{ 'md:justify-center': !expandido }"
              title="Sair da conta"
              aria-label="Sair da conta"
              @click="sair"
            >
              <svg viewBox="0 0 24 24" class="h-5 w-5 shrink-0" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M10 17l5-5-5-5m5 5H3m12-9h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4" />
              </svg>
              <span :class="{ 'md:hidden': !expandido }">Sair</span>
            </button>
          </div>
        </div>
      </div>
    </aside>

    <main class="relative z-10 min-w-0 flex-1">
      <slot />
    </main>
  </div>
</template>

<style scoped>
.cti-fundo {
  background:
    radial-gradient(ellipse 80% 55% at 50% 0%, #e2ece5 0%, rgba(226, 236, 229, 0) 70%),
    #f7f9f7;
}
@media print {
  .cti-fundo { background: #fff; }
}
</style>
