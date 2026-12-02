<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUploadStore } from '../stores/uploadStore'
import AuthenticatedLayout from '../layouts/AuthenticatedLayout.vue'

const upload = useUploadStore()
const router = useRouter()
const isDragging = ref(false)
const uploadSuccess = ref(false)

const voltar = () => (window.history.length > 1 ? router.back() : router.push('/dashboard'))

const selectedFile = computed(() => upload.arquivo)

const fileSize = computed(() => {
  if (!upload.arquivo) return ''
  return `${(upload.arquivo.size / 1024).toFixed(1)} KB`
})

/* Passos: 1 selecionar, 2 processar, 3 conferir */
const etapa = computed(() => (uploadSuccess.value ? 3 : selectedFile.value ? 2 : 1))
const passos = [
  { n: 1, nome: 'Selecionar', nota: 'Escolha o arquivo' },
  { n: 2, nome: 'Processar', nota: 'Enviar e ler os dados' },
  { n: 3, nome: 'Relatório', nota: 'Conferir a análise' }
]

const statusTexto = computed(() => {
  if (uploadSuccess.value) return 'Planilha processada'
  if (selectedFile.value) return 'Arquivo selecionado'
  return 'Aguardando arquivo'
})

/* Prévia das primeiras linhas (mesmos campos que o Dashboard usa) */
const brl = (v) => Number(v || 0).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
const previa = computed(() =>
  (upload.dadosPlanilha || []).slice(0, 5).map((item, i) => ({
    nome: item.nome || item.cliente || `Cliente ${i + 1}`,
    segmento: item.segmento || item.ramo || item.categoria || '-',
    nivel: String(item.nivel_cliente || '-').trim().toUpperCase(),
    faturamento: parseFloat(item.faturamento_anual) || 0
  }))
)

function handleDrop(event) {
  isDragging.value = false
  const files = event.dataTransfer.files
  if (files.length > 0) {
    upload.selecionarArquivo(files[0])
    uploadSuccess.value = false
  }
}

function handleFileSelect(event) {
  const files = event.target.files
  if (files.length > 0) {
    upload.selecionarArquivo(files[0])
    uploadSuccess.value = false
  }
}

function removerArquivo() {
  upload.removerArquivo()
  uploadSuccess.value = false
}

async function processar() {
  const sucesso = await upload.processarArquivo()
  if (sucesso) {
    uploadSuccess.value = true
    await router.replace('/relatorios')
  }
}
</script>

<template>
  <AuthenticatedLayout active="upload">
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
            <span class="h-2 w-2 rounded-full" :class="selectedFile || uploadSuccess ? 'bg-[#4d8a63]' : 'bg-slate-300'"></span>
            {{ statusTexto }}
          </span>
        </div>
        <h1 class="text-3xl font-bold tracking-tight text-[#1f2f27] lg:text-4xl">Upload de planilha</h1>
        <p class="mt-1.5 max-w-xl text-[15px] text-slate-500">
          Envie uma planilha Excel XLSX ou XLS e os indicadores do Dashboard são atualizados.
        </p>
      </header>

      <!-- Passos -->
      <section class="overflow-hidden rounded-3xl border border-[#2f5d45]/10 bg-white/85 shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md">
        <ol class="grid grid-cols-3">
          <li
            v-for="(p, i) in passos"
            :key="p.n"
            class="flex items-center gap-3 p-5 lg:p-6"
            :class="i > 0 ? 'border-l border-[#2f5d45]/10' : ''"
          >
            <span
              class="flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-sm font-semibold"
              :class="p.n < etapa ? 'bg-[#2f5d45] text-white' : p.n === etapa ? 'bg-[#6ee7b7]/30 text-[#2f5d45] ring-2 ring-[#4d8a63]' : 'bg-slate-100 text-slate-400'"
            >
              <svg v-if="p.n < etapa" viewBox="0 0 24 24" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">
                <path d="M20 6L9 17l-5-5" />
              </svg>
              <span v-else>{{ p.n }}</span>
            </span>
            <div class="min-w-0">
              <p class="truncate text-sm font-semibold" :class="p.n <= etapa ? 'text-[#1f2f27]' : 'text-slate-400'">{{ p.nome }}</p>
              <p class="hidden truncate text-xs text-slate-400 sm:block">{{ p.nota }}</p>
            </div>
          </li>
        </ol>
      </section>

      <section class="grid gap-6 lg:grid-cols-12">
        <!-- Cartão de envio -->
        <div class="rounded-[28px] border border-[#2f5d45]/10 bg-white/85 p-6 shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md sm:p-8 lg:col-span-7">
          <!-- Área de arrastar -->
          <div
            @dragover.prevent="isDragging = true"
            @dragleave.prevent="isDragging = false"
            @drop.prevent="handleDrop"
            class="relative flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed p-10 text-center transition-all"
            :class="isDragging ? 'border-[#4d8a63] bg-[#dcebe2]/60' : 'border-[#b8d5bf] bg-[#f7fbf8] hover:border-[#4d8a63]/60'"
          >
            <input
              type="file"
              class="absolute inset-0 h-full w-full cursor-pointer opacity-0"
              accept=".xlsx,.xls,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/vnd.ms-excel"
              @change="handleFileSelect"
            />
            <div class="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-[#2f5d45] text-white shadow-md shadow-[#2f5d45]/25">
              <svg viewBox="0 0 24 24" class="h-7 w-7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" /><path d="M17 8l-5-5-5 5" /><path d="M12 3v12" />
              </svg>
            </div>
            <h3 class="mb-1 text-base font-semibold text-[#1f2f27]">
              Arraste sua planilha aqui ou
              <span class="text-[#4d8a63] underline underline-offset-4">procure no computador</span>
            </h3>
            <p class="max-w-xs text-xs text-slate-400">Somente planilhas Excel XLSX ou XLS, com até 10 MB</p>
          </div>

          <!-- Arquivo escolhido -->
          <div v-if="selectedFile" class="mt-6 flex items-center justify-between rounded-2xl border border-[#2f5d45]/10 bg-[#f1f6f2] p-4">
            <div class="flex min-w-0 items-center gap-3">
              <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-[#2f5d45]/10 text-[#2f5d45]">
                <svg viewBox="0 0 24 24" class="h-5 w-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><path d="M14 2v6h6" />
                </svg>
              </div>
              <div class="min-w-0">
                <p class="truncate text-sm font-semibold text-[#1f2f27]">{{ selectedFile.name }}</p>
                <p class="text-xs text-slate-400">{{ fileSize }}</p>
              </div>
            </div>
            <button type="button" @click="removerArquivo" class="rounded-lg px-3 py-1.5 text-xs font-semibold text-slate-500 transition-colors hover:bg-white hover:text-red-500">
              Remover
            </button>
          </div>

          <!-- Erro -->
          <div v-if="upload.erro" class="mt-6 rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-600">
            {{ upload.erro }}
          </div>

          <div v-if="upload.errorRecords.length" class="mt-4 max-h-72 overflow-auto rounded-2xl border border-red-200">
            <table class="w-full min-w-[520px] border-collapse text-left text-sm">
              <thead>
                <tr class="sticky top-0 bg-red-50 text-xs text-red-700">
                  <th class="px-4 py-3 font-semibold">Linha</th>
                  <th class="px-4 py-3 font-semibold">Campo</th>
                  <th class="px-4 py-3 font-semibold">Problema encontrado</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-red-100 bg-white">
                <tr v-for="(item, index) in upload.errorRecords" :key="`${item.row}-${item.field}-${index}`">
                  <td class="px-4 py-3 font-mono text-red-600">{{ item.row }}</td>
                  <td class="px-4 py-3 font-medium text-slate-700">{{ item.field }}</td>
                  <td class="px-4 py-3 text-slate-600">{{ item.message }}</td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- Sucesso -->
          <div v-if="uploadSuccess" class="mt-6 flex items-center gap-3 rounded-2xl border border-[#2f5d45]/15 bg-[#dcebe2]/60 p-4 text-sm text-[#2f5d45]">
            <svg viewBox="0 0 24 24" class="h-5 w-5 shrink-0" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
              <path d="M20 6L9 17l-5-5" />
            </svg>
            <span>Planilha processada com sucesso. Foram lidos {{ upload.totalRegistros }} registros.</span>
          </div>

          <!-- Botões -->
          <div class="mt-8 flex items-center justify-end gap-3">
            <router-link
              to="/dashboard"
              class="rounded-xl border border-[#2f5d45]/15 bg-white px-5 py-2.5 text-sm font-semibold text-[#2f5d45] shadow-sm transition-colors hover:bg-[#f1f6f2]"
            >
              Cancelar
            </router-link>

            <button
              type="button"
              @click="processar"
              :disabled="!selectedFile || upload.carregando"
              class="flex items-center gap-2 rounded-xl px-6 py-2.5 text-sm font-semibold transition-colors"
              :class="!selectedFile || upload.carregando
                ? 'cursor-not-allowed bg-[#e3e8e5] text-slate-400'
                : 'bg-[#2f5d45] text-white shadow-md shadow-[#2f5d45]/25 hover:bg-[#274e3a]'"
            >
              <span v-if="upload.carregando" class="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent"></span>
              {{ upload.carregando ? 'Analisando dados...' : 'Analisar e abrir relatório' }}
            </button>
          </div>

        </div>

        <!-- Painel escuro: dicas (mesmo estilo do painel do Dashboard) -->
        <div class="cti-painel relative overflow-hidden rounded-[28px] p-7 text-white shadow-[0_24px_60px_rgba(31,61,46,0.28)] lg:col-span-5">
          <p class="flex items-center gap-2 text-sm font-medium text-[#6ee7b7]">
            <span class="h-2 w-2 rounded-full bg-[#6ee7b7]"></span>
            Antes de enviar
          </p>
          <h2 class="mt-2 text-2xl font-bold tracking-tight">Como preparar sua planilha</h2>
          <p class="mt-2 text-sm text-white/60">A primeira linha deve ter o nome das colunas. O sistema usa estas:</p>

          <ul class="mt-5 space-y-3 text-sm">
            <li class="flex items-start gap-3"><span class="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-[#6ee7b7]"></span><span><strong class="font-semibold">nome</strong> <span class="text-white/60">do cliente</span></span></li>
            <li class="flex items-start gap-3"><span class="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-[#6ee7b7]"></span><span><strong class="font-semibold">segmento</strong> <span class="text-white/60">(Indústria, Comércio, Serviços...)</span></span></li>
            <li class="flex items-start gap-3"><span class="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-[#6ee7b7]"></span><span><strong class="font-semibold">nivel_cliente</strong> <span class="text-white/60">(A, B...)</span></span></li>
            <li class="flex items-start gap-3"><span class="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-[#6ee7b7]"></span><span><strong class="font-semibold">faturamento_anual</strong> <span class="text-white/60">(somente número)</span></span></li>
            <li class="flex items-start gap-3"><span class="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-[#6ee7b7]"></span><span><strong class="font-semibold">servicos_contratados</strong> <span class="text-white/60">(separados por ponto e vírgula)</span></span></li>
          </ul>

          <div class="mt-6 rounded-2xl border border-[#34d399]/30 bg-[#34d399]/10 p-4 text-sm text-[#6ee7b7]">
            Formatos aceitos: XLSX e XLS. Arquivos CSV, TXT, PDF e arquivos apenas renomeados são recusados.
          </div>
        </div>
      </section>

      <!-- Prévia dos dados processados -->
      <section v-if="uploadSuccess && previa.length" class="rounded-[28px] border border-[#2f5d45]/10 bg-white/85 p-7 shadow-[0_12px_40px_rgba(47,93,69,0.08)] backdrop-blur-md">
        <div class="mb-5">
          <h2 class="text-lg font-bold tracking-tight text-[#1f2f27]">Prévia dos dados</h2>
          <p class="text-sm text-slate-400">As primeiras linhas lidas da sua planilha</p>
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
              <tr v-for="(c, i) in previa" :key="i" class="transition-colors hover:bg-[#f1f6f2]/70">
                <td class="py-3 pr-4 font-medium text-[#1f2f27]">{{ c.nome }}</td>
                <td class="py-3 pr-4 font-light text-slate-500">{{ c.segmento }}</td>
                <td class="py-3 pr-4 text-slate-500">{{ c.nivel }}</td>
                <td class="py-3 text-right tabular-nums text-[#1f2f27]">{{ brl(c.faturamento) }}</td>
              </tr>
            </tbody>
          </table>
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
