import { test, expect } from '@playwright/test'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'

const read = (s, k) => JSON.parse(readFileSync(resolve('../results/metrics', s, k + '.json'), 'utf8'))
const go = (page, name) => page.locator('nav a[href="#' + name + '"]').click()
const tab = (page, name) => page.locator('[data-tab="' + name + '"]').click()
const shot = async (page, name) => {
  await page.mouse.move(1, 1)
  await page.evaluate(async () => {
    window.scrollTo(0, 0)
    await document.fonts.ready
  })
  await page.screenshot({ path: resolve('../screenshots/' + name + '.png'), animations: 'disabled' })
}
const choose = async (page, key, keyboard = false) => {
  await page.locator('.selectStock').click()
  const box = page.locator('.chooser input')
  await box.fill(key)
  if (keyboard) await box.press('Enter')
  else await page.locator('.chooser button').first().click()
  await expect(box).toBeHidden()
  await expect(page.locator('.selectStock')).toContainText(key.replace('ي', 'ی'))
}
const checkWidth = async (page) =>
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)).toBeTruthy()
let errors
test.beforeEach(async ({ page, baseURL }) => {
  errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text())
  })
  page.on('request', (req) => {
    if (!req.url().startsWith(baseURL)) errors.push(req.url())
  })
})
test.afterEach(() => expect(errors).toEqual([]))

test('overview, genuine quotes, interactive history, indicators and display settings', async ({
  page,
}) => {
  await page.goto('/')
  await expect(page.locator('.selectStock')).toContainText('شپنا')
  await expect(page.locator('.plot canvas').first()).toBeVisible()
  const csv = readFileSync(resolve('../data/processed/شپنا/clean.csv'), 'utf8').trim().split(/\r?\n/)
  const fields = csv[0].split(',')
  const record = csv.at(-1).split(',')
  for (const key of ['close', 'last']) {
    await expect(page.locator('.quotes')).toContainText(
      Number(record[fields.indexOf(key)]).toLocaleString('en-US'),
    )
  }
  await shot(page, '01-overview')
  await page.getByTestId('lang').click()
  await expect(page.locator('html')).toHaveAttribute('dir', 'rtl')
  await expect(page.locator('.plot')).toHaveAttribute('dir', 'ltr')
  await expect(page.locator('nav')).toContainText('نمای کلی سهم')
  await shot(page, '06-persian')
  await page.getByTestId('lang').click()
  await page.getByTestId('theme').click()
  await expect(page.locator('.app')).toHaveClass(/light/)
  await shot(page, '08-light')
  await page.reload()
  await expect(page.locator('.app')).toHaveClass(/light/)
  const chart = page.locator('.plot')
  await chart.hover()
  await expect(chart).toContainText('Last trade')
  await expect(chart).toContainText('Official close')
  await page.mouse.move(0, 0)
  const before = await chart.screenshot()
  await chart.hover()
  await page.mouse.wheel(0, -280)
  await page.mouse.down()
  await page.mouse.move(455, 420, { steps: 10 })
  await page.mouse.up()
  await page.mouse.move(1, 1)
  await expect.poll(async () => before.equals(await chart.screenshot())).toBeFalsy()
  await page.getByLabel('Reset zoom').click()
  await chart.focus()
  const initial = await chart.screenshot()
  await chart.press('=')
  await chart.press('ArrowLeft')
  await expect.poll(async () => initial.equals(await chart.screenshot())).toBeFalsy()
  for (const key of ['ALL', '1M', '3M', '1Y', '6M', 'rsi_14', 'macd', 'vol_20', 'ret_1', 'price']) {
    await tab(page, key)
    await expect(page.locator('[data-tab="' + key + '"]')).toHaveAttribute('aria-pressed', 'true')
    await expect(chart.locator('canvas').first()).toBeVisible()
  }
  await page.getByText('SMA 20').click()
  await page.getByText('Official close', { exact: true }).click()
  await page.getByLabel('Official close line').click()
  await page.getByLabel('Candlesticks').click()
  await page.getByLabel('Expand chart').click()
  await expect(page.locator('.expanded')).toBeVisible()
  await page.keyboard.press('Escape')
  await expect(page.locator('.expanded')).toHaveCount(0)
  await page.locator('summary').click()
  await expect(page.locator('.qualityBody')).toContainText('7745894403636165')
})
test('Persian search and each forecast matches private source JSON', async ({ page }) => {
  await page.goto('/#forecast')
  for (const symbol of ['شپنا', 'فملی', 'فولاد']) {
    if (symbol !== 'شپنا') await choose(page, symbol === 'فملی' ? 'فملي' : symbol, symbol === 'فملی')
    const f = read(symbol, 'forecast')
    await expect(page.getByTestId('estimate')).toHaveAttribute('title', String(f.expected_price_irr))
    await expect(page.getByTestId('prob-up')).toHaveAttribute('title', String(f.probability_up))
    await expect(page.locator('.probabilities')).toContainText(
      (100 * f.probability_non_up).toFixed(2) + '%',
    )
    await expect(page.locator('.estimate .change')).toHaveAttribute('title', String(f.expected_return))
    await expect(page.locator('.modelStats')).toContainText(
      f.historical.classification.test.macro_f1.toFixed(4),
    )
    if (symbol === 'شپنا') await shot(page, '02-forecast')
  }
  await page.reload()
  await expect(page.locator('.selectStock')).toContainText('فولاد')
  await page.locator('.selectStock').click()
  await page.locator('.chooser input').fill('خودرو')
  await expect(page.locator('.chooser')).toContainText('Outside this study')
  await page.keyboard.press('Escape')
  await choose(page, 'فنقره')
  await expect(page.getByTestId('insufficient')).toContainText('13 / 250')
  await expect(page.getByTestId('estimate')).toHaveCount(0)
  await shot(page, '07-insufficient')
  await go(page, 'lab')
  await expect(page.getByTestId('insufficient')).toContainText('4 / 50')
  await go(page, 'overview')
  await expect(page.locator('.plot canvas').first()).toBeVisible()
  await expect(page.locator('.activity')).toContainText('58')
  await go(page, 'research')
  await expect(page.locator('.gallery button')).toHaveCount(10)
})
test('model comparison, family settings, diagnostics and sensitivity', async ({ page }) => {
  await page.goto('/#lab')
  const board = read('شپنا', 'leaderboard')
  for (const task of ['classification', 'regression']) {
    await tab(page, task)
    await expect(page.locator('.board tbody tr')).toHaveCount(6)
    const score = (row) => (task === 'classification' ? row.macro_f1 : 100 * row.return_mae)
    await expect(page.locator('.board tbody tr').first()).toContainText(
      score(board[task].test[0]).toFixed(4),
    )
    await shot(page, task === 'classification' ? '03-classification' : '04-regression')
    await tab(page, 'validation')
    await expect(page.locator('.board tbody tr').first()).toContainText(
      score(board[task].validation[0]).toFixed(4),
    )
    await tab(page, 'test')
    await page.getByRole('button', { name: 'Random Forest' }).first().click()
    await expect(page.locator('.paramLine')).toContainText('max_depth')
    if (task === 'classification') {
      await expect(page.locator('.matrix b')).toHaveCount(4)
      await page.getByText('ROC curve').click()
      await expect(page.locator('dialog img')).toBeVisible()
      await page.keyboard.press('Escape')
    } else {
      await expect(page.locator('.compare canvas').first()).toBeVisible()
      await tab(page, 'returns')
      await expect(page.locator('.compare .plot')).toHaveAttribute('aria-label', 'Returns')
      await page.getByText('Residuals').click()
      await expect(page.locator('dialog img')).toBeVisible()
      await page.keyboard.press('Escape')
    }
    await expect(page.locator('.page section').last()).toContainText('117')
    await tab(page, 'experiments')
    await expect(page.locator('tbody tr')).toHaveCount(task === 'classification' ? 35 : 32)
    await page.locator('select').selectOption('xgb')
    await expect(page.locator('tbody tr')).toHaveCount(12)
    await tab(page, 'importance')
    await expect(page.locator('.importance')).toHaveCount(18)
    await tab(page, 'results')
  }
})
test('methodology, genuine counts, figures, keyboard and tablet RTL', async ({ page }) => {
  await page.goto('/#research')
  await expect(page.locator('.stats strong')).toHaveText(['4', '3', '18', '201', '76'])
  await expect(page.locator('.findings')).toContainText('67.94%')
  await shot(page, '05-research')
  for (let i = 0; i < 10; i++) {
    await page.locator('.steps button').nth(i).click()
    await expect(page.locator('.method > small')).toContainText(i + 1 + ' / 10')
    if (i === 3) await expect(page.locator('.definition')).toHaveCount(18)
    if (i === 5) await expect(page.locator('table')).toContainText('351')
  }
  await expect(page.locator('.gallery button')).toHaveCount(22)
  await page.locator('.gallery button').first().click()
  await expect(page.locator('dialog img')).toBeVisible()
  await page.keyboard.press('Escape')
  await page.setViewportSize({ width: 820, height: 1100 })
  await page.getByTestId('lang').click()
  await page.reload()
  await expect(page.locator('html')).toHaveAttribute('dir', 'rtl')
  for (const section of ['overview', 'forecast', 'lab', 'research']) {
    await go(page, section)
    await expect(page.locator('.overview,.page')).toBeVisible()
    await checkWidth(page)
  }
})
test('loading and network failure with recovery', async ({ page }) => {
  let resume
  const gate = new Promise((resolve) => {
    resume = resolve
  })
  await page.route(
    '**/api/health',
    async (r) => {
      await gate
      await r.abort('failed')
    },
    { times: 1 },
  )
  await page.goto('/', { waitUntil: 'domcontentloaded' })
  await expect(page.getByRole('status')).toContainText('Loading')
  resume()
  await expect(page.getByRole('alert')).toContainText('unavailable')
  errors = errors.filter((x) => !x.includes('net::ERR_FAILED'))
  await page.getByText('Retry').click()
  await expect(page.getByTestId('estimate')).toBeVisible()
})
