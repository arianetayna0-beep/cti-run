<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUploadStore } from '../stores/uploadStore'
import api from '../services/api.js'
import AuthenticatedLayout from '../layouts/AuthenticatedLayout.vue'
import { Chart as ChartJS, Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale, ArcElement, PointElement, LineElement, Filler } from 'chart.js'
import { Line, Doughnut } from 'vue-chartjs'

ChartJS.register(Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale, ArcElement, PointElement, LineElement, Filler)

const uploadStore = useUploadStore()
const router = useRouter()

const voltar = () => (window.history.length > 1 ? router.back() : router.push('/'))

/* ------------------------------------------------------------------ */
/* Identidade visual (mesma da home e do login)                        */
/* Se você tiver os hex exatos da home, troque aqui e no bloco <style> */
/* ------------------------------------------------------------------ */
const cor = {
  floresta: '#2f5d45',   // botão "Entrar", logo
  sage: '#4d8a63',       // "RUN", destaques
  menta: '#6ee7b7',      // detalhes no painel escuro
  painel: '#2a3a35'      // painel escuro de gráfico
}

/* ------------------------------ Helpers ------------------------------ */
const brl = (v) => Number(v || 0).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
const brlCompacto = (v) =>
  Number(v || 0).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL', notation: 'compact', maximumFractionDigits: 1 })

const nomeCliente = (item, i) => item.nome || item.cliente || `Cliente ${i + 1}`
const faturamentoDe = (item) => parseFloat(item.faturamento_anual) || 0

// Normalização para unificar categorias repetidas
const normalizeSegment = (str) => {
  if (!str) return 'OUTROS'
  const upper = String(str).trim().toUpperCase()
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')

  if (upper.includes('IND')) return 'Indústria'
  if (upper.includes('COMER')) return 'Comércio'
  if (upper.includes('SERV')) return 'Serviços'
  if (upper.includes('TEC')) return 'Tecnologia'
  if (upper.includes('SAU')) return 'Saúde'
  if (upper.includes('EDU')) return 'Educação'
  return upper.charAt(0) + upper.slice(1).toLowerCase()
}

const segmentoDe = (item) => normalizeSegment(item.segmento || item.ramo || item.categoria || 'Outros')

/* ------------------------------ Métricas reativas ------------------------------ */
const dados = computed(() => uploadStore.dadosPlanilha || [])
const temDados = computed(() => dados.value.length > 0)
const totalClientes = computed(() => dados.value.length)

const faturamentoMedio = computed(() => {
  if (!temDados.value) return 0
  const soma = dados.value.reduce((acc, item) => acc + faturamentoDe(item), 0)
  return soma / dados.value.length
})

const clientesNivelA = computed(() =>
  dados.value.filter(item => String(item.nivel_cliente || '').trim().toUpperCase() === 'A').length
)

const servicosAtivos = computed(() => {
  let total = 0
  dados.value.forEach(item => {
    if (item.servicos_contratados) {
      total += String(item.servicos_contratados).split(';').filter(s => s.trim()).length
    }
  })
  return total
})

const estatisticas = computed(() => [
  { rotulo: 'Total de clientes', valor: totalClientes.value, nota: 'na base atual', destaque: false },
  { rotulo: 'Faturamento médio', valor: brl(faturamentoMedio.value), nota: 'média anual por cliente', destaque: false },
  { rotulo: 'Serviços ativos', valor: servicosAtivos.value, nota: 'contratos vigentes', destaque: false },
  { rotulo: 'Clientes nível A', valor: clientesNivelA.value, nota: 'prioridade máxima', destaque: true }
])

/* ------------------------------ Top clientes ------------------------------ */
const topClientes = computed(() =>
  dados.value
    .map((item, i) => ({
      nome: nomeCliente(item, i),
      segmento: segmentoDe(item),
      nivel: String(item.nivel_cliente || '-').trim().toUpperCase(),
      faturamento: faturamentoDe(item)
    }))
    .sort((a, b) => b.faturamento - a.faturamento)
)

const rankingTabela = computed(() => topClientes.value.slice(0, 5))

const classeNivel = (nivel) => {
  if (nivel === 'A') return 'bg-[#2f5d45] text-white'
  if (nivel === 'B') return 'bg-[#dcebe2] text-[#2f5d45]'
  return 'bg-slate-100 text-slate-500'
}

/* ------------------------------ Gráficos ------------------------------ */
// Tons de cinza-esverdeado; só o maior segmento leva o verde da marca
const coresSegmento = ['#2f5d45', '#6b7a73', '#929f98', '#b4beb8', '#cfd6d2', '#e3e8e5']

const segmentos = computed(() => {
  const contagem = {}
  dados.value.forEach(item => {
    const seg = segmentoDe(item)
    contagem[seg] = (contagem[seg] || 0) + 1
  })
  return Object.entries(contagem)
    .sort((a, b) => b[1] - a[1])
    .map(([nome, qtd], i) => ({
      nome,
      qtd,
      pct: Math.round((qtd / dados.value.length) * 100),
      cor: coresSegmento[i % coresSegmento.length]
    }))
})

const dadosGraficoSegmento = computed(() => ({
  labels: segmentos.value.map(s => s.nome),
  datasets: [
    {
      data: segmentos.value.map(s => s.qtd),
      backgroundColor: segmentos.value.map(s => s.cor),
      borderWidth: 0,
      hoverOffset: 4
    }
  ]
}))

// Do menor para o maior: a curva sobe e termina na conta de maior receita, como na home
const dadosGraficoFaturamento = computed(() => {
  const top = topClientes.value.slice(0, 10).reverse()
  return {
    labels: top.map(c => c.nome),
    datasets: [
      {
        label: 'Faturamento anual',
        data: top.map(c => c.faturamento),
        borderColor: '#e6fbf0',
        borderWidth: 2.5,
        tension: 0.4,
        fill: true,
        backgroundColor: (ctx) => {
          const area = ctx.chart.chartArea
          if (!area) return 'rgba(110, 231, 183, 0.2)'
          const g = ctx.chart.ctx.createLinearGradient(0, area.top, 0, area.bottom)
          g.addColorStop(0, 'rgba(110, 231, 183, 0.32)')
          g.addColorStop(1, 'rgba(110, 231, 183, 0)')
          return g
        },
        pointRadius: 4,
        pointHoverRadius: 6,
        pointBackgroundColor: '#ecfff6',
        pointBorderColor: '#6ee7b7',
        pointBorderWidth: 2
      }
    ]
  }
})

// Brilho na linha e halo nos pontos (efeito do gráfico da home)
const brilhoLinha = {
  id: 'brilhoLinha',
  beforeDatasetsDraw(chart) {
    const pontos = chart.getDatasetMeta(0).data
    const ctx = chart.ctx
    pontos.forEach((p, i) => {
      const ultimo = i === pontos.length - 1
      ctx.save()
      ctx.fillStyle = `rgba(110, 231, 183, ${ultimo ? 0.28 : 0.16})`
      ctx.beginPath()
      ctx.arc(p.x, p.y, ultimo ? 13 : 10, 0, Math.PI * 2)
      ctx.fill()
      ctx.restore()
    })
  },
  beforeDatasetDraw(chart) {
    chart.ctx.save()
    chart.ctx.shadowColor = 'rgba(110, 231, 183, 0.5)'
    chart.ctx.shadowBlur = 12
  },
  afterDatasetDraw(chart) {
    chart.ctx.restore()
  }
}

const fonte = { family: 'Inter, system-ui, sans-serif', size: 12 }

const opcoesLinha = {
  responsive: true,
  maintainAspectRatio: false,
  layout: { padding: { top: 10, right: 8 } },
  plugins: {
    legend: { display: false },
    tooltip: {
      backgroundColor: '#f7f9f7',
      titleColor: '#1f2f27',
      bodyColor: '#2f5d45',
      padding: 12,
      cornerRadius: 12,
      displayColors: false,
      callbacks: { label: (ctx) => brl(ctx.parsed.y) }
    }
  },
  scales: {
    x: {
      offset: true,
      ticks: {
        color: '#7fb69a',
        font: fonte,
        maxRotation: 0,
        // só a primeira palavra, em maiúsculas, como "SEG, TER, QUA" da home
        callback(valor) {
          return String(this.getLabelForValue(valor)).split(' ')[0].toUpperCase()
        }
      },
      grid: { display: false },
      border: { color: 'rgba(255,255,255,0.1)' }
    },
    y: {
      beginAtZero: true,
      grace: '10%',
      ticks: { display: false },
      grid: { color: 'rgba(255,255,255,0.08)', borderDash: [3, 4] },
      border: { display: false }
    }
  }
}

const opcoesRosca = {
  responsive: true,
  maintainAspectRatio: false,
  cutout: '74%',
  spacing: 3,
  plugins: {
    legend: { display: false },
    tooltip: {
      backgroundColor: '#2d3f38',
      padding: 10,
      cornerRadius: 10,
      callbacks: { label: (ctx) => ` ${ctx.label}: ${ctx.parsed} cliente(s)` }
    }
  }
}

const baixarPDF = () => window.print()

onMounted(() => {
  uploadStore.carregarClientes().catch(() => {})
  api.get('/api/analise/ultima').then(({ data }) => {
    if (data) localStorage.setItem('analise_cti', JSON.stringify(data))
  }).catch(() => {})
})
</script>

<template>
  <AuthenticatedLayout active="dashboard">
    <div class="space-y-7 p-6 lg:p-10">
      <!-- Cabeçalho -->
      <header class="flex flex-col gap-5 md:flex-row md:items-end md:justify-between">
        <div>
          <div class="mb-4 flex items-center gap-3 print:hidden">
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
            <span class="h-2 w-2 rounded-full" :class="temDados ? 'bg-[#4d8a63]' : 'bg-slate-300'"></span>
            {{ temDados ? 'Planilha sincronizada' : 'Aguardando planilha' }}
          </span>
          </div>
          <h1 class="text-3xl font-bold tracking-tight text-[#1f2f27] lg:text-4xl">Visão geral do negócio</h1>
          <p class="mt-1.5 max-w-xl text-[15px] text-slate-500">
            Os indicadores abaixo vêm direto das planilhas que você importou.
          </p>
        </div>

        <div class="flex items-center gap-3 print:hidden">
          <button
            type="button"
            @click="baixarPDF"
            class="inline-flex items-center gap-2 rounded-xl border border-[#2f5d45]/15 bg-white px-4 py-2.5 text-sm font-semibold text-[#2f5d45] shadow-sm transition-colors hover:bg-[#f1f6f2] focus-visible:outline focus-visible:outline-2 focus-visible:outline-[#4d8a63]"
          >
            <svg viewBox="0 0 24 24" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" /><path d="M7 10l5 5 5-5" /><path d="M12 15V3" />
            </svg>
            Exportar PDF
          </button>

          <router-link
            to="/upload"
            class="inline-flex items-center gap-2 rounded-xl bg-[#2f5d45] px-5 py-2.5 text-sm font-semibold text-white shadow-md shadow-[#2f5d45]/25 transition-colors hover:bg-[#274e3a] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#4d8a63]"
          >
            Importar planilha
            <svg viewBox="0 0 24 24" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M5 12h14" /><path d="M13 6l6 6-6 6" />
            </svg>
          </router-link>
        </div>
      </header>

      <!-- INDICADORES: um único cartão, divididos por linhas finas -->
      <section class="overflow-hidden rounded-3xl border border-[#2f5d45]/10 bg-white/85 shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md">
        <dl class="grid grid-cols-2 lg:grid-cols-4">
          <div
            v-for="(e, i) in estatisticas"
            :key="e.rotulo"
            class="p-6 lg:p-7"
            :class="[
              i % 2 === 1 ? 'border-l border-[#2f5d45]/10' : '',
              i > 1 ? 'border-t border-[#2f5d45]/10 lg:border-t-0' : '',
              i > 0 ? 'lg:border-l lg:border-[#2f5d45]/10' : ''
            ]"
          >
            <dt class="text-sm font-medium text-slate-500">{{ e.rotulo }}</dt>
            <dd
              class="mt-2 truncate text-3xl font-semibold tracking-tight lg:text-[2rem]"
              :class="e.destaque ? 'text-[#4d8a63]' : 'text-[#1f2f27]'"
            >
              {{ e.valor }}
            </dd>
            <p class="mt-1 text-xs text-slate-400">{{ e.nota }}</p>
          </div>
        </dl>
      </section>

      <!-- GRÁFICOS -->
      <section class="grid gap-6 lg:grid-cols-12">
        <!-- Painel escuro (o mesmo da home): é o destaque da tela -->
        <div class="cti-painel relative overflow-hidden rounded-[28px] p-7 text-white shadow-[0_24px_60px_rgba(31,61,46,0.28)] lg:col-span-7">
          <div class="flex flex-wrap items-start justify-between gap-3">
            <div>
              <p class="flex items-center gap-2 text-sm font-medium text-[#6ee7b7]">
                <span class="h-2 w-2 rounded-full bg-[#6ee7b7]"></span>
                Painel de análise
              </p>
              <h2 class="mt-2 text-2xl font-bold tracking-tight">Faturamento por cliente</h2>
            </div>
            <span class="rounded-xl border border-[#34d399]/40 bg-[#34d399]/15 px-4 py-2 text-sm text-[#6ee7b7]">
              10 maiores contas • anual
            </span>
          </div>

          <div class="relative mt-6 h-[300px] w-full">
            <Line v-if="temDados" :data="dadosGraficoFaturamento" :options="opcoesLinha" :plugins="[brilhoLinha]" />
            <div v-else class="flex h-full flex-col items-center justify-center text-center">
              <p class="text-base font-semibold">Nenhum dado para mostrar ainda</p>
              <p class="mt-1 max-w-xs text-sm text-white/60">Importe uma planilha de clientes e o gráfico aparece aqui na hora.</p>
              <router-link to="/upload" class="mt-5 rounded-xl bg-[#6ee7b7] px-5 py-2.5 text-sm font-semibold text-[#1f3d2e] transition-colors hover:bg-[#8ff0c8]">
                Importar planilha
              </router-link>
            </div>
          </div>
        </div>

        <!-- Rosca: menor, em tons de cinza-esverdeado -->
        <div class="flex flex-col rounded-[28px] border border-white/60 bg-[#8d9b94]/20 p-7 shadow-[inset_0_1px_0_rgba(255,255,255,0.7),0_12px_40px_rgba(47,93,69,0.1)] backdrop-blur-xl lg:col-span-5">
          <div>
            <h2 class="text-lg font-bold tracking-tight text-[#1f2f27]">Distribuição por segmento</h2>
            <p class="text-sm text-slate-400">Setores de atuação dos seus clientes</p>
          </div>

          <div v-if="temDados" class="mt-4 flex flex-1 items-center justify-center gap-8">
            <div class="relative h-[170px] w-[170px] shrink-0">
              <Doughnut :data="dadosGraficoSegmento" :options="opcoesRosca" />
              <div class="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
                <span class="text-2xl font-semibold text-[#1f2f27]">{{ totalClientes }}</span>
                <span class="text-xs font-light text-slate-400">clientes</span>
              </div>
            </div>
            <ul class="min-w-[130px] space-y-2.5 text-sm">
              <li v-for="s in segmentos" :key="s.nome" class="flex items-center gap-2.5">
                <span class="h-2.5 w-2.5 shrink-0 rounded-full" :style="{ background: s.cor }"></span>
                <span class="font-light text-slate-600">{{ s.nome }}</span>
                <span class="ml-auto pl-3 tabular-nums text-slate-400">{{ s.pct }}%</span>
              </li>
            </ul>
          </div>
          <div v-else class="flex flex-1 items-center justify-center text-center text-sm text-slate-400">
            Os segmentos aparecem depois da primeira importação.
          </div>
        </div>
      </section>

      <!-- RANKING -->
      <section v-if="temDados" class="rounded-[28px] border border-[#2f5d45]/10 bg-white/85 p-7 shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md">
        <div class="mb-5 flex items-end justify-between">
          <div>
            <h2 class="text-lg font-bold tracking-tight text-[#1f2f27]">Principais clientes</h2>
            <p class="text-sm text-slate-400">Ordenados por faturamento anual</p>
          </div>
          <router-link to="/relatorios" class="text-sm font-semibold text-[#2f5d45] hover:text-[#4d8a63] print:hidden">Ver relatório completo</router-link>
        </div>

        <div class="overflow-x-auto">
          <table class="w-full min-w-[520px] text-left text-sm">
            <thead>
              <tr class="border-b border-[#2f5d45]/10 text-xs text-slate-400">
                <th class="pb-3 font-normal">Cliente</th>
                <th class="pb-3 font-normal">Segmento</th>
                <th class="pb-3 font-normal">Nível</th>
                <th class="pb-3 text-right font-normal">Faturamento anual</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#2f5d45]/5">
              <tr v-for="c in rankingTabela" :key="c.nome" class="transition-colors hover:bg-[#f1f6f2]/70">
                <td class="py-3 pr-4 font-medium text-[#1f2f27]">{{ c.nome }}</td>
                <td class="py-3 pr-4 font-light text-slate-500">{{ c.segmento }}</td>
                <td class="py-3 pr-4">
                  <span class="inline-flex min-w-[28px] justify-center rounded-lg px-2 py-0.5 text-xs font-bold" :class="classeNivel(c.nivel)">{{ c.nivel }}</span>
                </td>
                <td class="py-3 text-right font-normal tabular-nums text-[#1f2f27]">{{ brl(c.faturamento) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </div>
  </AuthenticatedLayout>
</template>

<style scoped>
/* Painel escuro com filete verde no topo, como na home */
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
