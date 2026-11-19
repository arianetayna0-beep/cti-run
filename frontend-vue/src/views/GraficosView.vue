<script setup>
import { useRouter } from 'vue-router'
import AuthenticatedLayout from '../layouts/AuthenticatedLayout.vue'

const router = useRouter()
const voltar = () => (window.history.length > 1 ? router.back() : router.push('/dashboard'))

/* ------------------------- Dados de exemplo ------------------------- */
const metricas = [
  { rotulo: 'Eficiência média', valor: '94,2%', variacao: '+4,1%', bom: true, nota: 'em relação à semana anterior' },
  { rotulo: 'Total produzido (mês)', valor: '18.450 un', variacao: '+12,8%', bom: true, nota: 'em relação ao mês anterior' },
  { rotulo: 'Taxa de erros/perdas', valor: '0,8%', variacao: '-0,3%', bom: false, nota: 'em relação ao mês anterior' }
]

const dias = ['SEG', 'TER', 'QUA', 'QUI', 'SEX', 'SÁB', 'DOM']
const planejado = [70, 72, 70, 78, 78, 85, 85]
const executado = [62, 78, 68, 84, 80, 92, 98]

/* ------------------------- Gráfico de linha (SVG) ------------------------- */
const W = 600
const H = 230
const margemE = 24
const margemD = 24
const margemT = 24
const margemB = 34
const passo = (W - margemE - margemD) / (dias.length - 1)
const px = (i) => margemE + i * passo
const py = (v) => margemT + (H - margemT - margemB) * (1 - v / 100)

const pontos = executado.map((v, i) => ({ x: px(i), y: py(v) }))
const linha = pontos.reduce((d, p, i, arr) => {
  if (i === 0) return `M ${p.x},${p.y}`
  const a = arr[i - 1]
  const meio = (a.x + p.x) / 2
  return `${d} C ${meio},${a.y} ${meio},${p.y} ${p.x},${p.y}`
}, '')
const area = `${linha} L ${pontos[pontos.length - 1].x},${H - margemB} L ${pontos[0].x},${H - margemB} Z`
const barras = planejado.map((v, i) => ({ x: px(i) - 17, y: py(v), h: H - margemB - py(v) }))
const grade = [0, 25, 50, 75, 100].map((v) => py(v))

/* ------------------------- Rosca (SVG) ------------------------- */
const producaoLinhas = [
  { nome: 'Linha A', pct: 38, cor: '#2f5d45' },
  { nome: 'Linha B', pct: 27, cor: '#6b7a73' },
  { nome: 'Linha C', pct: 21, cor: '#929f98' },
  { nome: 'Linha D', pct: 14, cor: '#b4beb8' }
]
const raio = 70
const circunferencia = 2 * Math.PI * raio
let acumulado = 0
const fatias = producaoLinhas.map((s) => {
  const tamanho = (s.pct / 100) * circunferencia
  const fatia = { ...s, dash: `${Math.max(tamanho - 4, 0)} ${circunferencia}`, offset: -acumulado }
  acumulado += tamanho
  return fatia
})

/* ------------------------- Barras de progresso ------------------------- */
const eficienciaTurno = [
  { nome: 'Manhã', valor: 96 },
  { nome: 'Tarde', valor: 94 },
  { nome: 'Noite', valor: 91 }
]
const perdasCausa = [
  { nome: 'Setup e troca de ferramenta', valor: 0.35 },
  { nome: 'Falha de máquina', valor: 0.28 },
  { nome: 'Falta de material', valor: 0.17 }
]
const totalPerdas = perdasCausa.reduce((acc, p) => acc + p.valor, 0)
const pct = (v) => `${v.toLocaleString('pt-BR', { maximumFractionDigits: 2 })}%`
</script>

<template>
  <AuthenticatedLayout active="graficos">
    <div class="relative space-y-7 p-6 lg:p-10">
      <!-- Cabeçalho (igual ao do Dashboard) -->
      <header>
        <div class="mb-4 flex items-center gap-3">
          <button
            type="button"
            @click="voltar"
            class="inline-flex items-center gap-2 rounded-full border border-[#2f5d45]/15 bg-white px-4 py-1.5 text-sm font-medium text-[#2f5d45] shadow-sm transition-colors hover:bg-[#f1f6f2] focus-visible:outline focus-visible:outline-2 focus-visible:outline-[#4d8a63]"
          >
            <svg viewBox="0 0 24 24" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M19 12H5" /><path d="M11 18l-6-6 6-6" />
            </svg>
            Voltar
          </button>
          <span class="inline-flex items-center gap-2 rounded-full bg-white px-4 py-1.5 text-sm font-medium text-[#4d8a63] shadow-[0_4px_16px_rgba(47,93,69,0.12)]">
            <span class="h-2 w-2 animate-pulse rounded-full bg-[#4d8a63]"></span>
            Tempo real ativo
          </span>
        </div>
        <h1 class="text-3xl font-bold tracking-tight text-[#1f2f27] lg:text-4xl">Análise gráfica avançada</h1>
        <p class="mt-1.5 max-w-xl text-[15px] text-slate-500">
          Visualização detalhada dos indicadores de desempenho e produção.
        </p>
      </header>

      <!-- Indicadores: um único cartão, divididos por linhas finas -->
      <section class="overflow-hidden rounded-3xl border border-[#2f5d45]/10 bg-white/85 shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md">
        <dl class="grid grid-cols-1 sm:grid-cols-3">
          <div
            v-for="(m, i) in metricas"
            :key="m.rotulo"
            class="p-6 lg:p-7"
            :class="i > 0 ? 'border-t border-[#2f5d45]/10 sm:border-l sm:border-t-0' : ''"
          >
            <dt class="text-sm font-medium text-slate-500">{{ m.rotulo }}</dt>
            <dd class="mt-2 flex items-baseline justify-between gap-3">
              <span class="truncate text-3xl font-semibold tracking-tight text-[#1f2f27] lg:text-[2rem]">{{ m.valor }}</span>
              <span
                class="shrink-0 rounded-lg px-2.5 py-1 text-xs font-semibold"
                :class="m.bom ? 'bg-[#dcebe2] text-[#2f5d45]' : 'bg-amber-100 text-amber-700'"
              >
                {{ m.variacao }}
              </span>
            </dd>
            <p class="mt-1 text-xs text-slate-400">{{ m.nota }}</p>
          </div>
        </dl>
      </section>

      <section class="grid gap-6 lg:grid-cols-12">
        <!-- Painel escuro: curva de produtividade (destaque da tela) -->
        <div class="cti-painel relative overflow-hidden rounded-[28px] p-7 text-white shadow-[0_24px_60px_rgba(31,61,46,0.28)] lg:col-span-7">
          <div class="flex flex-wrap items-start justify-between gap-3">
            <div>
              <p class="flex items-center gap-2 text-sm font-medium text-[#6ee7b7]">
                <span class="h-2 w-2 rounded-full bg-[#6ee7b7]"></span>
                Painel de análise
              </p>
              <h2 class="mt-2 text-2xl font-bold tracking-tight">Curva de produtividade semanal</h2>
              <p class="mt-1 text-sm text-white/60">Comparativo entre o volume planejado e o executado</p>
            </div>
            <div class="flex items-center gap-1.5 text-xs text-white/70">
              <span class="h-0.5 w-4 rounded bg-[#6ee7b7]"></span>
              Executado
            </div>
          </div>

          <div class="relative mt-6 h-[300px] w-full">
            <svg :viewBox="`0 0 ${W} ${H}`" class="absolute inset-0 h-full w-full overflow-visible" preserveAspectRatio="none" role="img" aria-label="Curva de produtividade semanal: volume executado comparado ao planejado">
            <defs>
              <linearGradient id="areaGraf" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#6ee7b7" stop-opacity="0.32" />
                <stop offset="100%" stop-color="#6ee7b7" stop-opacity="0" />
              </linearGradient>
              <linearGradient id="barraGraf" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stop-color="#6ee7b7" stop-opacity="0.28" />
                <stop offset="100%" stop-color="#6ee7b7" stop-opacity="0.04" />
              </linearGradient>
            </defs>

            <!-- Grade -->
            <line v-for="g in grade" :key="g" :x1="margemE" :x2="W - margemD" :y1="g" :y2="g" stroke="rgba(255,255,255,0.1)" stroke-dasharray="3 5" />

            <!-- Área e linha: volume executado -->
            <path :d="area" fill="url(#areaGraf)" />
            <path :d="linha" fill="none" stroke="#6ee7b7" stroke-opacity="0.16" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" />
            <path :d="linha" fill="none" stroke="#e6fbf0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />

            <!-- Pontos -->
            <g v-for="(p, i) in pontos" :key="'p' + i">
              <circle :cx="p.x" :cy="p.y" :r="i === pontos.length - 1 ? 10 : 8" fill="#6ee7b7" :fill-opacity="i === pontos.length - 1 ? 0.22 : 0.12" />
              <circle :cx="p.x" :cy="p.y" r="3.5" fill="#ecfff6" stroke="#6ee7b7" stroke-width="1.7" />
            </g>

            <!-- Dias da semana -->
            <text v-for="(d, i) in dias" :key="d" :x="px(i)" :y="H - 10" text-anchor="middle" font-size="11" fill="#7fb69a">{{ d }}</text>
            </svg>
          </div>
        </div>

        <!-- Rosca: efeito vidro, em tons de cinza-esverdeado -->
        <div class="flex flex-col rounded-[28px] border border-white/60 bg-[#8d9b94]/20 p-7 shadow-[inset_0_1px_0_rgba(255,255,255,0.7),0_12px_40px_rgba(47,93,69,0.1)] backdrop-blur-xl lg:col-span-5">
          <div>
            <h2 class="text-lg font-bold tracking-tight text-[#1f2f27]">Produção por linha</h2>
            <p class="text-sm text-slate-400">Participação de cada linha no total do mês</p>
          </div>

          <div class="mt-4 flex flex-1 flex-col items-center justify-center gap-6 sm:flex-row">
            <div class="relative h-[170px] w-[170px] shrink-0">
              <svg viewBox="0 0 200 200" class="h-full w-full" role="img" aria-label="Participação de cada linha de produção no total do mês">
                <g transform="rotate(-90 100 100)">
                  <circle cx="100" cy="100" :r="raio" fill="none" stroke="rgba(255,255,255,0.45)" stroke-width="22" />
                  <circle
                    v-for="f in fatias"
                    :key="f.nome"
                    cx="100"
                    cy="100"
                    :r="raio"
                    fill="none"
                    :stroke="f.cor"
                    stroke-width="22"
                    :stroke-dasharray="f.dash"
                    :stroke-dashoffset="f.offset"
                  />
                </g>
              </svg>
              <div class="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
                <span class="text-xl font-semibold text-[#1f2f27]">18.450</span>
                <span class="text-xs font-light text-slate-400">unidades</span>
              </div>
            </div>

            <ul class="min-w-[130px] space-y-2.5 text-sm">
              <li v-for="s in producaoLinhas" :key="s.nome" class="flex items-center gap-2.5">
                <span class="h-2.5 w-2.5 shrink-0 rounded-full" :style="{ background: s.cor }"></span>
                <span class="font-light text-slate-600">{{ s.nome }}</span>
                <span class="ml-auto pl-3 tabular-nums text-slate-400">{{ s.pct }}%</span>
              </li>
            </ul>
          </div>
        </div>
      </section>

      <!-- Cartões claros com barras de progresso -->
      <section class="grid gap-6 lg:grid-cols-2">
        <div class="rounded-[28px] border border-[#2f5d45]/10 bg-white/85 p-7 shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md">
          <h2 class="text-lg font-bold tracking-tight text-[#1f2f27]">Eficiência por turno</h2>
          <p class="text-sm text-slate-400">Aproveitamento do tempo produtivo</p>
          <ul class="mt-6 space-y-5">
            <li v-for="t in eficienciaTurno" :key="t.nome">
              <div class="mb-1.5 flex items-center justify-between text-sm">
                <span class="font-medium text-[#1f2f27]">{{ t.nome }}</span>
                <span class="tabular-nums text-slate-500">{{ t.valor }}%</span>
              </div>
              <div class="h-2.5 overflow-hidden rounded-full bg-[#e3e8e5]">
                <div class="h-full rounded-full bg-[#2f5d45]" :style="{ width: t.valor + '%' }"></div>
              </div>
            </li>
          </ul>
        </div>

        <div class="rounded-[28px] border border-[#2f5d45]/10 bg-white/85 p-7 shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md">
          <h2 class="text-lg font-bold tracking-tight text-[#1f2f27]">Perdas por causa</h2>
          <p class="text-sm text-slate-400">Onde está a taxa de {{ pct(totalPerdas) }} de erros e perdas</p>
          <ul class="mt-6 space-y-5">
            <li v-for="p in perdasCausa" :key="p.nome">
              <div class="mb-1.5 flex items-center justify-between text-sm">
                <span class="font-medium text-[#1f2f27]">{{ p.nome }}</span>
                <span class="tabular-nums text-slate-500">{{ pct(p.valor) }}</span>
              </div>
              <div class="h-2.5 overflow-hidden rounded-full bg-[#e3e8e5]">
                <div class="h-full rounded-full bg-[#4d8a63]" :style="{ width: (p.valor / totalPerdas) * 100 + '%' }"></div>
              </div>
            </li>
          </ul>
        </div>
      </section>
    </div>
  </AuthenticatedLayout>
</template>

<style scoped>
.cti-painel {
  background: #2d3f38;
}
.cti-painel::before {
  content: '';
  position: absolute;
  inset: 0 0 auto 0;
  height: 2px;
  background: linear-gradient(90deg, transparent, #34d399, transparent);
}
</style>