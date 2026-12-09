const segmentAliases = new Map([
  ['ind', 'Indústria'],
  ['industrial', 'Indústria'],
  ['industria', 'Indústria'],
  ['indstria', 'Indústria'],
  ['com', 'Comércio'],
  ['comercial', 'Comércio'],
  ['comercio', 'Comércio'],
  ['comrcio', 'Comércio'],
  ['serv', 'Serviços'],
  ['servico', 'Serviços'],
  ['servicos', 'Serviços'],
  ['servio', 'Serviços'],
  ['servios', 'Serviços'],
  ['saude', 'Saúde'],
  ['sade', 'Saúde'],
  ['educacao', 'Educação'],
  ['educao', 'Educação'],
  ['tecnologia', 'Tecnologia']
])

export const normalizeLookupKey = (value) => String(value ?? '')
  .trim()
  .normalize('NFD')
  .replace(/[\u0300-\u036f]/g, '')
  .toLowerCase()
  .replace(/[^a-z0-9]/g, '')

export function repairTextEncoding(value) {
  const text = String(value ?? '').trim().replace(/\s+/g, ' ')
  if (!/[ÃÂ]/.test(text) || [...text].some((character) => character.charCodeAt(0) > 255)) return text

  try {
    const bytes = Uint8Array.from([...text], (character) => character.charCodeAt(0))
    return new TextDecoder('utf-8', { fatal: true }).decode(bytes)
  } catch {
    return text
  }
}

export function normalizeSegmentLabel(value) {
  const repaired = repairTextEncoding(value)
  if (!repaired) return 'Não informado'
  return segmentAliases.get(normalizeLookupKey(repaired)) || repaired
}
