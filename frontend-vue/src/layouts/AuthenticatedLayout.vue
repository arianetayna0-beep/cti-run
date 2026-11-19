<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'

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
  if (frame) cancelAnimationFrame(frame)
  if (resizeHandler) window.removeEventListener('resize', resizeHandler)
})
</script>

<template>
  <div class="cti-fundo relative flex min-h-screen font-sans text-[#1f2f27]">
    <canvas ref="canvasRef" class="pointer-events-none fixed inset-0 z-0 h-full w-full" aria-hidden="true"></canvas>

    <aside class="sticky top-0 z-10 hidden h-screen shrink-0 p-4 md:block">
      <div class="flex h-full w-[84px] flex-col items-center justify-between rounded-[28px] border border-white/5 bg-[#1f3d2e] py-6 shadow-[0_20px_50px_rgba(31,61,46,0.35)]">
        <div class="flex flex-col items-center space-y-10">
          <router-link to="/" title="CTI.RUN" class="flex h-11 w-11 items-center justify-center rounded-xl bg-[#4d8a63] text-white focus-visible:outline focus-visible:outline-2 focus-visible:outline-[#6ee7b7]">
            <svg viewBox="0 0 24 24" class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M5 12h14" /><path d="M13 6l6 6-6 6" />
            </svg>
          </router-link>

          <nav class="flex flex-col items-center gap-2" aria-label="Principal">
            <router-link
              v-for="item in navegacao"
              :key="item.to"
              :to="item.to"
              :title="item.nome"
              :aria-label="item.nome"
              class="flex w-[68px] flex-col items-center gap-1 rounded-xl py-2 text-white/55 transition-colors hover:bg-white/10 hover:text-white focus-visible:outline focus-visible:outline-2 focus-visible:outline-[#6ee7b7]"
              :class="active === item.chave ? 'bg-[#6ee7b7]/15 !text-[#6ee7b7]' : ''"
            >
              <svg viewBox="0 0 24 24" class="h-[20px] w-[20px] shrink-0" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                <path v-for="path in item.icone" :key="path" :d="path" />
              </svg>
              <span class="text-[10px] font-medium leading-none">{{ item.nome }}</span>
            </router-link>
          </nav>
        </div>

        <div title="Ariane Tayna • Turma A • ADS" class="flex h-9 w-9 items-center justify-center rounded-full bg-white/10 text-xs font-semibold text-[#cfe6d9]">AT</div>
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
</style>