import { useEffect, useRef, useState } from 'react'
import * as ec from 'echarts/core'
import { LineChart, CandlestickChart, BarChart, ScatterChart } from 'echarts/charts'
import {
  TooltipComponent,
  GridComponent,
  DataZoomComponent,
  MarkLineComponent,
} from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import { ChartCandlestick, ChartNoAxesCombined, Expand, Minimize2, RotateCcw } from 'lucide-react'
import type { Market, Prediction } from './types'
import { compact, date, model, num, Tabs, useUI } from './ui'

ec.use([
  CanvasRenderer,
  LineChart,
  CandlestickChart,
  BarChart,
  ScatterChart,
  GridComponent,
  TooltipComponent,
  DataZoomComponent,
  MarkLineComponent,
])
const colors = (light: boolean) =>
  light
    ? {
        up: '#06967c',
        down: '#df4558',
        blue: '#256ed2',
        gold: '#bf7003',
        grid: '#dce4ec',
        text: '#4a6078',
        bg: '#fff',
      }
    : {
        up: '#34d7b1',
        down: '#ff6979',
        blue: '#78b5ff',
        gold: '#ffc16b',
        grid: '#243648',
        text: '#93a9bf',
        bg: '#13253a',
      }
function Plot({ option, label }: { option: ec.EChartsCoreOption; label: string }) {
  const ref = useRef<HTMLDivElement>(null)
  const { t } = useUI()
  useEffect(() => {
    const el = ref.current!
    const chart = ec.init(el)
    chart.setOption(option)
    function navigate(event: KeyboardEvent) {
      if (!option.dataZoom || event.ctrlKey || event.metaKey || event.altKey) return
      if (!['ArrowLeft', 'ArrowRight', '+', '=', '-'].includes(event.key)) return
      event.preventDefault()
      const [{ start, end }] = chart.getOption().dataZoom as { start: number; end: number }[]
      const span = end - start
      const step = span * 0.15
      const slide = event.key === 'ArrowLeft' ? -step : event.key === 'ArrowRight' ? step : 0
      const size = slide ? span : Math.min(100, span * (event.key === '-' ? 1.25 : 0.8))
      const left = Math.max(0, Math.min(100 - size, start + slide + (span - size) / 2))
      chart.dispatchAction({ type: 'dataZoom', start: left, end: left + size })
    }
    el.addEventListener('keydown', navigate)
    const observer = new ResizeObserver(() => chart.resize())
    observer.observe(el)
    return () => {
      el.removeEventListener('keydown', navigate)
      observer.disconnect()
      chart.dispose()
    }
  }, [option])
  const instructions = option.dataZoom
    ? t(
        'Use + and − to zoom and arrow keys to pan',
        'با کلیدهای مثبت و منفی بزرگ‌نمایی کنید و با پیکان‌ها جابه‌جا شوید',
      )
    : undefined
  return (
    <div
      dir="ltr"
      role="img"
      aria-label={label}
      tabIndex={instructions ? 0 : undefined}
      aria-description={instructions}
      className="plot"
      ref={ref}
    />
  )
}
function axes(keys: string[], fa: boolean, light: boolean) {
  const c = colors(light)
  const x = {
    type: 'category',
    data: keys,
    boundaryGap: true,
    axisLine: { lineStyle: { color: c.grid } },
    axisTick: { show: false },
    axisLabel: {
      color: c.text,
      showMinLabel: false,
      hideOverlap: true,
      fontSize: 11,
      margin: 12,
      formatter: (v: string) => (v === 'next' ? '' : date(v, fa, keys.length > 210)),
    },
  }
  const y = {
    type: 'value',
    scale: true,
    position: 'right',
    splitNumber: 5,
    axisLabel: { color: c.text, margin: 12, fontSize: 11 },
    splitLine: { lineStyle: { color: c.grid, type: 'dashed' } },
  }
  const tooltip = {
    trigger: 'axis',
    confine: true,
    backgroundColor: c.bg,
    borderColor: c.grid,
    textStyle: { fontFamily: 'Vazirmatn Variable, sans-serif', color: c.text, fontSize: 13 },
    axisPointer: { type: 'line', lineStyle: { color: c.text, type: 'dashed' } },
  }
  return { x, y, c, tooltip }
}
const periods = ['1M', '3M', '6M', '1Y', 'ALL']
export function History({ market }: { market: Market }) {
  const { fa, t, light } = useUI(),
    { bars, indicators, forecast } = market
  const [period, range] = useState('6M'),
    [kind, view] = useState('price'),
    [line, mode] = useState(false)
  const [official, show] = useState(false),
    [ma, average] = useState(true),
    [expanded, expand] = useState(false)
  const [reset, restart] = useState(0)
  useEffect(() => {
    if (!expanded) return
    const escape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') expand(false)
    }
    window.addEventListener('keydown', escape)
    return () => window.removeEventListener('keydown', escape)
  }, [expanded])
  const prices = kind === 'price'
  const end = new Date(bars.at(-1)!.date)
  end.setUTCMonth(end.getUTCMonth() - [1, 3, 6, 12, 1000][periods.indexOf(period)])
  const begin = Math.max(
    0,
    bars.findIndex((b) => b.date >= end.toISOString().slice(0, 10)),
  )
  const keys = bars.map((b) => b.date)
  const next = prices && forecast.status === 'ok' ? forecast.expected_price_irr : null
  if (next != null) keys.push('next')
  const { x, y, c, tooltip } = axes(keys, fa, light)
  const series: Record<string, unknown>[] = []
  const tabs: [string, string][] = [
    ['price', t('Price', 'قیمت')],
    ['rsi_14', 'RSI'],
    ['macd', 'MACD'],
    ['vol_20', t('Volatility', 'نوسان')],
    ['ret_1', t('Returns', 'بازده')],
  ]
  const closeName = t('Official close', 'قیمت پایانی')
  const gap = (i: number) =>
    i ? (Date.parse(bars[i].date) - Date.parse(bars[i - 1].date)) / 86400000 : 0
  const gaps = bars.flatMap((b, i) =>
    gap(i) > 7
      ? [
          {
            xAxis: b.date,
            label: {
              formatter: gap(i) + t('d gap', ' روز وقفه'),
              color: c.text,
              position: 'insideEndBottom',
              fontSize: 10,
            },
          },
        ]
      : [],
  )
  const marks = {
    symbol: 'none',
    silent: true,
    data: gaps,
    lineStyle: { color: c.text, opacity: 0.75, type: 'dashed' },
  }
  const rising = (up: boolean) => ({ color: up ? c.up : c.down })
  const labels = [
    t('Open', 'اولین قیمت'),
    t('High', 'بیشترین'),
    t('Low', 'کمترین'),
    t('Last trade', 'آخرین معامله'),
    closeName,
    t('Volume', 'حجم'),
  ]
  const indicator = (i: number, key: string) => {
    const n = indicators[i][key]
    return n === null ? null : n * (key === 'rsi_14' ? 1 : 100)
  }
  if (prices) {
    if (!line)
      series.push({
        type: 'candlestick',
        name: t('Trades', 'معاملات'),
        data: bars.map((b) => [b.open, b.last, b.low, b.high]),
        itemStyle: { color: c.up, color0: c.down, borderColor: c.up, borderColor0: c.down },
        barMaxWidth: 16,
        markLine: marks,
      })
    if (official || line)
      series.push({
        type: 'line',
        name: closeName,
        data: bars.map((b) => b.close),
        showSymbol: false,
        color: c.up,
        lineStyle: { width: line ? 2 : 1.4 },
        markLine: line ? marks : undefined,
      })
    if (ma)
      series.push({
        type: 'line',
        name: 'SMA 20',
        data: bars.map((b, i) => {
          const a = indicators[i].sma_gap_20
          return a === null ? null : b.close / (1 + a)
        }),
        showSymbol: false,
        color: c.blue,
        lineStyle: { width: 1.6 },
      })
    if (next != null) {
      series.push({
        type: 'scatter',
        symbol: 'diamond',
        symbolSize: 13,
        itemStyle: { color: c.gold, opacity: 1, borderColor: c.bg, borderWidth: 1 },
        z: 8,
        data: [['next', next]],
        markLine: {
          data: [[{ coord: [bars.at(-1)!.date, bars.at(-1)!.close] }, { coord: ['next', next] }]],
          symbol: 'none',
          lineStyle: { color: c.gold, type: 'dashed' },
        },
      })
    }
  } else {
    const values = bars.map((_, i) => indicator(i, kind))
    if (kind === 'ret_1')
      series.push({
        type: 'bar',
        data: values.map((v) => ({ value: v, itemStyle: rising((v ?? 0) >= 0) })),
      })
    else
      series.push({
        type: 'line',
        showSymbol: false,
        color: c.up,
        data: values,
        markLine:
          kind === 'rsi_14'
            ? {
                symbol: 'none',
                label: { show: false },
                data: [{ yAxis: 30 }, { yAxis: 70 }],
                lineStyle: { color: c.gold },
              }
            : undefined,
      })
    if (kind === 'macd')
      series.push({
        type: 'line',
        color: c.gold,
        showSymbol: false,
        data: bars.map((_, i) => indicator(i, 'macd_signal')),
      })
  }
  series.push({
    type: 'bar',
    name: labels[5],
    xAxisIndex: 1,
    yAxisIndex: 1,
    barMaxWidth: 15,
    data: bars.map((b) => ({
      value: b.volume,
      itemStyle: { ...rising(b.last >= b.open), opacity: 0.61 },
    })),
  })
  const option = {
    animation: false,
    textStyle: { fontFamily: 'Inter Variable, Vazirmatn Variable, sans-serif' },
    grid: [
      { left: 16, right: 75, top: 21, bottom: '29%' },
      { left: 16, right: 75, top: '75%', bottom: 40 },
    ],
    xAxis: [
      { ...x, axisLabel: { show: false } },
      { ...x, gridIndex: 1 },
    ],
    axisPointer: { link: [{ xAxisIndex: 'all' }] },
    yAxis: [
      {
        ...y,
        min: kind === 'rsi_14' ? 0 : undefined,
        max: kind === 'rsi_14' ? 100 : undefined,
        axisLabel: {
          ...y.axisLabel,
          formatter: (v: number) =>
            prices ? num(v) : num(v, kind === 'rsi_14' ? 0 : 1) + (kind === 'rsi_14' ? '' : '%'),
        },
      },
      {
        ...y,
        gridIndex: 1,
        min: 0,
        splitNumber: 2,
        splitLine: { show: false },
        axisLabel: { ...y.axisLabel, formatter: (v: number) => (v ? compact(v) : '') },
      },
    ],
    dataZoom: [
      {
        type: 'inside',
        xAxisIndex: [0, 1],
        startValue: begin,
        endValue: keys.length - 1,
        minValueSpan: 8,
        filterMode: 'filter',
        preventDefaultMouseMove: true,
      },
    ],
    tooltip: {
      ...tooltip,
      formatter: (items: { axisValue: string }[]) => {
        const k = items[0]?.axisValue
        if (k === 'next')
          return (
            t('Forecast · next session', 'پیش‌بینی جلسهٔ بعد') +
            '<br/>' +
            num(next, 2) +
            ' ' +
            t('IRR', 'ریال')
          )
        const i = keys.indexOf(k),
          b = bars[i]
        if (!b) return ''
        const val = prices
          ? [b.open, b.high, b.low, b.last, b.close, b.volume].map(
              (v, j) => labels[j] + ' &nbsp; ' + num(v),
            )
          : [kind, ...(kind === 'macd' ? ['macd_signal'] : [])].map(
              (key) =>
                (key === 'macd_signal' ? t('Signal', 'سیگنال') : tabs.find((v) => v[0] === key)?.[1]) +
                ' &nbsp; ' +
                num(indicator(i, key), 3) +
                (key === 'rsi_14' ? '' : '%'),
            )
        if (gap(i) > 7) val.push(gap(i) + t(' days since previous trade', ' روز از جلسهٔ قبل'))
        return '<b>' + date(k, fa) + '</b><br/>' + val.join('<br/>')
      },
    },
    series,
  }
  return (
    <div className={'history ' + (expanded ? 'expanded panel' : '')}>
      <div className="toolrow">
        <Tabs items={tabs} active={kind} onChange={view} />
        <div className="tools">
          {prices && (
            <>
              <button
                className="icon"
                aria-label={t('Candlesticks', 'شمعی')}
                aria-pressed={!line}
                onClick={() => mode(false)}
              >
                <ChartCandlestick />
              </button>
              <button
                className="icon"
                aria-label={t('Official close line', 'نمودار خطی قیمت پایانی')}
                aria-pressed={line}
                onClick={() => mode(true)}
              >
                <ChartNoAxesCombined />
              </button>
              <i />
            </>
          )}
          <button
            className="icon"
            aria-label={t('Reset zoom', 'بازنشانی بزرگ‌نمایی')}
            onClick={() => restart(reset + 1)}
          >
            <RotateCcw />
          </button>
          <button
            className="icon"
            aria-label={t('Expand chart', 'بزرگ‌نمایی نمودار')}
            onClick={() => expand(!expanded)}
          >
            {expanded ? <Minimize2 /> : <Expand />}
          </button>
        </div>
      </div>
      <div className="chartbar">
        <Tabs
          active={period}
          items={periods.map((k, i) => [k, fa ? ['۱م', '۳م', '۶م', '۱س', 'همه'][i] : k])}
          onChange={range}
        />
        <div className="legends">
          {prices ? (
            <>
              <button aria-pressed={ma} onClick={() => average(!ma)}>
                <i className="sw blue" />
                SMA 20
              </button>
              {!line && (
                <button aria-pressed={official} onClick={() => show(!official)}>
                  <i className="sw teal" />
                  {closeName}
                </button>
              )}
              {next != null && (
                <span>
                  <i className="diamond" />
                  {t('Forecast', 'پیش‌بینی')}
                </span>
              )}
            </>
          ) : (
            <span>
              {kind === 'macd'
                ? t('MACD & signal · % of close', 'مکدی و سیگنال · درصد قیمت پایانی')
                : kind === 'vol_20'
                  ? t('20 sessions', '۲۰ جلسه')
                  : kind === 'ret_1'
                    ? t('Close to close', 'تغییر قیمت پایانی')
                    : t('14 sessions', '۱۴ جلسه')}
            </span>
          )}
        </div>
      </div>
      <Plot key={reset} label={tabs.find((v) => v[0] === kind)![1]} option={option} />
      <div className="legendfoot">
        <span>
          <i className="volmark" />
          {t('Volume', 'حجم معاملات')}
        </span>
        <span>
          {prices && !line
            ? t('Candle close = last trade', 'بسته شدن شمع بر اساس آخرین معامله')
            : closeName}{' '}
          · {t('Session axis', 'محور جلسات معاملاتی')}
        </span>
      </div>
    </div>
  )
}

export function Comparison({
  rows,
  name,
  returns = false,
}: {
  rows: Prediction[]
  name: string
  returns?: boolean
}) {
  const { t, fa, light } = useUI()
  const { x, y, c, tooltip } = axes(
    rows.map((r) => r.target_date),
    fa,
    light,
  )
  const field = returns ? 'return' : 'price'
  const series = [
    ['target_' + field, t('Actual', 'واقعی'), c.up],
    [name + '_' + field, model(name, t), c.gold],
    ['zero_' + field, t('Zero return', 'بازده صفر'), c.blue],
  ]
  const option = {
    animation: false,
    xAxis: x,
    yAxis: y,
    tooltip: { ...tooltip, valueFormatter: (n: number) => num(n, 2) + (returns ? '%' : '') },
    grid: { left: 12, right: 72, top: 15, bottom: 35 },
    series: series.map(([k, label, color], i) => ({
      name: label,
      type: 'line',
      showSymbol: false,
      data: rows.map((r) => r[k] * (returns ? 100 : 1)),
      color,
      lineStyle: { width: i === 0 ? 2 : 1.5, type: i === 2 ? 'dashed' : 'solid' },
    })),
  }
  return (
    <div className="compare">
      <div className="legends">
        {series.map(([k, label, color]) => (
          <span key={k}>
            <i className="sw" style={{ background: color }} />
            {label}
          </span>
        ))}
      </div>
      <Plot option={option} label={returns ? t('Returns', 'بازده') : t('Prices', 'قیمت‌ها')} />
    </div>
  )
}
