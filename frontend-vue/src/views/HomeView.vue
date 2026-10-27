
<script setup>
import { onMounted, onUnmounted } from 'vue'

let animationFrame = null
let resizeHandler = null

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
    const count = Math.min(Math.floor((w * h) / 18000), 65)

    points = Array.from({ length: count }, () => ({
      x: Math.random() * w,
      y: Math.random() * h,
      vx: (Math.random() - 0.5) * 0.18,
      vy: (Math.random() - 0.5) * 0.18,
      r: Math.random() * 1.1 + 0.4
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

        if (dist < 115) {
          ctx.strokeStyle =
            `rgba(72, 119, 83, ${0.10 * (1 - dist / 115)})`
          ctx.lineWidth = 0.8
          ctx.beginPath()
          ctx.moveTo(a.x, a.y)
          ctx.lineTo(b.x, b.y)
          ctx.stroke()
        }
      }
    }

    for (const p of points) {
      ctx.fillStyle = 'rgba(72, 119, 83, 0.25)'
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
  <main class="relative min-h-screen overflow-hidden bg-[#f7f9f6] text-[#26352a] font-['Inter',sans-serif]">

    <!-- Fundo animado -->
    <canvas
      id="bg-canvas"
      class="absolute inset-0 h-full w-full pointer-events-none z-0"
      aria-hidden="true"
    ></canvas>

    <!-- Brilho verde suave -->
    <div
      class="absolute inset-0 pointer-events-none z-0"
      style="background: radial-gradient(ellipse at 50% 8%, rgba(161,198,166,0.20), transparent 55%);"
    ></div>

    <div class="relative z-10 max-w-6xl mx-auto px-5 sm:px-8">

      <!-- Cabeçalho -->
      <header class="flex items-center justify-between gap-4 py-6 sm:py-7 border-b border-[#e4eae3]">

        <a href="#" class="flex items-center gap-2.5 shrink-0">
          <div class="w-9 h-9 rounded-xl bg-[#315e43] flex items-center justify-center shadow-sm">
            <svg
              width="17"
              height="17"
              viewBox="0 0 24 24"
              fill="none"
              stroke="#ffffff"
              stroke-width="2.5"
              stroke-linecap="round"
              stroke-linejoin="round"
            >
              <path d="M5 12h14M13 6l6 6-6 6"/>
            </svg>
          </div>

          <span class="font-['Sora',sans-serif] text-[17px] font-semibold tracking-tight">
            CTI<span class="text-[#548568]">.RUN</span>
          </span>
        </a>

        <nav class="hidden md:flex items-center gap-8 text-sm text-[#667268]">
          <a href="#" class="hover:text-[#315e43] transition-colors">Início</a>
          <a href="#solucoes" class="hover:text-[#315e43] transition-colors">
            Transformação Digital
          </a>
          <a href="#contato" class="hover:text-[#315e43] transition-colors">
            Contato
          </a>
        </nav>

        <router-link
          to="/login"
          class="bg-[#315e43] hover:bg-[#244b38] text-white text-sm font-medium px-4 sm:px-5 py-2.5 rounded-xl transition-colors shadow-sm"
        >
          Entrar no sistema
        </router-link>
      </header>

      <!-- Apresentação principal -->
      <section class="pt-16 sm:pt-24 pb-16 text-center">

        <div class="inline-flex items-center gap-2 bg-white/80 border border-[#dce8dd] text-[#477653] text-xs sm:text-sm px-4 py-2 rounded-full mb-8 shadow-sm">
          <span class="w-2 h-2 rounded-full bg-[#6d9d79]"></span>
          Do Papel ao Dashboard Digital
        </div>

        <h1 class="font-['Sora',sans-serif] text-4xl sm:text-5xl lg:text-6xl font-semibold tracking-tight leading-[1.13] mb-6 max-w-4xl mx-auto">
          Abandone o papel e transforme planilhas em
          <span class="text-[#477c59]"> decisões estratégicas</span>
        </h1>

        <p class="text-[#707b72] text-base sm:text-lg max-w-2xl mx-auto mb-10 leading-relaxed">
          O CTI RUN moderniza a gestão da sua empresa: elimine controles
          manuais em papel, centralize seus dados em planilhas digitais
          e gere relatórios automáticos em segundos.
        </p>

        <router-link
          to="/login"
          class="inline-flex items-center justify-center gap-2 bg-[#315e43] hover:bg-[#244b38] text-white font-medium px-6 py-3 rounded-xl shadow-md shadow-[#315e43]/10 transition-all"
        >
          Entrar na plataforma
          <svg
            width="17"
            height="17"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <path d="M5 12h14M13 6l6 6-6 6"/>
          </svg>
        </router-link>

        <!-- Gráfico em vidro fumê -->
        <div class="mt-14 rounded-2xl sm:rounded-3xl border border-white/15 bg-[#0b1f16]/85 backdrop-blur-2xl p-5 sm:p-8 max-w-4xl mx-auto shadow-[0_24px_70px_-20px_rgba(10,35,22,0.4)] text-left relative overflow-hidden text-white">

          <div class="absolute inset-x-0 top-0 h-[1px] bg-gradient-to-r from-transparent via-emerald-400/40 to-transparent"></div>

          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-8">
            <div>
              <div class="flex items-center gap-2 text-sm text-emerald-300 mb-2 font-medium">
                <span class="w-2 h-2 rounded-full bg-emerald-400"></span>
                Painel de análise
              </div>

              <h2 class="font-['Sora',sans-serif] text-xl sm:text-2xl font-semibold text-white">
                Desempenho Industrial
              </h2>
            </div>

            <span class="self-start sm:self-auto text-xs bg-emerald-500/20 text-emerald-300 border border-emerald-400/30 px-3 py-2 rounded-xl font-medium">
              Visualização do gráfico
            </span>
          </div>

          <!-- Gráfico -->
          <div class="relative w-full h-56 sm:h-72">

            <!-- Grade discreta -->
            <div class="absolute inset-0 flex flex-col justify-between pointer-events-none opacity-15">
              <div class="border-b border-dashed border-white w-full"></div>
              <div class="border-b border-dashed border-white w-full"></div>
              <div class="border-b border-dashed border-white w-full"></div>
              <div class="border-b border-dashed border-white w-full"></div>
              <div class="border-b border-dashed border-white w-full"></div>
            </div>

            <svg
              class="absolute inset-0 w-full h-full z-10 overflow-visible"
              viewBox="0 0 600 200"
              preserveAspectRatio="none"
              role="img"
              aria-label="Gráfico ilustrativo de tendência industrial"
            >
              <defs>
                <linearGradient id="glassAreaGrad" x1="0%" y1="0%" x2="0%" y2="100%">
                  <stop offset="0%" stop-color="#34d399" stop-opacity="0.22"/>
                  <stop offset="100%" stop-color="#34d399" stop-opacity="0"/>
                </linearGradient>

                <linearGradient id="glassLineGrad" x1="0%" y1="0%" x2="100%" y2="0%">
                  <stop offset="0%" stop-color="#d5e9da"/>
                  <stop offset="55%" stop-color="#ffffff"/>
                  <stop offset="100%" stop-color="#6ee7b7"/>
                </linearGradient>

                <filter id="softGlow" x="-20%" y="-30%" width="140%" height="160%">
                  <feGaussianBlur stdDeviation="2.5"/>
                </filter>
              </defs>

              <!-- Área abaixo da curva -->
              <path
                class="chart-area"
                d="M30,150
                   C70,130 80,105 120,112
                   S185,140 220,130
                   S350,92 420,90
                   S510,55 560,40
                   L560,190 L30,190 Z"
                fill="url(#glassAreaGrad)"
              />

              <!-- Linha de brilho difuso, bem discreta -->
              <path
                class="chart-line-glow"
                d="M30,150
                   C70,130 80,105 120,112
                   S185,140 220,130
                   S350,92 420,90
                   S510,55 560,40"
                fill="none"
                stroke="#6ee7b7"
                stroke-width="5"
                stroke-linecap="round"
                filter="url(#softGlow)"
              />

              <!-- Linha principal fina -->
              <path
                class="chart-line"
                d="M30,150
                   C70,130 80,105 120,112
                   S185,140 220,130
                   S350,92 420,90
                   S510,55 560,40"
                fill="none"
                stroke="url(#glassLineGrad)"
                stroke-width="1.8"
                stroke-linecap="round"
                stroke-linejoin="round"
              />

              <!-- Pontos: halo em movimento e centro delicado -->
              <g class="data-point point-one">
                <circle cx="120" cy="112" r="7" class="point-glow"/>
                <circle cx="120" cy="112" r="3" class="point-core"/>
                <circle cx="120" cy="112" r="1.1" class="point-highlight"/>
              </g>

              <g class="data-point point-two">
                <circle cx="220" cy="130" r="7" class="point-glow"/>
                <circle cx="220" cy="130" r="3" class="point-core"/>
                <circle cx="220" cy="130" r="1.1" class="point-highlight"/>
              </g>

              <g class="data-point point-three">
                <circle cx="420" cy="90" r="7" class="point-glow"/>
                <circle cx="420" cy="90" r="3" class="point-core"/>
                <circle cx="420" cy="90" r="1.1" class="point-highlight"/>
              </g>

              <g class="data-point point-four">
                <circle cx="560" cy="40" r="9" class="point-glow"/>
                <circle cx="560" cy="40" r="3.5" class="point-core final-core"/>
                <circle cx="560" cy="40" r="1.3" class="point-highlight"/>
              </g>
            </svg>
          </div>

          <!-- Dias da semana -->
          <div class="grid grid-cols-7 text-center pt-4 border-t border-white/10 text-[10px] sm:text-xs text-emerald-200/70 font-medium mt-3">
            <span>SEG</span>
            <span>TER</span>
            <span>QUA</span>
            <span>QUI</span>
            <span>SEX</span>
            <span>SÁB</span>
            <span>DOM</span>
          </div>

          <p class="mt-5 text-xs text-emerald-100/60">
            Gráfico demonstrativo. Os pontos e as linhas ainda não estão conectados aos dados do backend.
          </p>
        </div>
      </section>

      <!-- Soluções -->
      <section id="solucoes" class="py-16 sm:py-20 border-t border-[#e4eae3]">

        <div class="text-center mb-12 sm:mb-14">
          <span class="text-xs font-semibold uppercase tracking-[0.16em] text-[#62856a]">
            Organização e eficiência
          </span>

          <h2 class="font-['Sora',sans-serif] text-2xl sm:text-3xl font-semibold mt-3 mb-4 text-[#26352a]">
            Como Digitalizamos sua Empresa
          </h2>

          <p class="text-[#788379] text-sm sm:text-base max-w-xl mx-auto leading-relaxed">
            Substitua cadernos e arquivos físicos por controle digital integrado.
          </p>
        </div>

        <div class="grid gap-5 md:grid-cols-3">

          <article class="rounded-2xl border border-[#e4eae3] bg-white/90 p-6 sm:p-7 shadow-sm hover:shadow-lg hover:shadow-[#34543b]/5 hover:-translate-y-1 hover:border-[#c5d9c8] transition-all duration-300">
            <div class="w-11 h-11 rounded-xl bg-[#edf4ed] border border-[#dfebdf] flex items-center justify-center mb-5 text-xl">
              📄
            </div>

            <h3 class="font-['Sora',sans-serif] text-lg font-semibold mb-3 text-[#2b3b2e]">
              Digitalização e Importação
            </h3>

            <p class="text-sm text-[#788379] leading-relaxed">
              Diga adeus ao papel. Converta anotações e planilhas em dados digitais centralizados.
            </p>
          </article>

          <article class="rounded-2xl border border-[#e4eae3] bg-white/90 p-6 sm:p-7 shadow-sm hover:shadow-lg hover:shadow-[#34543b]/5 hover:-translate-y-1 hover:border-[#c5d9c8] transition-all duration-300">
            <div class="w-11 h-11 rounded-xl bg-[#edf4ed] border border-[#dfebdf] flex items-center justify-center mb-5 text-xl">
              ⚙️
            </div>

            <h3 class="font-['Sora',sans-serif] text-lg font-semibold mb-3 text-[#2b3b2e]">
              Tratamento sem Erros
            </h3>

            <p class="text-sm text-[#788379] leading-relaxed">
              Elimine falhas manuais de digitação com padronização e validação automática das informações.
            </p>
          </article>

          <article class="rounded-2xl border border-[#e4eae3] bg-white/90 p-6 sm:p-7 shadow-sm hover:shadow-lg hover:shadow-[#34543b]/5 hover:-translate-y-1 hover:border-[#c5d9c8] transition-all duration-300">
            <div class="w-11 h-11 rounded-xl bg-[#edf4ed] border border-[#dfebdf] flex items-center justify-center mb-5 text-xl">
              📊
            </div>

            <h3 class="font-['Sora',sans-serif] text-lg font-semibold mb-3 text-[#2b3b2e]">
              Painéis e Dashboards
            </h3>

            <p class="text-sm text-[#788379] leading-relaxed">
              Acompanhe indicadores em gráficos e relatórios visuais para facilitar a interpretação dos resultados.
            </p>
          </article>

        </div>
      </section>

      <!-- Rodapé -->
      <footer id="contato" class="py-8 border-t border-[#e4eae3] flex flex-col md:flex-row items-center justify-between text-xs text-[#89938a] gap-4">
        <div>
          <span class="font-semibold text-[#344a38]">CTI RUN</span>
          <span class="mx-2">•</span>
          <span>Projeto Integrador • SENAI SP</span>
        </div>

        <div>
          © 2026 CTI RUN
        </div>
      </footer>

    </div>
  </main>
</template>

<style>
/* Entrada suave do gráfico */
.chart-area {
  opacity: 0;
  animation: area-appear 1.4s ease-out 0.3s forwards;
}

.chart-line {
  stroke-dasharray: 700;
  stroke-dashoffset: 700;
  animation: line-appear 2s cubic-bezier(.22, 1, .36, 1) forwards;
}

.chart-line-glow {
  opacity: 0;
  animation: line-glow-appear 1.5s ease-out 1.2s forwards;
}

@keyframes line-appear {
  to {
    stroke-dashoffset: 0;
  }
}

@keyframes area-appear {
  to {
    opacity: 1;
  }
}

@keyframes line-glow-appear {
  to {
    opacity: 0.12;
  }
}

/* Pontos pequenos e elegantes */
.data-point {
  opacity: 0;
  animation: point-appear 0.6s ease-out forwards;
}

.point-one {
  animation-delay: 0.65s;
}

.point-two {
  animation-delay: 0.95s;
}

.point-three {
  animation-delay: 1.3s;
}

.point-four {
  animation-delay: 1.65s;
}

@keyframes point-appear {
  from {
    opacity: 0;
  }

  to {
    opacity: 1;
  }
}

/* Halo verde: brilho suave que respira */
.point-glow {
  fill: #6ee7b7;
  opacity: 0.12;
  transform-box: fill-box;
  transform-origin: center;
  animation: point-glow 2.8s ease-in-out infinite;
}

.point-two .point-glow {
  animation-delay: 0.45s;
}

.point-three .point-glow {
  animation-delay: 0.9s;
}

.point-four .point-glow {
  animation-delay: 1.35s;
}

@keyframes point-glow {
  0%,
  100% {
    opacity: 0.10;
    transform: scale(0.8);
  }

  50% {
    opacity: 0.42;
    transform: scale(1.35);
  }
}

/* Centro branco com contorno verde */
.point-core {
  fill: #f7f9f6;
  stroke: #6ee7b7;
  stroke-width: 1.3;
}

/* Reflexo branco que se move discretamente sobre cada ponto */
.point-highlight {
  fill: #ffffff;
  opacity: 0.4;
  transform-box: fill-box;
  transform-origin: center;
  animation: point-highlight 2.8s ease-in-out infinite;
}

.point-two .point-highlight {
  animation-delay: 0.45s;
}

.point-three .point-highlight {
  animation-delay: 0.9s;
}

.point-four .point-highlight {
  animation-delay: 1.35s;
}

@keyframes point-highlight {
  0%,
  100% {
    opacity: 0.25;
    transform: translate(-0.6px, 0.5px) scale(0.8);
  }

  50% {
    opacity: 1;
    transform: translate(0.7px, -0.7px) scale(1.15);
  }
}

/* Último ponto com um pouco mais de destaque */
.final-core {
  stroke-width: 1.5;
}

/* Acessibilidade: respeita a preferência por movimento reduzido */
@media (prefers-reduced-motion: reduce) {
  .chart-area,
  .chart-line,
  .chart-line-glow,
  .data-point,
  .point-glow,
  .point-highlight {
    animation: none;
  }

  .chart-area,
  .data-point {
    opacity: 1;
  }

  .chart-line {
    stroke-dasharray: none;
    stroke-dashoffset: 0;
  }

  .chart-line-glow {
    opacity: 0.12;
  }

  .point-glow {
    opacity: 0.2;
    transform: none;
  }

  .point-highlight {
    opacity: 0.7;
    transform: none;
  }
}
</style>
