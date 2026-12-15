import { createContext, useContext, useEffect, useState } from 'react'
import { AlertTriangle, LoaderCircle, RefreshCw } from 'lucide-react'
import type { ReactNode } from 'react'
import type { Translate, Parameters } from './types'

export const UI = createContext<{
  fa: boolean
  light: boolean
  t: Translate
  go: (page: string) => void
}>({
  fa: false,
  light: false,
  t: (en) => en,
  go: () => {},
})
export const useUI = () => useContext(UI)
export const num = (v: number | null | undefined, d = 0) =>
  v == null || !Number.isFinite(v)
    ? '—'
    : v.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d })
export const pct = (v: number | null | undefined, signed = false, d = 2) =>
  v == null ? '—' : (signed && v > 0 ? '+' : '') + num(v * 100, d) + '%'
export const date = (v: string, fa = false, year = true) =>
  new Date(v + 'T00:00:00').toLocaleDateString(fa ? 'fa-IR-u-ca-gregory' : 'en-GB', {
    day: 'numeric',
    month: 'short',
    year: year ? 'numeric' : undefined,
  })
export function compact(v: number, fa = false) {
  const n = Math.abs(v)
  const k = n >= 1e12 ? 3 : n >= 1e9 ? 2 : n >= 1e6 ? 1 : 0
  return k
    ? num(v / Math.pow(1000, k + 1), 2) +
        (fa ? ['', ' میلیون', ' میلیارد', ' تریلیون'][k] : ['', 'M', 'B', 'T'][k])
    : num(v)
}
export function model(key: string, t: Translate) {
  return (
    (
      {
        forest: t('Random Forest', 'جنگل تصادفی'),
        xgb: 'XGBoost',
        logistic: t('Logistic Regression', 'رگرسیون لجستیک'),
        ridge: t('Ridge', 'ریج'),
        direction: t('Last direction', 'جهت قبلی'),
        majority: t('Majority class', 'طبقهٔ اکثریت'),
        frequency: t('Up frequency', 'فراوانی رشد'),
        mean: t('Mean return', 'میانگین بازده'),
        previous: t('Previous return', 'بازده قبلی'),
        zero: t('Zero return', 'بازده صفر'),
      } as Record<string, string>
    )[key] ?? key
  )
}
export const params = (p: Parameters, t: Translate) =>
  Object.entries(p)
    .map(([k, v]) => k + ' = ' + (v ?? 'None'))
    .join('   ·   ') || t('Fixed rule', 'قاعدهٔ ثابت')
export const unit = (t: Translate) => t('IRR', 'ریال')
export function Change({ value }: { value: number }) {
  return (
    <bdi
      dir="ltr"
      title={String(value)}
      className={'change ' + (value > 0 ? 'positive' : value < 0 ? 'negative' : '')}
    >
      {value > 0 ? '↗ ' : value < 0 ? '↘ ' : ''}
      {pct(value, true)}
    </bdi>
  )
}
export function Metric({
  label,
  children,
  hint,
}: {
  label: ReactNode
  children: ReactNode
  hint?: ReactNode
}) {
  return (
    <div className="metric">
      <div>{label}</div>
      <strong>{children}</strong>
      {hint && <small>{hint}</small>}
    </div>
  )
}
export function Row({ label, children }: { label: ReactNode; children: ReactNode }) {
  return (
    <div className="row">
      <span>{label}</span>
      <b>{children}</b>
    </div>
  )
}
export function Tabs<T extends string>({
  items,
  active,
  onChange,
}: {
  items: [T, string][]
  active: T
  onChange: (k: T) => void
}) {
  return (
    <div className="tabs">
      {items.map(([k, label]) => (
        <button
          type="button"
          key={k}
          data-tab={k}
          aria-pressed={active === k}
          onClick={() => onChange(k)}
        >
          {label}
        </button>
      ))}
    </div>
  )
}
export async function api<T>(url: string, signal: AbortSignal): Promise<T> {
  const resp = await fetch('/api/' + url, { signal })
  if (!resp.ok) throw Error((await resp.json()).error ?? 'error')
  return resp.json()
}
export function useResource<T>(key: string, load: (signal: AbortSignal) => Promise<T>) {
  const [result, set] = useState<{ key: string; value?: T; error?: string }>()
  useEffect(() => {
    const controller = new AbortController()
    load(controller.signal)
      .then((value) => {
        if (!controller.signal.aborted) set({ key, value })
      })
      .catch((e) => {
        if (!controller.signal.aborted) set({ key, error: e.message })
      })
    return () => controller.abort()
  }, [key])
  return result?.key === key ? result : undefined
}
export function Pending({ error }: { error?: string }) {
  const { t } = useUI()
  if (!error)
    return (
      <div role="status" className="notice">
        <LoaderCircle className="spin" />
        {t('Loading research snapshot…', 'در حال بارگذاری داده‌های پژوهش…')}
      </div>
    )
  const message =
    error === 'invalid_artifact'
      ? t('A research file failed verification.', 'تأیید صحت یکی از فایل‌های پژوهش ناموفق بود.')
      : error === 'missing_artifact'
        ? t('A required local artifact is missing.', 'یکی از فایل‌های محلی پژوهش موجود نیست.')
        : t('Check the local server and research files.', 'سرویس محلی و فایل‌های پژوهش را بررسی کنید.')
  return (
    <section className="panel notice" role="alert">
      <AlertTriangle />
      <h2>{t('Research data unavailable', 'داده‌های پژوهش در دسترس نیست')}</h2>
      <p>{message}</p>
      <button className="action" onClick={() => location.reload()}>
        <RefreshCw />
        {t('Retry', 'تلاش دوباره')}
      </button>
    </section>
  )
}
