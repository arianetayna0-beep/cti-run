<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import * as XLSX from 'xlsx'
import api from '../services/api.js'
import { useUploadStore } from '../stores/uploadStore.js'
import AuthenticatedLayout from '../layouts/AuthenticatedLayout.vue'

const store = useUploadStore()
const router = useRouter()

const voltar = () => (window.history.length > 1 ? router.back() : router.push('/dashboard'))

const filtros = ['Todos', 'Produção', 'Desempenho', 'Insumos', 'Gestão']
const filtroAtivo = ref('Todos')
const busca = ref('')
const buscaCliente = ref('')
const analise = ref(null)

try {
  analise.value = JSON.parse(localStorage.getItem('analise_cti') || 'null')
} catch {
  analise.value = null
}

const brl = (value) => value === null || value === undefined
  ? 'Não disponível'
  : Number(value).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })

const clientesFiltrados = computed(() => {
  const termo = buscaCliente.value.trim().toLocaleLowerCase('pt-BR')
  if (!termo) return store.dadosPlanilha
  return store.dadosPlanilha.filter((cliente) => [
    cliente.codigoCTI,
    cliente.nome,
    cliente.segmento,
    cliente.nivel,
    cliente.servicosContratados
  ].some((value) => String(value || '').toLocaleLowerCase('pt-BR').includes(termo)))
})

const resumoEstatistico = computed(() => [
  { rotulo: 'Registros analisados', valor: analise.value?.registros ?? store.totalRecords },
  { rotulo: 'Faturamento médio', valor: brl(analise.value?.faturamento?.media) },
  { rotulo: 'Mediana', valor: brl(analise.value?.faturamento?.mediana) },
  { rotulo: 'Desvio padrão', valor: brl(analise.value?.faturamento?.desvio_padrao) }
])

const relatorios = computed(() => store.hasData ? [{
  id: store.fileName || 'relatorio-cti',
  nome: `Relatório de clientes — ${store.fileName || 'base atual'}`,
  tipo: 'Gestão',
  data: new Date().toLocaleDateString('pt-BR'),
  status: 'Concluído',
  tamanho: `${Math.max(1, Math.round(JSON.stringify(store.dadosPlanilha).length / 1024))} KB`
}] : [])

const relatoriosFiltrados = computed(() => {
  const termo = busca.value.trim().toLowerCase()
  return relatorios.value.filter(
    (r) =>
      (filtroAtivo.value === 'Todos' || r.tipo === filtroAtivo.value) &&
      (!termo || r.nome.toLowerCase().includes(termo))
  )
})

const metricas = computed(() => [
  { rotulo: 'Total de registros', valor: store.totalRecords, nota: 'linhas lidas da planilha', cor: 'text-[#1f2f27]' },
  { rotulo: 'Registros válidos', valor: store.validRecords?.length ?? 0, nota: 'passaram nas validações', cor: 'text-[#4d8a63]' },
  { rotulo: 'Registros com erro', valor: store.invalidCount, nota: 'precisam de correção', cor: 'text-red-500' },
  { rotulo: 'Taxa de sucesso', valor: `${store.successRate}%`, nota: 'de registros válidos', cor: 'text-[#4d8a63]' }
])

function exportarRelatorio() {
  if (!store.dadosPlanilha.length) return
  const workbook = XLSX.utils.book_new()
  const resumo = [
    { Indicador: 'Clientes', Valor: store.dadosPlanilha.length },
    { Indicador: 'Serviços contratados', Valor: store.dadosPlanilha.reduce((total, row) => total + String(row.servicosContratados || row.servicos_contratados || '').split(/[;,]/).filter((service) => service.trim()).length, 0) },
    { Indicador: 'Gerado em', Valor: new Date().toLocaleString('pt-BR') }
  ]
  XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(resumo), 'Resumo')
  XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(store.dadosPlanilha), 'Clientes')
  if (analise.value?.por_segmento?.length) {
    XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(analise.value.por_segmento), 'Por segmento')
  }
  if (analise.value?.por_nivel?.length) {
    XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(analise.value.por_nivel), 'Por nível')
  }
  if (analise.value?.testes?.length) {
    XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(analise.value.testes), 'Testes estatísticos')
  }
  if (analise.value?.insights?.length) {
    XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(analise.value.insights.map((texto) => ({ Insight: texto }))), 'Insights')
  }
  XLSX.writeFile(workbook, 'relatorio-cti-insights.xlsx')
}

onMounted(async () => {
  try {
    if (!store.hasData) await store.carregarClientes()
    const { data } = await api.get('/api/analise/ultima')
    if (data) {
      analise.value = data
      localStorage.setItem('analise_cti', JSON.stringify(data))
    }
  } catch {
    // Os dados salvos localmente continuam visíveis se o backend estiver temporariamente indisponível.
  }
})
</script>

<template>
  <AuthenticatedLayout active="relatorios">
    <div class="relative space-y-7 p-6 lg:p-10">
      <!-- Cabeçalho (igual ao do Dashboard) -->
      <header class="flex flex-col gap-5 md:flex-row md:items-end md:justify-between">
        <div>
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
              <span class="h-2 w-2 rounded-full" :class="store.hasData ? 'bg-[#4d8a63]' : 'bg-slate-300'"></span>
              {{ store.hasData ? 'Validação ativa' : 'Aguardando planilha' }}
            </span>
          </div>
          <h1 class="text-3xl font-bold tracking-tight text-[#1f2f27] lg:text-4xl">Relatórios gerenciais</h1>
          <p class="mt-1.5 max-w-xl text-[15px] text-slate-500">
            Acesse, filtre e exporte os relatórios gerados pelas planilhas.
          </p>
        </div>

        <router-link
          to="/upload"
          class="inline-flex items-center gap-2 self-start rounded-xl bg-[#2f5d45] px-5 py-2.5 text-sm font-semibold text-white shadow-md shadow-[#2f5d45]/25 transition-colors hover:bg-[#274e3a] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#4d8a63] md:self-auto"
        >
          Nova importação
          <svg viewBox="0 0 24 24" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M5 12h14" /><path d="M13 6l6 6-6 6" />
          </svg>
        </router-link>
      </header>

      <!-- SEM PLANILHA: convite para importar -->
      <section
        v-if="!store.hasData"
        class="flex flex-col items-center rounded-[28px] border border-[#2f5d45]/10 bg-white/85 px-6 py-10 text-center shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md"
      >
        <div class="mb-4 flex h-12 w-12 items-center justify-center rounded-2xl bg-[#2f5d45] text-white shadow-md shadow-[#2f5d45]/25">
          <svg viewBox="0 0 24 24" class="h-6 w-6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" /><path d="M17 8l-5-5-5 5" /><path d="M12 3v12" />
          </svg>
        </div>
        <h2 class="text-lg font-bold tracking-tight text-[#1f2f27]">Nenhuma planilha analisada ainda</h2>
        <p class="mt-1 max-w-sm text-sm text-slate-400">Importe uma planilha e a validação dos registros aparece aqui.</p>
      </section>

      <!-- VALIDAÇÃO DA PLANILHA (aparece quando há dados) -->
      <template v-if="store.hasData">
        <!-- Arquivo atual -->
        <section class="flex flex-col gap-3 rounded-3xl border border-[#2f5d45]/10 bg-white/85 p-5 shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md sm:flex-row sm:items-center sm:justify-between lg:px-7">
          <div class="flex min-w-0 items-center gap-3">
            <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-[#2f5d45]/10 text-[#2f5d45]">
              <svg viewBox="0 0 24 24" class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><path d="M14 2v6h6" />
              </svg>
            </div>
            <div class="min-w-0">
              <p class="text-xs text-slate-400">Arquivo analisado</p>
              <p class="truncate text-sm font-semibold text-[#1f2f27]">{{ store.fileName }}</p>
            </div>
          </div>
          <button
            type="button"
            @click="exportarRelatorio"
            class="rounded-xl border border-red-200 bg-white px-4 py-2 text-sm font-semibold text-red-500 shadow-sm transition-colors hover:bg-red-50"
          >
            Baixar relatório Excel
          </button>
        </section>

        <!-- Métricas: um único cartão, divididas por linhas finas -->
        <section class="overflow-hidden rounded-3xl border border-[#2f5d45]/10 bg-white/85 shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md">
          <dl class="grid grid-cols-2 lg:grid-cols-4">
            <div
              v-for="(m, i) in metricas"
              :key="m.rotulo"
              class="p-6 lg:p-7"
              :class="[
                i % 2 === 1 ? 'border-l border-[#2f5d45]/10' : '',
                i > 1 ? 'border-t border-[#2f5d45]/10 lg:border-t-0' : '',
                i > 0 ? 'lg:border-l lg:border-[#2f5d45]/10' : ''
              ]"
            >
              <dt class="text-sm font-medium text-slate-500">{{ m.rotulo }}</dt>
              <dd class="mt-2 truncate text-3xl font-semibold tracking-tight lg:text-[2rem]" :class="m.cor">{{ m.valor }}</dd>
              <p class="mt-1 text-xs text-slate-400">{{ m.nota }}</p>
            </div>
          </dl>
        </section>

        <!-- Painel escuro: ocorrências detectadas (destaque da tela, como no Dashboard) -->
        <section class="cti-painel relative overflow-hidden rounded-[28px] p-7 text-white shadow-[0_24px_60px_rgba(31,61,46,0.28)]">
          <p class="flex items-center gap-2 text-sm font-medium text-[#6ee7b7]">
            <span class="h-2 w-2 rounded-full bg-[#6ee7b7]"></span>
            Painel de validação
          </p>
          <h2 class="mt-2 text-2xl font-bold tracking-tight">Ocorrências e inconsistências detectadas</h2>

          <div
            v-if="store.errorRecords.length === 0"
            class="mt-6 rounded-2xl border border-[#34d399]/30 bg-[#34d399]/10 p-5 text-center text-sm text-[#6ee7b7]"
          >
            Nenhum erro encontrado. Todos os registros da planilha passaram nas validações.
          </div>

          <div v-else class="mt-6 max-h-72 overflow-auto rounded-2xl border border-white/10">
            <table class="w-full min-w-[480px] border-collapse text-left text-sm">
              <thead>
                <tr class="sticky top-0 bg-[#2d3f38] text-xs text-white/60">
                  <th class="px-4 py-3 font-medium">Linha</th>
                  <th class="px-4 py-3 font-medium">Campo</th>
                  <th class="px-4 py-3 font-medium">Descrição do problema</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-white/10">
                <tr v-for="(err, index) in store.errorRecords" :key="index" class="transition-colors hover:bg-white/5">
                  <td class="px-4 py-3 font-mono text-[#6ee7b7]">Linha {{ err.row }}</td>
                  <td class="px-4 py-3 font-medium">{{ err.field }}</td>
                  <td class="px-4 py-3 text-red-300">{{ err.message }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>
      </template>

      <template v-if="store.hasData && analise">
        <section class="overflow-hidden rounded-3xl border border-[#2f5d45]/10 bg-white/85 shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md">
          <div class="border-b border-[#2f5d45]/10 px-6 py-5 lg:px-7">
            <p class="text-xs font-semibold uppercase tracking-wider text-[#4d8a63]">Resultado da análise</p>
            <h2 class="mt-1 text-xl font-bold text-[#1f2f27]">Estatísticas do faturamento</h2>
          </div>
          <dl class="grid grid-cols-2 lg:grid-cols-4">
            <div
              v-for="(item, index) in resumoEstatistico"
              :key="item.rotulo"
              class="p-6"
              :class="index ? 'border-l border-[#2f5d45]/10' : ''"
            >
              <dt class="text-sm text-slate-500">{{ item.rotulo }}</dt>
              <dd class="mt-2 text-2xl font-semibold text-[#1f2f27]">{{ item.valor }}</dd>
            </div>
          </dl>
        </section>

        <section class="grid gap-6 lg:grid-cols-2">
          <article class="rounded-[28px] border border-[#2f5d45]/10 bg-white/85 p-7 shadow-[0_12px_40px_rgba(47,93,69,0.08)]">
            <h2 class="text-xl font-bold text-[#1f2f27]">Insights encontrados</h2>
            <ul v-if="analise.insights?.length" class="mt-5 space-y-3">
              <li v-for="insight in analise.insights" :key="insight" class="flex gap-3 text-sm text-slate-600">
                <span class="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-[#4d8a63]"></span>
                <span>{{ insight }}</span>
              </li>
            </ul>
            <p v-else class="mt-4 text-sm text-slate-400">Nenhum insight foi gerado para esta planilha.</p>
          </article>

          <article class="rounded-[28px] border border-[#2f5d45]/10 bg-white/85 p-7 shadow-[0_12px_40px_rgba(47,93,69,0.08)]">
            <h2 class="text-xl font-bold text-[#1f2f27]">Testes estatísticos</h2>
            <div class="mt-5 space-y-4">
              <div v-for="teste in analise.testes || []" :key="teste.nome" class="rounded-2xl bg-[#f1f6f2] p-4">
                <p class="font-semibold text-[#2f5d45]">{{ teste.nome }}</p>
                <p class="mt-1 text-sm text-slate-600">{{ teste.interpretacao }}</p>
                <p v-if="teste.p_valor !== undefined" class="mt-2 text-xs text-slate-400">
                  p-valor: {{ teste.p_valor }}<span v-if="teste.estatistica !== undefined"> · estatística: {{ teste.estatistica }}</span>
                </p>
              </div>
            </div>
          </article>
        </section>

        <section class="grid gap-6 lg:grid-cols-2">
          <article
            v-for="grupo in [{ titulo: 'Análise por segmento', dados: analise.por_segmento, campo: 'segmento' }, { titulo: 'Análise por nível', dados: analise.por_nivel, campo: 'nivel' }]"
            :key="grupo.titulo"
            class="overflow-hidden rounded-[28px] border border-[#2f5d45]/10 bg-white/85 shadow-[0_12px_40px_rgba(47,93,69,0.08)]"
          >
            <h2 class="px-6 py-5 text-lg font-bold text-[#1f2f27]">{{ grupo.titulo }}</h2>
            <div class="overflow-x-auto">
              <table class="w-full min-w-[560px] text-left text-sm">
                <thead class="border-y border-[#2f5d45]/10 bg-[#f7f9f7] text-xs text-slate-400">
                  <tr><th class="px-5 py-3">Grupo</th><th class="px-5 py-3">Qtd.</th><th class="px-5 py-3">Média</th><th class="px-5 py-3">Mediana</th></tr>
                </thead>
                <tbody class="divide-y divide-[#2f5d45]/5">
                  <tr v-for="linha in grupo.dados || []" :key="linha[grupo.campo]">
                    <td class="px-5 py-3 font-medium text-[#1f2f27]">{{ linha[grupo.campo] }}</td>
                    <td class="px-5 py-3 text-slate-500">{{ linha.quantidade }}</td>
                    <td class="px-5 py-3 text-slate-500">{{ brl(linha.media) }}</td>
                    <td class="px-5 py-3 text-slate-500">{{ brl(linha.mediana) }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </article>
        </section>
      </template>

      <section v-if="store.hasData" class="overflow-hidden rounded-[28px] border border-[#2f5d45]/10 bg-white/85 shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md">
        <div class="flex flex-col gap-4 border-b border-[#2f5d45]/10 px-6 py-5 md:flex-row md:items-center md:justify-between">
          <div>
            <h2 class="text-xl font-bold text-[#1f2f27]">Todos os dados importados</h2>
            <p class="text-sm text-slate-400">{{ clientesFiltrados.length }} de {{ store.dadosPlanilha.length }} clientes</p>
          </div>
          <input
            v-model="buscaCliente"
            type="search"
            placeholder="Buscar cliente, código ou segmento..."
            class="w-full rounded-xl border border-[#2f5d45]/15 bg-white px-4 py-2.5 text-sm focus:border-[#4d8a63] focus:outline-none focus:ring-2 focus:ring-[#4d8a63]/20 md:w-80"
          />
        </div>
        <div class="max-h-[520px] overflow-auto">
          <table class="w-full min-w-[980px] text-left text-sm">
            <thead class="sticky top-0 bg-[#f7f9f7] text-xs text-slate-400">
              <tr>
                <th class="px-5 py-3 font-medium">Código CTI</th>
                <th class="px-5 py-3 font-medium">Cliente</th>
                <th class="px-5 py-3 font-medium">Segmento</th>
                <th class="px-5 py-3 font-medium">Nível</th>
                <th class="px-5 py-3 text-right font-medium">Faturamento</th>
                <th class="px-5 py-3 font-medium">Serviços</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#2f5d45]/5">
              <tr v-for="cliente in clientesFiltrados" :key="cliente.id || cliente.codigoCTI" class="hover:bg-[#f1f6f2]/70">
                <td class="px-5 py-3 font-mono text-xs text-[#4d8a63]">{{ cliente.codigoCTI }}</td>
                <td class="px-5 py-3 font-medium text-[#1f2f27]">{{ cliente.nome || cliente.codigoCTI }}</td>
                <td class="px-5 py-3 text-slate-500">{{ cliente.segmento }}</td>
                <td class="px-5 py-3 text-slate-500">{{ cliente.nivel || cliente.nivel_cliente }}</td>
                <td class="px-5 py-3 text-right tabular-nums text-slate-600">{{ brl(cliente.faixaFaturamento ?? cliente.faturamento_anual) }}</td>
                <td class="px-5 py-3 text-slate-500">{{ cliente.servicosContratados || cliente.servicos_contratados }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- FILTROS E BUSCA -->
      <section class="flex flex-col items-start justify-between gap-4 md:flex-row md:items-center">
        <div class="flex w-full items-center gap-2 overflow-x-auto pb-1 md:w-auto md:pb-0">
          <button
            v-for="filtro in filtros"
            :key="filtro"
            type="button"
            @click="filtroAtivo = filtro"
            class="shrink-0 rounded-xl px-4 py-2 text-sm font-semibold transition-colors"
            :class="filtroAtivo === filtro
              ? 'bg-[#2f5d45] text-white shadow-md shadow-[#2f5d45]/25'
              : 'border border-[#2f5d45]/15 bg-white text-[#2f5d45] hover:bg-[#f1f6f2]'"
          >
            {{ filtro }}
          </button>
        </div>

        <div class="relative w-full md:w-80">
          <svg viewBox="0 0 24 24" class="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="11" cy="11" r="7" /><path d="M21 21l-4.3-4.3" />
          </svg>
          <input
            v-model="busca"
            type="text"
            placeholder="Pesquisar relatório..."
            class="w-full rounded-xl border border-[#2f5d45]/15 bg-white py-2.5 pl-10 pr-4 text-sm text-[#1f2f27] shadow-sm placeholder:text-slate-400 focus:border-[#4d8a63] focus:outline-none focus:ring-2 focus:ring-[#4d8a63]/20"
          />
        </div>
      </section>

      <!-- LISTA DE RELATÓRIOS -->
      <section class="overflow-hidden rounded-[28px] border border-[#2f5d45]/10 bg-white/85 shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md">
        <div class="overflow-x-auto">
          <table class="w-full min-w-[720px] text-left text-sm">
            <thead>
              <tr class="border-b border-[#2f5d45]/10 text-xs text-slate-400">
                <th class="px-6 py-4 font-normal">Nome do relatório</th>
                <th class="px-6 py-4 font-normal">Categoria</th>
                <th class="px-6 py-4 font-normal">Data</th>
                <th class="px-6 py-4 font-normal">Tamanho</th>
                <th class="px-6 py-4 font-normal">Status</th>
                <th class="px-6 py-4 text-right font-normal">Ações</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#2f5d45]/5">
              <tr v-for="item in relatoriosFiltrados" :key="item.id" class="transition-colors hover:bg-[#f1f6f2]/70">
                <td class="px-6 py-4">
                  <div class="flex items-center gap-3">
                    <div class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#2f5d45]/10 text-[#2f5d45]">
                      <svg viewBox="0 0 24 24" class="h-[18px] w-[18px]" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><path d="M14 2v6h6" />
                      </svg>
                    </div>
                    <span class="font-medium text-[#1f2f27]">{{ item.nome }}</span>
                  </div>
                </td>
                <td class="px-6 py-4">
                  <span class="rounded-lg bg-[#dcebe2]/70 px-2.5 py-1 text-xs font-medium text-[#2f5d45]">{{ item.tipo }}</span>
                </td>
                <td class="px-6 py-4 text-slate-500">{{ item.data }}</td>
                <td class="px-6 py-4 text-slate-500">{{ item.tamanho }}</td>
                <td class="px-6 py-4">
                  <span
                    class="inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1 text-xs font-semibold"
                    :class="item.status === 'Concluído' ? 'bg-[#dcebe2] text-[#2f5d45]' : 'bg-amber-100 text-amber-700'"
                  >
                    <span class="h-1.5 w-1.5 rounded-full" :class="item.status === 'Concluído' ? 'bg-[#4d8a63]' : 'animate-pulse bg-amber-500'"></span>
                    {{ item.status }}
                  </span>
                </td>
                <td class="px-6 py-4">
                  <div class="flex items-center justify-end gap-2">
                    <button type="button" title="Baixar relatório" aria-label="Baixar relatório" @click="exportarRelatorio" class="flex h-9 w-9 items-center justify-center rounded-xl border border-[#2f5d45]/15 bg-white text-[#2f5d45] transition-colors hover:bg-[#f1f6f2]">
                      <svg viewBox="0 0 24 24" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" /><path d="M7 10l5 5 5-5" /><path d="M12 15V3" />
                      </svg>
                    </button>
                    <button type="button" title="Visualizar" aria-label="Visualizar" @click="router.push('/dashboard')" class="flex h-9 w-9 items-center justify-center rounded-xl bg-[#2f5d45] text-white shadow-sm transition-colors hover:bg-[#274e3a]">
                      <svg viewBox="0 0 24 24" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" /><circle cx="12" cy="12" r="3" />
                      </svg>
                    </button>
                  </div>
                </td>
              </tr>

              <tr v-if="relatoriosFiltrados.length === 0">
                <td colspan="6" class="px-6 py-10 text-center text-sm text-slate-400">Nenhum relatório encontrado para esse filtro.</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="border-t border-[#2f5d45]/10 px-6 py-4 text-xs text-slate-400">
          Mostrando {{ relatoriosFiltrados.length }} de {{ relatorios.length }} relatórios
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
