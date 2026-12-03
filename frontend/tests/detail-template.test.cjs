// The backend appends a runtime value to a static Chinese prefix
// ("获取失败: timeout"); `t()` translates "获取失败: {{error}}" and keeps the
// value. Exercise the real derivation, not a mirror.
const { test } = require('node:test')
const assert = require('node:assert/strict')
const path = require('node:path')
const fs = require('node:fs')
const { loadTs } = require('./load-ts.cjs')

const { detailTemplate } = loadTs(path.join(__dirname, '../src/i18n/detailTemplate.ts'))

const split = raw => {
  const result = detailTemplate(raw)
  return result && { key: result.key, error: result.error }
}

test('splits a Chinese detail into template and raw value', () => {
  assert.deepEqual(split('获取失败: timeout'), { key: '获取失败: {{error}}', error: 'timeout' })
})

test('keeps the value verbatim, including further colons and HTML', () => {
  assert.deepEqual(split('发布失败: 500: <b>x</b>'), { key: '发布失败: {{error}}', error: '500: <b>x</b>' })
})

test('returns null when there is no translatable prefix', () => {
  for (const raw of ['', '任务不存在', 'http://example.com', ': orphan', 'English: value']) {
    assert.equal(detailTemplate(raw), null, raw)
  }
})

test('every derived prefix is a real catalog key with the placeholder', () => {
  const root = path.join(__dirname, '../src/i18n/locales')
  const langs = ['zh', 'zh-TW', 'en', 'fr', 'de', 'ja', 'ar']
  const catalogs = Object.fromEntries(langs.map(l => [l, JSON.parse(fs.readFileSync(path.join(root, l + '.json'), 'utf8'))]))
  const { key, error } = detailTemplate('获取设置失败: boom')
  const expected = '获取设置失败: {{error}}'
  assert.equal(key, expected)
  assert.equal(error, 'boom')
  for (const lang of langs) {
    assert.ok(Object.hasOwn(catalogs[lang], expected), `${lang}: ${expected}`)
    assert.ok(catalogs[lang][expected].includes('{{error}}'), `${lang}: ${expected}`)
  }
})
