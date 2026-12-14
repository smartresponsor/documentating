#!/usr/bin/env node
import { spawnSync } from 'node:child_process'
import fs from 'node:fs'
import { createHash } from 'node:crypto'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const __filename = fileURLToPath(import.meta.url)
const __dirname = path.dirname(__filename)
const root = path.resolve(__dirname, '..')
const antoraBin = path.join(root, 'node_modules', '@antora', 'cli', 'bin', 'antora')

if (!fs.existsSync(antoraBin)) {
  console.error('[documentating] Local Antora CLI is not installed.')
  console.error('[documentating] Run `npm ci` in the repository root first, then re-run the build command.')
  process.exit(1)
}

const ui = path.join(root, 'vendor', 'antora-ui', 'ui-bundle.zip')
const pin = fs.readFileSync(path.join(root, 'vendor', 'antora-ui', 'ui-bundle.pin.sha256'), 'utf8').trim()
if (!fs.existsSync(ui) || createHash('sha256').update(fs.readFileSync(ui)).digest('hex') !== pin) {
  console.error('[documentating] Missing or mismatched pinned Antora UI. Run bash tools/fetch_pinned_antora_ui.sh.')
  process.exit(1)
}

function gitValue(...args) {
  const result = spawnSync('git', args, { cwd: root, encoding: 'utf8' })
  if (result.error || result.status !== 0) throw new Error(`Cannot read the source Git revision: ${result.error ?? result.stderr}`)
  return result.stdout.trim()
}

const head = gitValue('rev-parse', '--verify', 'HEAD')
const epoch = gitValue('show', '-s', '--format=%ct', head)
if (!/^\d+$/.test(epoch)) throw new Error('Invalid source commit timestamp')

const result = spawnSync(process.execPath, [
  antoraBin,
  'antora-playbook-local-ui.yml',
  '--log-failure-level',
  'error',
], {
  cwd: root,
  stdio: 'inherit',
  env: { ...process.env, SOURCE_DATE_EPOCH: epoch },
})

if (result.error) {
  console.error(`[documentating] Failed to start Antora CLI: ${result.error.message}`)
  process.exit(1)
}

if (gitValue('rev-parse', '--verify', 'HEAD') !== head) {
  console.error('[documentating] Source HEAD changed during Antora generation. Do not publish this output.')
  process.exit(1)
}
process.exit(result.status ?? 1)
