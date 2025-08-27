#!/usr/bin/env node
import fs from 'fs'
import path from 'path'
import url from 'url'

const __filename = url.fileURLToPath(import.meta.url)
const __dirname = path.dirname(__filename)

function formatTs(d = new Date()) {
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}_${pad(d.getHours())}-${pad(d.getMinutes())}-${pad(d.getSeconds())}`
}

async function main() {
  // scripts/ is at frontend/lighthouse/scripts → compute roots
  const lighthouseRoot = path.resolve(__dirname, '..') // frontend/lighthouse
  const frontendRoot = path.resolve(lighthouseRoot, '..') // frontend

  // Prefer artifacts under frontend/lighthouse/.lighthouseci, fallback to frontend/.lighthouseci
  const preferredLhciDir = path.join(lighthouseRoot, '.lighthouseci')
  const fallbackLhciDir = path.join(frontendRoot, '.lighthouseci')
  const lhciDir = fs.existsSync(preferredLhciDir) ? preferredLhciDir : fallbackLhciDir

  const reportsDir = path.join(lighthouseRoot, 'reports')
  const configPath = path.join(lighthouseRoot, 'lighthouserc.json')

  if (!fs.existsSync(lhciDir)) {
    console.error('Error: .lighthouseci directory not found under frontend/lighthouse or frontend. Did lhci collect run?')
    process.exit(1)
  }

  // Find latest LHR JSON in .lighthouseci
  const files = fs.readdirSync(lhciDir)
  const jsonFiles = files
    .filter((f) => f.endsWith('.json'))
    .map((f) => ({
      file: f,
      mtime: fs.statSync(path.join(lhciDir, f)).mtimeMs,
    }))
    .sort((a, b) => b.mtime - a.mtime)

  if (jsonFiles.length === 0) {
    console.error('Error: No JSON files found in .lighthouseci')
    process.exit(1)
  }

  let lhr
  for (const candidate of jsonFiles) {
    try {
      const raw = fs.readFileSync(path.join(lhciDir, candidate.file), 'utf8')
      const parsed = JSON.parse(raw)
      // Detect whether this file is an LHR (has categories)
      if (parsed && parsed.categories) {
        lhr = parsed
        break
      }
      // Some LHCI versions wrap the LHR under an `lhr` key
      if (parsed && parsed.lhr && parsed.lhr.categories) {
        lhr = parsed.lhr
        break
      }
    } catch (e) {
      // continue
    }
  }

  if (!lhr) {
    console.error('Error: Could not locate a valid Lighthouse Result JSON in .lighthouseci')
    process.exit(1)
  }

  // Read URL from config when available, else from LHR
  let testedUrl = lhr.finalDisplayedUrl || lhr.finalUrl || ''
  try {
    const cfg = JSON.parse(fs.readFileSync(configPath, 'utf8'))
    const urls = cfg?.ci?.collect?.url
    if (Array.isArray(urls) && urls.length > 0) testedUrl = urls[0]
  } catch {}

  const categories = lhr.categories || {}
  const audits = lhr.audits || {}

  const summary = {
    url: testedUrl,
    timestamp: new Date().toISOString(),
    isRepresentativeRun: true,
    summary: {
      performance: categories.performance?.score ?? null,
      accessibility: categories.accessibility?.score ?? null,
      'best-practices': categories['best-practices']?.score ?? null,
      seo: categories.seo?.score ?? null,
      pwa: categories.pwa?.score ?? 0,
    },
    audits: {
      'first-contentful-paint': pickAudit(audits['first-contentful-paint']),
      'largest-contentful-paint': pickAudit(audits['largest-contentful-paint']),
      interactive: pickAudit(audits['interactive']),
    },
  }

  // Ensure output dir exists
  fs.mkdirSync(reportsDir, { recursive: true })
  const outPath = path.join(reportsDir, `lighthouse-summary-${formatTs()}.json`)
  fs.writeFileSync(outPath, JSON.stringify(summary, null, 2), 'utf8')
  console.log(`Wrote summary JSON → ${outPath}`)
}

function pickAudit(a) {
  if (!a) return null
  return {
    id: a.id,
    title: a.title,
    score: a.score ?? null,
    numericValue: a.numericValue ?? null,
    numericUnit: a.numericUnit ?? null,
    displayValue: a.displayValue ?? null,
  }
}

main().catch((e) => {
  console.error(e)
  process.exit(1)
})
