import { createRoot } from 'react-dom/client'
import { useEffect, useRef, useState } from 'react'
import {
  ChartCandlestick,
  BrainCircuit,
  FlaskConical,
  BookOpen,
  Sun,
  Moon,
  Globe2,
  CalendarDays,
  ChevronDown,
  Search,
  Check,
  GraduationCap,
  ShieldCheck,
  Database,
} from 'lucide-react'
import type { Bar, Detail, Features, Forecast, Market, Project, Stock, Study, Translate } from './types'
import { UI, useUI, api, date, useResource, Pending } from './ui'
import { Overview, ForecastPage, ShortHistory } from './Market'
import { Lab } from './Lab'
import { Research } from './Research'
import './style.css'

const pages = ['overview', 'forecast', 'lab', 'research']
const currentPage = () => (pages.includes(location.hash.slice(1)) ? location.hash.slice(1) : 'overview')
function preference(key: string, fallback: string) {
  return localStorage.getItem('bc-' + key) || fallback
}
const normalize = (s: string) =>
  s
    .normalize('NFKC')
    .replace(/[يى]/g, 'ی')
    .replace(/ك/g, 'ک')
    .replace(/[\s\u200b-\u200fـ\u064b-\u065f]/g, '')
    .toLowerCase()

function Selector({
  stocks,
  active,
  choose,
}: {
  stocks: Stock[]
  active: Stock
  choose: (s: string) => void
}) {
  const { fa, t } = useUI()
  const [open, toggle] = useState(false),
    [query, type] = useState(''),
    [cursor, point] = useState(0)
  const ref = useRef<HTMLDivElement>(null),
    button = useRef<HTMLButtonElement>(null)
  useEffect(() => {
    const close = (e: PointerEvent) => {
      if (!ref.current?.contains(e.target as Node)) toggle(false)
    }
    document.addEventListener('pointerdown', close)
    return () => document.removeEventListener('pointerdown', close)
  }, [])
  const options = stocks.filter((s) =>
    [s.symbol, s.company, s.company_en].some((k) => normalize(k).includes(normalize(query))),
  )
  function select(s?: Stock) {
    if (s) choose(s.symbol)
    toggle(false)
    button.current?.focus()
  }
  return (
    <div
      className="select"
      ref={ref}
      onKeyDown={(e) => {
        if (e.key === 'Escape') {
          e.preventDefault()
          select()
        }
      }}
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget)) toggle(false)
      }}
    >
      <button
        className="selectStock"
        ref={button}
        aria-label={t('Search stocks', 'جست‌وجوی نماد')}
        aria-expanded={open}
        onClick={() => {
          type('')
          point(0)
          toggle(!open)
        }}
      >
        <Search size={18} />
        <bdi>{active.symbol}</bdi>
        <ChevronDown size={16} />
      </button>
      {open && (
        <div className="chooser panel">
          <input
            autoFocus
            aria-label={t('Stock symbol', 'نماد سهم')}
            placeholder={t('Search symbol or company', 'جست‌وجوی نماد یا شرکت')}
            value={query}
            onChange={(e) => {
              type(e.target.value)
              point(0)
            }}
            onKeyDown={(e) => {
              if (e.key === 'Enter') {
                e.preventDefault()
                if (options[cursor]) select(options[cursor])
              }
              if ((e.key === 'ArrowDown' || e.key === 'ArrowUp') && options.length) {
                e.preventDefault()
                point((cursor + (e.key === 'ArrowDown' ? 1 : -1) + options.length) % options.length)
              }
            }}
          />
          {options.map((s, i) => (
            <button key={s.symbol} className={cursor === i ? 'focus' : ''} onClick={() => select(s)}>
              <bdi>{s.symbol}</bdi>
              <span>{fa ? s.company : s.company_en}</span>
              {s.symbol === active.symbol && <Check size={16} />}
            </button>
          ))}
          {!options.length && (
            <p role="status">
              {t(
                'Outside this study. Search one of the four research stocks.',
                'این نماد در پژوهش نیست. یکی از چهار نماد را جست‌وجو کنید.',
              )}
            </p>
          )}
          <small>{stocks.map((s) => s.symbol).join('   ·   ')}</small>
        </div>
      )}
    </div>
  )
}

function Content({ s, page, project }: { s: string; page: string; project: Project }) {
  const prefix = 'stocks/' + encodeURIComponent(s)
  const data = useResource<Market>(s, async (signal) => {
    const [stock, bars, features, forecast] = await Promise.all([
      api<Detail>(prefix, signal),
      api<Bar[]>(prefix + '/history', signal),
      api<({ date: string } & Features)[]>(prefix + '/features', signal),
      api<Forecast>(prefix + '/forecast', signal),
    ])
    if (
      !bars.length ||
      bars.length !== features.length ||
      bars.some((r, i) => r.date !== features[i].date) ||
      forecast.symbol !== s ||
      stock.symbol !== s
    )
      throw Error('invalid_artifact')
    return { stock, bars, indicators: features, forecast }
  })
  const study = useResource<Study | null>(
    s + String(page === 'lab' || page === 'research'),
    async (signal) => {
      if ((page !== 'lab' && page !== 'research') || s === 'فنقره') return null
      const [evaluation, experiments, sensitivity, predictions] = await Promise.all([
        api<Study['evaluation']>(prefix + '/evaluation', signal),
        api<Study['experiments']>(prefix + '/experiments', signal),
        api<Study['sensitivity']>(prefix + '/sensitivity', signal),
        api<Study['predictions']>(prefix + '/predictions', signal),
      ])
      return { evaluation, experiments, sensitivity, predictions }
    },
  )
  if (!data?.value) return <Pending error={data?.error} />
  const market = data.value
  if (page === 'overview') return <Overview {...market} />
  if (page === 'forecast') return <ForecastPage {...market} />
  if (page === 'lab' && market.forecast.status === 'insufficient_data')
    return <ShortHistory f={market.forecast} />
  if (!study || study.error) return <Pending error={study?.error} />
  if (page === 'lab' && study.value) return <Lab market={market} study={study.value} />
  return <Research market={market} study={study.value ?? null} project={project} />
}

function App() {
  const [page, setPage] = useState(currentPage),
    [symbol, pick] = useState(() => preference('stock', 'شپنا'))
  const [fa, language] = useState(() => preference('lang', 'en') === 'fa')
  const [light, theme] = useState(() => preference('theme', 'dark') === 'light')
  const t: Translate = (a, b) => (fa ? b : a)
  const go = (k: string) => {
    location.hash = k
  }
  useEffect(() => {
    const sync = () => {
      setPage(currentPage())
      window.scrollTo(0, 0)
    }
    window.addEventListener('hashchange', sync)
    return () => window.removeEventListener('hashchange', sync)
  }, [])
  useEffect(() => {
    document.documentElement.lang = fa ? 'fa' : 'en'
    document.documentElement.dir = fa ? 'rtl' : 'ltr'
    localStorage.setItem('bc-lang', fa ? 'fa' : 'en')
    localStorage.setItem('bc-theme', light ? 'light' : 'dark')
    localStorage.setItem('bc-stock', symbol)
  }, [fa, light, symbol])
  const base = useResource('bootstrap', (signal) =>
    Promise.all([
      api<Project>('project', signal),
      api<Stock[]>('stocks', signal),
      api('health', signal),
    ]),
  )
  const project = base?.value?.[0],
    stocks = base?.value?.[1]
  const active = stocks?.find((s) => s.symbol === symbol) ?? stocks?.[0]
  const nav = [
    t('Stock Overview', 'نمای کلی سهم'),
    t('AI Forecast', 'پیش‌بینی هوش مصنوعی'),
    t('Model Laboratory', 'آزمایشگاه مدل‌ها'),
    t('Research', 'روش‌شناسی پژوهش'),
  ]
  const icons = [ChartCandlestick, BrainCircuit, FlaskConical, BookOpen]
  return (
    <UI.Provider value={{ fa, light, t, go }}>
      <div className={'app ' + (light ? 'light' : 'dark')} dir={fa ? 'rtl' : 'ltr'}>
        <header>
          <div className="wrap header">
            <a className="brand" href="#overview">
              <img src="/mark.svg" alt="" />
              <span>
                Bourse <em>Chand</em>
                <small>بورس چند؟</small>
              </span>
            </a>
            <nav>
              {pages.map((k, i) => {
                const Icon = icons[i]
                return (
                  <a key={k} href={'#' + k} aria-current={page === k ? 'page' : undefined}>
                    <Icon size={18} />
                    {nav[i]}
                  </a>
                )
              })}
            </nav>
            <div className="utilities">
              <button data-testid="lang" onClick={() => language(!fa)}>
                <Globe2 size={17} />
                {t('فارسی', 'English')}
              </button>
              <i />
              <button
                className="icon"
                data-testid="theme"
                aria-label={t('Switch theme', 'تغییر پوسته')}
                onClick={() => theme(!light)}
              >
                {light ? <Moon /> : <Sun />}
              </button>
            </div>
          </div>
        </header>
        <main className="wrap">
          {project && stocks && active ? (
            <>
              <div className="context">
                <div className="instrument">
                  <Selector stocks={stocks} active={active} choose={pick} />
                  <div>
                    <h1>{fa ? active.company : active.company_en}</h1>
                    <span>
                      {active.exchange === 'TSE'
                        ? t('Tehran Stock Exchange', 'بورس اوراق بهادار تهران')
                        : t('Iran Fara Bourse', 'فرابورس ایران')}{' '}
                      <i>·</i> <bdi>{active.instrument_code}</bdi>
                    </span>
                  </div>
                </div>
                <div className="snapshot">
                  <span>
                    <CalendarDays />
                    {t('Snapshot', 'تاریخ داده‌ها')} <b>{date(project.snapshot, fa)}</b>
                  </span>
                  <i />
                  <span className="researchOnly">
                    <GraduationCap />
                    {t('Research only', 'صرفاً پژوهشی')}
                  </span>
                </div>
              </div>
              <Content key={active.symbol} s={active.symbol} page={page} project={project} />
            </>
          ) : (
            <Pending error={base?.error} />
          )}
        </main>
        <footer className="wrap">
          <span>
            <i className={'dot ' + (base?.value ? 'ok' : '')} />
            {base?.value
              ? t('API connected', 'اتصال به سرویس برقرار است')
              : base?.error
                ? t('Unavailable', 'در دسترس نیست')
                : t('Connecting', 'در حال اتصال')}
          </span>
          {project && (
            <>
              <span>
                <ShieldCheck />
                {t('Artifacts verified', 'صحت فایل‌ها تأیید شد')}
              </span>
              <span>
                <Database />
                TSETMC
              </span>
            </>
          )}
          <span className="author">Bourse Chand · {t('Salar Rahnama', 'سالار رهنما')}</span>
        </footer>
      </div>
    </UI.Provider>
  )
}
createRoot(document.getElementById('root')!).render(<App />)
