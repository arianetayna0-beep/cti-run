<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useSpreadsheetStore } from '../stores/spreadsheetStore'
import AuthenticatedLayout from '../layouts/AuthenticatedLayout.vue'

const store = useSpreadsheetStore()
const router = useRouter()

const voltar = () => (window.history.length > 1 ? router.back() : router.push('/dashboard'))

const filtros = ['Todos', 'Produção', 'Desempenho', 'Insumos', 'Gestão']
const filtroAtivo = ref('Todos')
const busca = ref('')

// Lista simulada de relatórios (caso queira manter histórico visual junto com os dados reais)
const relatorios = ref([
  { id: 1, nome: 'Relatório de Produção Industrial - Junho', tipo: 'Produção', data: '14/06/2026', status: 'Concluído', tamanho: '2.4 MB' },
  { id: 2, nome: 'Fechamento de Turno e Eficiência', tipo: 'Desempenho', data: '12/06/2026', status: 'Concluído', tamanho: '1.8 MB' },
  { id: 3, nome: 'Análise de Insumos e Desperdícios', tipo: 'Insumos', data: '10/06/2026', status: 'Processando', tamanho: '3.1 MB' },
  { id: 4, nome: 'Consolidado de Metas Semanais', tipo: 'Gestão', data: '05/06/2026', status: 'Concluído', tamanho: '950 KB' }
])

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
            @click="store.resetStore()"
            class="rounded-xl border border-red-200 bg-white px-4 py-2 text-sm font-semibold text-red-500 shadow-sm transition-colors hover:bg-red-50"
          >
            Limpar dados da análise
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
                    <button type="button" title="Baixar relatório" aria-label="Baixar relatório" class="flex h-9 w-9 items-center justify-center rounded-xl border border-[#2f5d45]/15 bg-white text-[#2f5d45] transition-colors hover:bg-[#f1f6f2]">
                      <svg viewBox="0 0 24 24" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" /><path d="M7 10l5 5 5-5" /><path d="M12 15V3" />
                      </svg>
                    </button>
                    <button type="button" title="Visualizar" aria-label="Visualizar" class="flex h-9 w-9 items-center justify-center rounded-xl bg-[#2f5d45] text-white shadow-sm transition-colors hover:bg-[#274e3a]">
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