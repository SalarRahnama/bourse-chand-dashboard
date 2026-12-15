import {
  ArrowRight,
  BrainCircuit,
  ChartNoAxesColumn,
  ChevronRight,
  Clock3,
  Database,
  Info,
  Layers3,
  Scale,
  TriangleAlert,
} from 'lucide-react'
import type { Forecast, Market } from './types'
import { Change, compact, date, Metric, model, num, pct, Row, unit, useUI } from './ui'
import { History } from './Charts'

type Valid = Extract<Forecast, { status: 'ok' }>
export function ShortHistory({
  f,
  small = false,
}: {
  f: Extract<Forecast, { status: 'insufficient_data' }>
  small?: boolean
}) {
  const { t, go } = useUI()
  return (
    <section className={'panel shortage ' + (small ? '' : 'large')} data-testid="insufficient">
      <div className="badgeIcon">
        <Database />
      </div>
      <h2>{t('Insufficient data', 'داده ناکافی')}</h2>
      <p>
        {t(
          'This stock has too few labeled sessions for independent evaluation. No model or forecast is available.',
          'تعداد جلسات برچسب‌دار این سهم برای ارزیابی مستقل کافی نیست. مدل یا پیش‌بینی برای آن وجود ندارد.',
        )}
      </p>
      <div className="counts">
        <Row label={t('Partition', 'بخش')}>{t('Available / minimum', 'موجود / حداقل')}</Row>
        {f.counts.map((v, i) => (
          <Row
            key={i}
            label={
              [
                t('Training data', 'داده‌های آموزش'),
                t('Validation data', 'داده‌های اعتبارسنجی'),
                t('Test data', 'داده‌های آزمون'),
              ][i]
            }
          >
            <bdi dir="ltr">
              {v} / {f.minimum[i]}
            </bdi>
          </Row>
        ))}
      </div>
      <button className="action" onClick={() => go(small ? 'research' : 'overview')}>
        {small ? t('View research', 'مشاهدهٔ پژوهش') : t('Explore price history', 'مشاهدهٔ سابقهٔ قیمت')}
        <ArrowRight />
      </button>
    </section>
  )
}

function Gauge({ f }: { f: Valid }) {
  const { t } = useUI()
  const p = f.probability_up
  return (
    <div className="gauge">
      <svg viewBox="0 0 240 129" fill="none" aria-hidden="true">
        <path
          d="M14 118a106 106 0 0 1 212 0"
          pathLength="100"
          stroke="var(--blue)"
          strokeWidth="14"
          strokeLinecap="round"
        />
        <path
          d="M14 118a106 106 0 0 1 212 0"
          pathLength="100"
          stroke="var(--panel)"
          strokeWidth="16"
          strokeDasharray={p * 100 + 1 + ' 110'}
        />
        <path
          d="M14 118a106 106 0 0 1 212 0"
          pathLength="100"
          stroke="var(--teal)"
          strokeWidth="14"
          strokeDasharray={Math.max(0, p * 100 - 1) + ' 110'}
        />
        <circle cx="14" cy="118" r="7" fill="var(--teal)" />
        {Array.from({ length: 31 }, (_, i) => (
          <path
            key={i}
            transform={'rotate(' + i * 6 + ' 120 118)'}
            stroke="var(--muted)"
            opacity=".55"
            d={i % 5 ? 'M30 118h4' : 'M30 118h8'}
          />
        ))}
      </svg>
      <div>
        <strong data-testid="prob-up" title={String(f.probability_up)}>
          {pct(p, false, 2)}
        </strong>
        <small>{t('Upward probability', 'احتمال افزایش قیمت')}</small>
      </div>
    </div>
  )
}
function Probabilities({ f }: { f: Valid }) {
  const { t } = useUI()
  return (
    <>
      <Gauge f={f} />
      <div className="probabilities">
        <span>
          <i className="teal" />
          {t('Upward', 'افزایش')} <bdi>{pct(f.probability_up)}</bdi>
        </span>
        <span>
          <i className="blue" />
          {t('Non-upward', 'عدم افزایش')} <bdi>{pct(f.probability_non_up)}</bdi>
        </span>
      </div>
      {f.direction_disagreement && (
        <p className="warning">
          <TriangleAlert />
          {t('The two models disagree on direction.', 'دو مدل دربارهٔ جهت حرکت قیمت اختلاف دارند.')}
        </p>
      )}
    </>
  )
}
function Estimate({ f }: { f: Valid }) {
  const { t } = useUI()
  return (
    <div className="estimate">
      <small>{t('Next observed trading session', 'نخستین جلسهٔ بعدی دارای معامله')}</small>
      <div>
        <strong data-testid="estimate" title={String(f.expected_price_irr)}>
          {num(f.expected_price_irr, 2)}
        </strong>{' '}
        <small>{unit(t)}</small>
        <Change value={f.expected_return} />
      </div>
    </div>
  )
}
function Summary({ f }: { f: Forecast }) {
  const { t, go } = useUI()
  if (f.status !== 'ok') return <ShortHistory f={f} small />
  return (
    <section className="panel forecast panelPad">
      <h2>
        <BrainCircuit />
        {t('AI Forecast', 'پیش‌بینی هوش مصنوعی')}
      </h2>
      <Estimate f={f} />
      <Probabilities f={f} />
      <div className="muted note">
        {t('Uncalibrated direction estimates', 'برآوردهای جهت حرکت، بدون کالیبراسیون')}
      </div>
      <button className="action" onClick={() => go('forecast')}>
        {t('View forecast details', 'جزئیات پیش‌بینی')}
        <ArrowRight />
      </button>
    </section>
  )
}
function Activity({ market }: { market: Market }) {
  const { bars, stock } = market,
    { t, fa } = useUI()
  const b = bars.at(-1)!
  const left = b.high === b.low ? 50 : (100 * (b.last - b.low)) / (b.high - b.low)
  return (
    <section className="panel activity panelPad">
      <h2>
        <ChartNoAxesColumn />
        {t('Session details', 'جزئیات جلسه')}
      </h2>
      <div className="range">
        <div>
          <span>
            {t('Low', 'کمترین')} <b>{num(b.low)}</b>
          </span>
          <span>
            {t('High', 'بیشترین')} <b>{num(b.high)}</b>
          </span>
        </div>
        <div className="track" title={t('Last trade', 'آخرین معامله')}>
          <i style={{ left: left + '%' }} />
        </div>
      </div>
      <Row label={t('Open', 'اولین قیمت')}>
        {num(b.open)} {unit(t)}
      </Row>
      <Row label={t('Trading value', 'ارزش معاملات')}>
        <bdi title={num(b.value)}>{compact(b.value, fa)}</bdi> {unit(t)}
      </Row>
      <Row label={t('Traded sessions', 'جلسات دارای معامله')}>{num(stock.sessions)}</Row>
      <Row label={t('Coverage', 'بازهٔ داده‌ها')}>
        <span>
          {date(stock.start, fa)} – {date(stock.end, fa)}
        </span>
      </Row>
    </section>
  )
}
export function Overview(m: Market) {
  const { t, fa, go } = useUI()
  const latest = m.bars.at(-1)!,
    ret = m.indicators.at(-1)!.ret_1!
  return (
    <>
      <div className="overview">
        <section className="panel market">
          <div className="quotes">
            <Metric label={t('Official closing price', 'قیمت پایانی')}>
              <bdi>{num(latest.close)}</bdi> <small>{unit(t)}</small>
              <Change value={ret} />
            </Metric>
            <Metric label={t('Last traded price', 'آخرین قیمت معامله')}>
              {num(latest.last)} <small>{unit(t)}</small>
            </Metric>
            <Metric label={t('Volume', 'حجم معاملات')}>
              <bdi title={num(latest.volume)}>{compact(latest.volume, fa)}</bdi>
            </Metric>
            <Metric label={t('Transactions', 'تعداد معاملات')}>{num(latest.transactions)}</Metric>
          </div>
          <History market={m} />
        </section>
        <aside>
          <Summary f={m.forecast} />
          <Activity market={m} />
        </aside>
      </div>
      <details className="panel quality">
        <summary>
          <Database />
          {t('Data quality & instrument', 'کیفیت داده‌ها و مشخصات نماد')}
          <span>
            {m.stock.source} · {m.stock.sessions} {t('sessions', 'جلسه')}
          </span>
          <ChevronRight />
        </summary>
        <div className="qualityBody">
          <Row label={t('Instrument ID', 'شناسهٔ ابزار')}>
            <bdi>{m.stock.instrument_id}</bdi>
          </Row>
          <Row label={t('Missing values', 'مقادیر گمشده')}>
            {Object.values(m.stock.audit.missing).reduce((a, b) => a + b, 0)}
          </Row>
          <Row label={t('Longest gap (days)', 'طولانی‌ترین وقفه (روز)')}>
            {m.stock.audit.max_gap_days}
          </Row>
          <button className="textBtn" onClick={() => go('research')}>
            {t('Cleaning log', 'گزارش پاک‌سازی')}
            <ArrowRight />
          </button>
        </div>
      </details>
    </>
  )
}
function Projection({ m, f }: { m: Market; f: Valid }) {
  const { t, fa } = useUI()
  const recent = m.bars.slice(-32)
  const values = [...recent.map((x) => x.close), f.expected_price_irr]
  const min = Math.min(...values),
    max = Math.max(...values)
  const y = (n: number) => 165 - (130 * (n - min)) / (max - min || 1)
  const last = recent.at(-1)!
  return (
    <div className="projection">
      <svg
        style={{ direction: 'ltr' }}
        viewBox="0 0 620 195"
        role="img"
        aria-label={t(
          'Recent official prices with one forecast point',
          'قیمت‌های پایانی اخیر و یک نقطهٔ پیش‌بینی',
        )}
      >
        {[35, 100, 165].map((v) => (
          <path key={v} d={'M0 ' + v + 'H620'} stroke="var(--line)" strokeDasharray="4 5" />
        ))}
        <polyline
          fill="none"
          stroke="var(--teal)"
          strokeWidth="3"
          points={recent.map((b, i) => i * 17 + ',' + y(b.close)).join(' ')}
        />
        <circle cx="527" cy={y(last.close)} r="5" fill="var(--teal)" />
        <line
          x1="527"
          y1={y(last.close)}
          x2="597"
          y2={y(f.expected_price_irr)}
          stroke="var(--gold)"
          strokeWidth="2"
          strokeDasharray="5 6"
        />
        <path
          transform={'translate(597 ' + y(f.expected_price_irr) + ')'}
          fill="var(--gold)"
          d="M0 -8L8 0L0 8L-8 0Z"
        />
        <text x="612" textAnchor="end" y={y(f.expected_price_irr) - 16} fill="var(--gold)" fontSize="14">
          {num(f.expected_price_irr, 2)}
        </text>
        <text x="0" y="188" fill="var(--muted)" fontSize="12">
          {date(recent[0].date, fa)}
        </text>
        <text x="550" y="188" textAnchor="end" fill="var(--muted)" fontSize="12">
          {date(last.date, fa)}
        </text>
      </svg>
      <div className="legends">
        <span>
          <i className="sw teal" />
          {t('Observed official close', 'قیمت پایانی مشاهده‌شده')}
        </span>
        <span>
          <i className="diamond" />
          {t('Next-session estimate', 'برآورد جلسهٔ بعد')}
        </span>
      </div>
    </div>
  )
}
export function ForecastPage(m: Market) {
  const { t, fa, go } = useUI()
  const f = m.forecast
  if (f.status !== 'ok') return <ShortHistory f={f} />
  const cls = f.historical.classification.test,
    reg = f.historical.regression.test
  return (
    <div className="page">
      <div className="heading">
        <h2>
          <BrainCircuit />
          {t('AI Forecast', 'پیش‌بینی هوش مصنوعی')}
        </h2>
        <span className="tag">
          <Clock3 />
          {f.model_version}
        </span>
      </div>
      <div className="twocol prediction">
        <section className="panel panelPad">
          <h3>{t('Official closing price forecast', 'پیش‌بینی قیمت پایانی')}</h3>
          <div className="forecastQuotes">
            <Estimate f={f} />
            <Metric label={t('Observed close', 'قیمت پایانی مشاهده‌شده')}>
              {num(f.current_close_irr)} <small>{unit(t)}</small>
            </Metric>
          </div>
          <Projection m={m} f={f} />
        </section>
        <section className="panel panelPad">
          <h3>{t('Price direction', 'جهت تغییر قیمت')}</h3>
          <Probabilities f={f} />
          <p className="muted">
            {t(
              'Non-upward includes flat and falling prices. These uncalibrated probabilities describe direction, not the chance of hitting the exact price.',
              'عدم افزایش شامل افت و ثبات قیمت است. این احتمال‌ها کالیبره نشده‌اند و فقط به جهت حرکت مربوط‌اند، نه رسیدن به قیمت مشخص.',
            )}
          </p>
        </section>
      </div>
      <section className="panel panelPad">
        <div className="heading">
          <h2>
            <Scale />
            {t('Historical test performance', 'عملکرد در دورهٔ آزمون')}
          </h2>
          <button className="textBtn" onClick={() => go('lab')}>
            {t('Model Laboratory', 'آزمایشگاه مدل‌ها')}
            <ArrowRight />
          </button>
        </div>
        <div className="modelStats">
          <Metric label={t('Classifier', 'مدل جهت')}>{model(f.classification_model, t)}</Metric>
          <Metric label={t('Test accuracy', 'دقت آزمون')}>{pct(cls.accuracy)}</Metric>
          <Metric label={t('Macro F1', 'میانگین F1')}>{num(cls.macro_f1, 4)}</Metric>
          <Metric label={t('Regressor', 'مدل بازده')}>{model(f.regression_model, t)}</Metric>
          <Metric label={t('Return MAE', 'خطای مطلق بازده')}>
            {num(reg.return_mae_pp, 4)} <small>{t('pp', 'واحد درصد')}</small>
          </Metric>
          <Metric label={t('Test samples', 'نمونه‌های آزمون')}>{cls.n}</Metric>
        </div>
        <p className="info">
          <Info />
          {t(
            'These scores measure earlier models on held-out sessions. They do not measure certainty in this forecast.',
            'این امتیازها عملکرد مدل‌های قبلی در دورهٔ آزمون را نشان می‌دهند و معیار اطمینان به پیش‌بینی فعلی نیستند.',
          )}
        </p>
      </section>
      <div className="strip">
        <Layers3 />
        {t('Inference models were refitted on all', 'مدل‌های پیش‌بینی با تمام')} {m.stock.labeled}{' '}
        {t('labeled rows through', 'نمونهٔ برچسب‌دار تا تاریخ')} {date(f.last_completed_session, fa)}
        {t(' after evaluation.', ' پس از ارزیابی دوباره آموزش دیدند.')}
      </div>
    </div>
  )
}
