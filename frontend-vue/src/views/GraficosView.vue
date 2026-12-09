<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUploadStore } from '../stores/uploadStore.js'
import AuthenticatedLayout from '../layouts/AuthenticatedLayout.vue'
import { normalizeSegmentLabel } from '../utils/textNormalization.js'

const router = useRouter()
const store = useUploadStore()
const voltar = () => (window.history.length > 1 ? router.back() : router.push('/dashboard'))
onMounted(() => { if (!store.dadosPlanilha.length) store.carregarClientes().catch(() => {}) })

const dados = computed(() => store.dadosPlanilha)
const countBy = (key) => dados.value.reduce((result, row) => {
  const rawValue = String(row[key] || 'Não informado').trim() || 'Não informado'
  const value = key === 'segmento' ? normalizeSegmentLabel(rawValue) : rawValue
  result[value] = (result[value] || 0) + 1
  return result
}, {})
const segmentos = computed(() => countBy('segmento'))
const servicos = computed(() => dados.value.flatMap((row) => String(row.servicosContratados || row.servicos_contratados || '').split(/[;,]/).map((service) => service.trim()).filter(Boolean)).reduce((result, service) => {
  result[service] = (result[service] || 0) + 1
  return result
}, {}))
const niveis = computed(() => countBy('nivel_cliente'))
const totalServicos = computed(() => Object.values(servicos.value).reduce((sum, count) => sum + count, 0))
const metricas = computed(() => [
  { rotulo: 'Clientes na base', valor: dados.value.length.toLocaleString('pt-BR'), variacao: '', bom: true, nota: 'registros importados' },
  { rotulo: 'Serviços contratados', valor: totalServicos.value.toLocaleString('pt-BR'), variacao: '', bom: true, nota: 'contratações registradas' },
  { rotulo: 'Segmentos identificados', valor: Object.keys(segmentos.value).length.toLocaleString('pt-BR'), variacao: '', bom: true, nota: 'na base atual' }
])

const cores = ['#2f5d45', '#6b7a73', '#929f98', '#b4beb8', '#cfd6d2', '#4d8a63', '#6ee7b7']
const pctDe = (count, total) => total ? (count / total) * 100 : 0
const dias = computed(() => Object.keys(segmentos.value).slice(0, 7).length ? Object.keys(segmentos.value).slice(0, 7) : ['Sem dados'])
const executado = computed(() => dias.value.map((name) => pctDe(segmentos.value[name] || 0, dados.value.length)))
const planejado = executado

/* ------------------------- Gráfico de linha (SVG) ------------------------- */
const W = 600
const H = 230
const margemE = 24
const margemD = 24
const margemT = 24
const margemB = 34
const passo = computed(() => (W - margemE - margemD) / Math.max(dias.value.length - 1, 1))
const px = (i) => margemE + i * passo.value
const py = (v) => margemT + (H - margemT - margemB) * (1 - v / 100)

const pontos = computed(() => executado.value.map((v, i) => ({ x: px(i), y: py(v) })))
const linha = computed(() => pontos.value.reduce((d, p, i, arr) => {
  if (i === 0) return `M ${p.x},${p.y}`
  const a = arr[i - 1]
  const meio = (a.x + p.x) / 2
  return `${d} C ${meio},${a.y} ${meio},${p.y} ${p.x},${p.y}`
}, ''))
const area = computed(() => pontos.value.length ? `${linha.value} L ${pontos.value[pontos.value.length - 1].x},${H - margemB} L ${pontos.value[0].x},${H - margemB} Z` : '')
const barras = computed(() => planejado.value.map((v, i) => ({ x: px(i) - 17, y: py(v), h: H - margemB - py(v) })))
const grade = [0, 25, 50, 75, 100].map((v) => py(v))

/* ------------------------- Rosca (SVG) ------------------------- */
const producaoLinhas = computed(() => Object.entries(servicos.value).map(([nome, count], index) => ({ nome, pct: pctDe(count, totalServicos.value), cor: cores[index % cores.length] })))
const raio = 70
const circunferencia = 2 * Math.PI * raio
const fatias = computed(() => {
  let acumulado = 0
  return producaoLinhas.value.map((service) => {
    const tamanho = (service.pct / 100) * circunferencia
    const fatia = { ...service, dash: `${Math.max(tamanho - 4, 0)} ${circunferencia}`, offset: -acumulado }
    acumulado += tamanho
    return fatia
  })
})

/* ------------------------- Barras de progresso ------------------------- */
const eficienciaTurno = computed(() => Object.entries(niveis.value).map(([nome, count]) => ({ nome: `Nível ${nome}`, valor: pctDe(count, dados.value.length) })))
const perdasCausa = computed(() => Object.entries(segmentos.value).map(([nome, count]) => ({ nome, valor: pctDe(count, dados.value.length) })))
const totalPerdas = 100
const pct = (v) => `${Number(v || 0).toLocaleString('pt-BR', { maximumFractionDigits: 1 })}%`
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
          Visualização da distribuição de clientes e serviços contratados.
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
                v-if="m.variacao"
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
              <h2 class="mt-2 text-2xl font-bold tracking-tight">Clientes por segmento</h2>
              <p class="mt-1 text-sm text-white/60">Participação de cada segmento na base importada</p>
            </div>
            <div class="flex items-center gap-1.5 text-xs text-white/70">
              <span class="h-0.5 w-4 rounded bg-[#6ee7b7]"></span>
              Participação
            </div>
          </div>

          <div class="relative mt-6 h-[300px] w-full">
            <svg :viewBox="`0 0 ${W} ${H}`" class="absolute inset-0 h-full w-full overflow-visible" preserveAspectRatio="none" role="img" aria-label="Distribuição de clientes por segmento">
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

            <!-- Segmentos -->
            <text v-for="(d, i) in dias" :key="d" :x="px(i)" :y="H - 10" text-anchor="middle" font-size="11" fill="#7fb69a">{{ d }}</text>
            </svg>
          </div>
        </div>

        <!-- Rosca: efeito vidro, em tons de cinza-esverdeado -->
        <div class="flex flex-col rounded-[28px] border border-white/60 bg-[#8d9b94]/20 p-7 shadow-[inset_0_1px_0_rgba(255,255,255,0.7),0_12px_40px_rgba(47,93,69,0.1)] backdrop-blur-xl lg:col-span-5">
          <div>
            <h2 class="text-lg font-bold tracking-tight text-[#1f2f27]">Serviços contratados</h2>
            <p class="text-sm text-slate-400">Participação de cada serviço nos contratos registrados</p>
          </div>

          <div class="mt-4 flex flex-1 flex-col items-center justify-center gap-6 sm:flex-row">
            <div class="relative h-[170px] w-[170px] shrink-0">
              <svg viewBox="0 0 200 200" class="h-full w-full" role="img" aria-label="Participação dos serviços contratados">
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
                <span class="text-xl font-semibold text-[#1f2f27]">{{ totalServicos.toLocaleString('pt-BR') }}</span>
                <span class="text-xs font-light text-slate-400">contratos</span>
              </div>
            </div>

            <ul class="min-w-[130px] space-y-2.5 text-sm">
              <li v-for="s in producaoLinhas" :key="s.nome" class="flex items-center gap-2.5">
                <span class="h-2.5 w-2.5 shrink-0 rounded-full" :style="{ background: s.cor }"></span>
                <span class="font-light text-slate-600">{{ s.nome }}</span>
                <span class="ml-auto pl-3 tabular-nums text-slate-400">{{ pct(s.pct) }}</span>
              </li>
            </ul>
          </div>
        </div>
      </section>

      <!-- Cartões claros com barras de progresso -->
      <section class="grid gap-6 lg:grid-cols-2">
        <div class="rounded-[28px] border border-[#2f5d45]/10 bg-white/85 p-7 shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md">
          <h2 class="text-lg font-bold tracking-tight text-[#1f2f27]">Clientes por nível</h2>
          <p class="text-sm text-slate-400">Percentual da base em cada classificação</p>
          <ul class="mt-6 space-y-5">
            <li v-for="t in eficienciaTurno" :key="t.nome">
              <div class="mb-1.5 flex items-center justify-between text-sm">
                <span class="font-medium text-[#1f2f27]">{{ t.nome }}</span>
                <span class="tabular-nums text-slate-500">{{ pct(t.valor) }}</span>
              </div>
              <div class="h-2.5 overflow-hidden rounded-full bg-[#e3e8e5]">
                <div class="h-full rounded-full bg-[#2f5d45]" :style="{ width: t.valor + '%' }"></div>
              </div>
            </li>
          </ul>
        </div>

        <div class="rounded-[28px] border border-[#2f5d45]/10 bg-white/85 p-7 shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md">
          <h2 class="text-lg font-bold tracking-tight text-[#1f2f27]">Clientes por segmento</h2>
          <p class="text-sm text-slate-400">Distribuição da base ({{ pct(totalPerdas) }} no total)</p>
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
