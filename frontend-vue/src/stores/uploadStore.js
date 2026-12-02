import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import * as XLSX from 'xlsx'
import api from '../services/api.js'

const MAX_FILE_SIZE = 10 * 1024 * 1024
const EXCEL_EXTENSIONS = new Set(['xlsx', 'xls'])

const keyOf = (value) => String(value ?? '')
  .normalize('NFD')
  .replace(/[\u0300-\u036f]/g, '')
  .toLowerCase()
  .replace(/[^a-z0-9]/g, '')

const aliases = {
  codigo: ['codigocti', 'codigocliente', 'clientecti', 'codigo', 'id'],
  nome: ['nome', 'nomecliente', 'razaosocial', 'cliente'],
  segmento: ['segmento', 'ramo', 'setor', 'segmentoatuacao', 'categoria'],
  nivel: ['nivel', 'nivelcliente', 'classificacao'],
  faturamento: ['faturamentoanual', 'faturamento', 'faixafaturamento', 'faixafaturamentoanual'],
  servicos: ['servicos', 'servicoscontratados', 'servicocontratado']
}

const requiredColumns = [
  ['codigo', 'codigoCTI'],
  ['segmento', 'segmento'],
  ['nivel', 'nivel_cliente'],
  ['faturamento', 'faturamento_anual'],
  ['servicos', 'servicos_contratados']
]

const extensionOf = (file) => String(file?.name || '').split('.').pop().toLowerCase()
const asText = (value) => String(value ?? '').trim().replace(/\s+/g, ' ')

function revenueOf(value) {
  if (typeof value === 'number') return value
  const text = asText(value).replace(/\s/g, '')
  if (!text) return null
  const normalized = text.replace(/\.(?=\d{3}(\D|$))/g, '').replace(',', '.')
  const number = Number(normalized)
  return Number.isFinite(number) ? number : null
}

function validateFileSelection(file) {
  if (!file) return 'Selecione uma planilha antes de continuar.'
  if (!EXCEL_EXTENSIONS.has(extensionOf(file))) return 'Formato inválido. Selecione somente uma planilha Excel (.xlsx ou .xls).'
  if (file.size > MAX_FILE_SIZE) return 'A planilha ultrapassa o limite de 10 MB.'
  return ''
}

function hasExcelSignature(bytes, extension) {
  if (extension === 'xlsx') return bytes[0] === 0x50 && bytes[1] === 0x4b
  const signature = [0xd0, 0xcf, 0x11, 0xe0, 0xa1, 0xb1, 0x1a, 0xe1]
  return signature.every((value, index) => bytes[index] === value)
}

function columnsOf(headers) {
  const normalized = new Map(headers.map((header) => [keyOf(header), header]))
  return Object.fromEntries(Object.entries(aliases).map(([field, names]) => [
    field,
    names.find((name) => normalized.has(name)) || null
  ]))
}

function validateAndNormalize(rows, headers) {
  const errors = []
  const columns = columnsOf(headers)

  for (const [field, label] of requiredColumns) {
    if (!columns[field]) errors.push({ row: 1, field: label, message: `Coluna obrigatória ausente: ${label}.` })
  }
  if (errors.length) return { clients: [], validClients: [], errors }

  const codes = new Map()
  const clients = rows.map((raw, index) => {
    const row = index + 2
    const values = new Map(Object.entries(raw).map(([key, value]) => [keyOf(key), value]))
    const get = (field) => values.get(columns[field]) ?? ''
    const code = asText(get('codigo'))
    const segment = asText(get('segmento'))
    const level = asText(get('nivel')).toUpperCase()
    const revenueText = asText(get('faturamento'))
    const revenue = revenueOf(get('faturamento'))
    const services = asText(get('servicos')).split(/[;,]/).map((service) => service.trim()).filter(Boolean).join('; ')

    if (!code) errors.push({ row, field: 'codigoCTI', message: 'Informe o código CTI.' })
    if (!segment) errors.push({ row, field: 'segmento', message: 'Informe o segmento do cliente.' })
    if (!level) errors.push({ row, field: 'nivel_cliente', message: 'Informe o nível A, B ou C.' })
    else if (!['A', 'B', 'C'].includes(level)) errors.push({ row, field: 'nivel_cliente', message: `Nível "${level}" inválido. Use A, B ou C.` })
    if (!revenueText) errors.push({ row, field: 'faturamento_anual', message: 'Informe o faturamento anual.' })
    else if (revenue === null) errors.push({ row, field: 'faturamento_anual', message: `Valor "${revenueText}" não é numérico.` })
    else if (revenue < 0) errors.push({ row, field: 'faturamento_anual', message: 'O faturamento não pode ser negativo.' })
    if (!services) errors.push({ row, field: 'servicos_contratados', message: 'Informe pelo menos um serviço.' })

    if (code) {
      const normalizedCode = code.toLowerCase()
      if (codes.has(normalizedCode)) {
        errors.push({ row, field: 'codigoCTI', message: `Código duplicado; também aparece na linha ${codes.get(normalizedCode)}.` })
      } else {
        codes.set(normalizedCode, row)
      }
    }

    const canonicalSegment = {
      ind: 'Indústria', industria: 'Indústria', industrial: 'Indústria',
      com: 'Comércio', comercio: 'Comércio', comercial: 'Comércio',
      serv: 'Serviços', servico: 'Serviços', servicos: 'Serviços'
    }[keyOf(segment)] || segment
    const name = asText(get('nome'))

    return {
      codigoCTI: code,
      segmento: canonicalSegment,
      nivel: level,
      faixaFaturamento: revenue,
      servicosContratados: services,
      nome: name || code,
      nivel_cliente: level,
      faturamento_anual: revenue ?? 0,
      servicos_contratados: services
    }
  })

  const invalidRows = new Set(errors.filter((error) => error.row > 1).map((error) => error.row))
  const validClients = clients.filter((_, index) => !invalidRows.has(index + 2))
  return { clients, validClients, errors }
}

function fromApi(row) {
  return {
    ...row,
    nome: row.nome || row.codigoCTI || `Cliente ${row.id}`,
    cliente: row.nome || row.codigoCTI || `Cliente ${row.id}`,
    nivel_cliente: row.nivel || '',
    faturamento_anual: row.faixaFaturamento ?? 0,
    servicos_contratados: row.servicosContratados || ''
  }
}

export const useUploadStore = defineStore('upload', () => {
  let saved = []
  try { saved = JSON.parse(localStorage.getItem('dados_planilha_cti') || '[]') } catch { saved = [] }
  const dadosPlanilha = ref(Array.isArray(saved) ? saved : [])
  const arquivo = ref(null)
  const nomeArquivo = ref(localStorage.getItem('arquivo_cti') || '')
  const carregando = ref(false)
  const erro = ref(null)
  const errorRecords = ref([])
  const checkedRows = ref(0)
  const checkedValidRecords = ref([])
  const totalRegistros = computed(() => dadosPlanilha.value.length)
  const temDados = computed(() => dadosPlanilha.value.length > 0)
  const invalidCount = computed(() => new Set(errorRecords.value.filter((item) => item.row > 1).map((item) => item.row)).size)
  const validRecords = computed(() => errorRecords.value.length ? checkedValidRecords.value : dadosPlanilha.value)
  const successRate = computed(() => checkedRows.value
    ? Math.round((validRecords.value.length / checkedRows.value) * 100)
    : (dadosPlanilha.value.length ? 100 : 0))

  function selecionarArquivo(file) {
    erro.value = validateFileSelection(file) || null
    errorRecords.value = []
    checkedRows.value = 0
    checkedValidRecords.value = []
    arquivo.value = erro.value ? null : file
    return !erro.value
  }

  function removerArquivo() {
    arquivo.value = null
    erro.value = null
    errorRecords.value = []
    checkedRows.value = 0
    checkedValidRecords.value = []
  }

  async function carregarClientes() {
    const { data } = await api.get('/api/clientes')
    dadosPlanilha.value = data.map(fromApi)
    nomeArquivo.value = localStorage.getItem('arquivo_cti') || nomeArquivo.value
    localStorage.setItem('dados_planilha_cti', JSON.stringify(dadosPlanilha.value))
    return dadosPlanilha.value
  }

  async function processarArquivo() {
    const selectionError = validateFileSelection(arquivo.value)
    if (selectionError) { erro.value = selectionError; return false }
    carregando.value = true
    erro.value = null
    errorRecords.value = []
    try {
      const buffer = await arquivo.value.arrayBuffer()
      const extension = extensionOf(arquivo.value)
      if (!hasExcelSignature(new Uint8Array(buffer), extension)) {
        throw new Error('O conteúdo do arquivo não corresponde a uma planilha Excel válida.')
      }

      const workbook = XLSX.read(buffer, { type: 'array' })
      if (!workbook.SheetNames.length) throw new Error('A planilha não possui nenhuma aba.')
      const sheet = workbook.Sheets[workbook.SheetNames[0]]
      const matrix = XLSX.utils.sheet_to_json(sheet, { header: 1, defval: '' })
      const headers = (matrix[0] || []).map((header) => asText(header))
      const rawRows = XLSX.utils.sheet_to_json(sheet, { defval: '' })
        .filter((row) => Object.values(row).some((value) => asText(value)))
      if (!rawRows.length) throw new Error('A planilha está vazia.')

      const validation = validateAndNormalize(rawRows, headers)
      checkedRows.value = rawRows.length
      checkedValidRecords.value = validation.validClients
      errorRecords.value = validation.errors
      if (validation.errors.length) {
        throw new Error(`A planilha possui ${validation.errors.length} inconsistência(s). Corrija os campos indicados e tente novamente.`)
      }

      const payload = validation.clients.map(({ nivel_cliente, faturamento_anual, servicos_contratados, ...client }) => client)
      const { data } = await api.post('/api/clientes/importar', payload)
      const originalByCode = new Map(validation.clients.map((row) => [row.codigoCTI, row]))
      dadosPlanilha.value = data.map((row) => ({ ...fromApi(row), ...originalByCode.get(row.codigoCTI) }))
      nomeArquivo.value = arquivo.value.name
      localStorage.setItem('arquivo_cti', nomeArquivo.value)
      localStorage.setItem('dados_planilha_cti', JSON.stringify(dadosPlanilha.value))

      try {
        const analysis = await api.post('/api/analise', data)
        localStorage.setItem('analise_cti', JSON.stringify(analysis.data))
      } catch (analysisError) {
        throw new Error(`Importação salva, mas a análise não ficou disponível: ${analysisError.response?.data?.message || analysisError.message}`)
      }
      return true
    } catch (error) {
      erro.value = error.response?.data?.message || error.response?.data?.detail || error.message || 'Não foi possível processar a planilha.'
      return false
    } finally {
      carregando.value = false
    }
  }

  function limparDados() {
    dadosPlanilha.value = []
    nomeArquivo.value = ''
    removerArquivo()
    localStorage.removeItem('dados_planilha_cti')
    localStorage.removeItem('analise_cti')
    localStorage.removeItem('arquivo_cti')
  }

  return {
    dadosPlanilha, arquivo, nomeArquivo, fileName: nomeArquivo, carregando, erro,
    totalRegistros, totalRecords: totalRegistros, temDados, hasData: temDados,
    validRecords, invalidCount, successRate, errorRecords,
    selecionarArquivo, removerArquivo, carregarClientes, processarArquivo,
    limparDados, resetStore: limparDados
  }
})
