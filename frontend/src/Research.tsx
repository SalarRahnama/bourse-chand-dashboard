import { useRef, useState } from 'react'
import { BookOpen, ChevronRight, Images, X, Info } from 'lucide-react'
import type { Detail, Market, Project, Study, Translate } from './types'
import { date, Metric, model, num, params, pct, Row, useUI } from './ui'

export function feature(k: string, t: Translate) {
  const n = k.split('_').at(-1)
  if (k.startsWith('ret_'))
    return [
      t(n + '-session return', 'بازده ' + n + ' جلسه‌ای'),
      t(
        'Close divided by the close ' + n + ' sessions ago, minus one.',
        'قیمت پایانی تقسیم بر قیمت پایانی ' + n + ' جلسه پیش، منهای یک.',
      ),
    ]
  if (k.startsWith('sma_gap'))
    return [
      t('Distance from SMA ', 'فاصله از میانگین ') + n,
      t(
        'Close divided by the mean of the last ' + n + ' closes, minus one.',
        'قیمت پایانی تقسیم بر میانگین ' + n + ' قیمت پایانی اخیر، منهای یک.',
      ),
    ]
  const definitions: Record<string, string[]> = {
    rsi_14: [
      t('Relative strength · 14', 'قدرت نسبی ۱۴'),
      t(
        '100 × Wilder gains / (gains + losses), 50 if flat.',
        '۱۰۰ برابر نسبت رشد هموارشده به مجموع رشد و افت با روش وایلدر، در حالت ثابت ۵۰.',
      ),
    ],
    macd: [
      'MACD',
      t(
        'Difference between 12 and 26 session EMAs divided by close.',
        'اختلاف میانگین نمایی ۱۲ و ۲۶ جلسه تقسیم بر قیمت پایانی.',
      ),
    ],
    macd_signal: [
      t('MACD signal', 'سیگنال مکدی'),
      t(
        '9-session EMA of the raw EMA spread divided by close.',
        'میانگین نمایی ۹ جلسهٔ اختلاف خام دو میانگین، تقسیم بر قیمت پایانی.',
      ),
    ],
    vol_20: [
      t('Rolling volatility', 'نوسان غلتان'),
      t(
        'Sample standard deviation of 20 one-session returns.',
        'انحراف معیار نمونه‌ای ۲۰ بازده تک‌جلسه‌ای.',
      ),
    ],
    atr_14: [
      t('Average true range', 'میانگین دامنهٔ واقعی'),
      t(
        '14-session Wilder average of the range including the prior close, divided by close.',
        'میانگین وایلدر ۱۴ جلسه‌ای دامنه با احتساب قیمت پایانی قبل، تقسیم بر قیمت پایانی.',
      ),
    ],
    log_volume_change: [
      t('Log volume change', 'تغییر لگاریتمی حجم'),
      t('Natural log of the ratio of successive volumes.', 'لگاریتم طبیعی نسبت حجم دو جلسهٔ متوالی.'),
    ],
    relative_volume: [
      t('Relative volume', 'حجم نسبی'),
      t('Volume divided by the mean of the prior 20 volumes.', 'حجم تقسیم بر میانگین حجم ۲۰ جلسهٔ قبل.'),
    ],
    range: [
      t('Daily range', 'دامنهٔ روز'),
      t('High minus low, divided by open.', 'اختلاف بیشینه و کمینه تقسیم بر قیمت اولین معامله.'),
    ],
    body: [
      t('Candle body', 'بدنهٔ شمع'),
      t(
        'Last trade minus open, divided by open.',
        'اختلاف آخرین و اولین معامله تقسیم بر قیمت اولین معامله.',
      ),
    ],
    open_gap: [
      t('Opening gap', 'شکاف آغاز معاملات'),
      t(
        'Open divided by the previous official close, minus one.',
        'قیمت اولین معامله تقسیم بر قیمت پایانی پیشین، منهای یک.',
      ),
    ],
    last_gap: [
      t('Last trade gap', 'فاصلهٔ آخرین معامله'),
      t(
        'Last trade divided by the official close, minus one.',
        'آخرین معامله تقسیم بر قیمت پایانی، منهای یک.',
      ),
    ],
  }
  return definitions[k]
}
export function Gallery({ stock, names }: { stock: Detail; names?: string[] }) {
  const { t } = useUI()
  const [active, set] = useState(''),
    [failed, fail] = useState(false)
  const ref = useRef<HTMLDialogElement>(null)
  const titles = t(
    'Official price|Volume|Daily returns|Missing values|Statistics|Volatility|Correlations|Features|Class counts|Splits|Classification|Regression|Confusion matrix|ROC curve|Reliability|Price predictions|Return predictions|Residuals|Feature importance|Search|Rolling error|Sensitivity',
    'قیمت پایانی|حجم|بازده روزانه|مقادیر گمشده|آمار توصیفی|نوسان|همبستگی|ویژگی‌ها|فراوانی طبقات|بخش‌ها|طبقه‌بندی|رگرسیون|ماتریس درهم‌ریختگی|منحنی ROC|اعتبار احتمال‌ها|پیش‌بینی قیمت|پیش‌بینی بازده|باقیمانده‌ها|اهمیت ویژگی‌ها|جست‌وجو|خطای غلتان|حساسیت',
  ).split('|')
  const title = (k: string) => titles[stock.figures.indexOf(k)]
  return (
    <div className="gallery">
      {(names ?? stock.figures).map((k) => (
        <button
          key={k}
          onClick={() => {
            fail(false)
            set(k)
            ref.current?.showModal()
          }}
        >
          <Images />
          {title(k)}
          <ChevronRight />
        </button>
      ))}
      <dialog ref={ref} onClose={() => set('')}>
        {active && (
          <>
            <div className="heading">
              <h3>
                {stock.symbol} · {title(active)}
              </h3>
              <button
                className="icon"
                aria-label={t('Close', 'بستن')}
                onClick={() => ref.current?.close()}
              >
                <X />
              </button>
            </div>
            {failed ? (
              <p>{t('Figure unavailable', 'نمودار در دسترس نیست')}</p>
            ) : (
              <img
                src={'/api/stocks/' + encodeURIComponent(stock.symbol) + '/figures/' + active}
                alt={title(active)}
                onError={() => fail(true)}
              />
            )}
          </>
        )}
      </dialog>
    </div>
  )
}

export function Research({
  market,
  study,
  project: p,
}: {
  market: Market
  study: Study | null
  project: Project
}) {
  const { fa, t } = useUI(),
    s = market.stock
  const [tab, move] = useState(0)
  const c = p.macro.classification,
    r = p.macro.regression
  const partitions = [t('Training', 'آموزش'), t('Validation', 'اعتبارسنجی'), t('Test', 'آزمون')]
  const stages = [
    [
      t('Data acquisition', 'دریافت داده‌ها'),
      t(
        'Can information at the close improve on repeating the last return or direction? We collected each ordinary share separately from TSETMC, using up to three calendar years of daily records.',
        'آیا اطلاعات پایان جلسه از تکرار جهت یا بازده پیشین مفیدتر است؟ داده‌های روزانهٔ هر سهم عادی تا سقف سه سال تقویمی به‌صورت جداگانه از TSETMC دریافت شد.',
      ),
    ],
    [
      t('Exploratory analysis', 'تحلیل اکتشافی'),
      t(
        'We checked missing fields, duplicates, price ranges, traded volume, reference changes and calendar gaps. Long gaps may indicate suspensions or missing coverage.',
        'مقادیر گمشده، تکرار، دامنهٔ قیمت، حجم، تغییر قیمت مرجع و وقفه‌ها بررسی شدند. وقفهٔ طولانی ممکن است ناشی از توقف یا نقص پوشش داده‌ها باشد.',
      ),
    ],
    [
      t('Data cleaning', 'پاک‌سازی داده‌ها'),
      t(
        'Keep traded sessions only. Validate open and last trade against high and low. The official close can lie outside that range. No interpolation or backward fills.',
        'فقط جلسات دارای معامله نگه داشته شد. اولین و آخرین معامله باید در دامنهٔ روز باشند. قیمت پایانی ممکن است خارج از آن باشد. بدون درون‌یابی و پر کردن از آینده.',
      ),
    ],
    [
      t('Feature engineering', 'ساخت ویژگی‌ها'),
      t(
        'Only trailing data enter the 18 predictors. No dates, identifiers or future values.',
        '۱۸ ویژگی فقط از اطلاعات در دسترس تا پایان همان جلسه ساخته شدند. تاریخ، شناسه و مقادیر آینده وارد مدل نمی‌شوند.',
      ),
    ],
    [
      t('Prediction targets', 'متغیرهای هدف'),
      t(
        'Unchanged prices were too rare for a reliable third class. We kept these observations in non-upward. Up requires a positive return. At 50% the decision is up. Regression estimates next close / current close − 1, excluding cash distributions.',
        'قیمت ثابت برای تشکیل گروه سوم بیش از حد کم بود. این نمونه‌ها در گروه عدم افزایش حفظ شدند. رشد یعنی بازده مثبت و احتمال دقیقاً ۵۰ درصد در گروه رشد است. رگرسیون نسبت قیمت پایانی بعدی به فعلی منهای یک را بدون سود نقدی برآورد می‌کند.',
      ),
    ],
    [
      t('Chronological splits', 'تقسیم زمانی'),
      t(
        'Approximate 60 / 20 / 20 splits without shuffling. Two boundary labels were purged. The eligibility minima are 250 / 50 / 50, with both classes present.',
        'تقسیم تقریبی ۶۰، ۲۰ و ۲۰ درصد بدون برهم زدن ترتیب زمانی. دو برچسب مرزی حذف شد. حداقل‌ها ۲۵۰، ۵۰ و ۵۰ نمونه با حضور هر دو گروه‌اند.',
      ),
    ],
    [
      t('Model training', 'آموزش مدل‌ها'),
      t(
        'Separate models per stock. Logistic regression and ridge use training-only scaling. Random forests and XGBoost capture interactions. Each task includes three naïve benchmarks.',
        'مدل هر سهم مستقل است. مقیاس‌بندی رگرسیون لجستیک و ریج فقط با داده‌های آموزش انجام شد. جنگل تصادفی و ایکس‌جی‌بوست تعامل‌ها را می‌آموزند. هر مسئله سه روش پایه دارد.',
      ),
    ],
    [
      t('Parameter search', 'بهینه‌سازی پارامترها'),
      t(
        'Seed 42. On validation maximize macro F1, breaking ties by lower Brier. Minimize return MAE, then RMSE. The choices were frozen before test scoring.',
        'بذر ۴۲. در اعتبارسنجی بیشترین میانگین F1 و در صورت تساوی کمترین بریر، برای بازده کمترین خطای مطلق و سپس کمترین RMSE انتخاب شد. انتخاب‌ها پیش از آزمون ثبت شدند.',
      ),
    ],
    [
      t('Final evaluation', 'ارزیابی نهایی'),
      t(
        'Refit on training and validation with boundary purges preserved. Evaluate on the later test period including price discontinuities.',
        'آموزش دوباره با دو بخش آموزش و اعتبارسنجی و با حفظ حذف‌های مرزی انجام شد. دورهٔ بعدی برای آزمون با حفظ جهش‌های قیمت به کار رفت.',
      ),
    ],
    [
      t('Forecast generation', 'تولید پیش‌بینی'),
      t(
        'After scoring, separate models were fitted to all eligible labels. They use the latest unlabeled row for the next observed trading session. Probabilities are uncalibrated.',
        'پس از ارزیابی، مدل‌های جداگانه با همهٔ برچسب‌های معتبر آموزش دیدند. آخرین ردیف بدون برچسب برای اولین جلسهٔ بعدی دارای معامله استفاده می‌شود. احتمال‌ها کالیبره نشده‌اند.',
      ),
    ],
  ]
  const ops = t(
    'Normalize fields|Sort by date|Exact duplicates|No trades|Validate prices',
    'یکسان‌سازی داده‌ها|مرتب‌سازی زمانی|تکراری‌ها|بدون معامله|کنترل قیمت‌ها',
  ).split('|')
  return (
    <div className="page research">
      <div className="heading">
        <h2>
          <BookOpen />
          {t('Research Methodology', 'روش‌شناسی پژوهش')}
        </h2>
        <button className="textBtn" onClick={() => document.getElementById('figures')?.scrollIntoView()}>
          <Images />
          {t('Figure library', 'کتابخانهٔ نمودارها')}
        </button>
      </div>
      <div className="stats panel">
        {[p.acquired, p.evaluated, p.predictors, p.experiments, p.figures].map((v, i) => (
          <Metric
            key={i}
            label={
              t(
                'Acquired stocks|Evaluated stocks|Features|Validation experiments|Research figures',
                'نمادهای دریافت‌شده|نمادهای ارزیابی‌شده|ویژگی‌ها|آزمایش‌های اعتبارسنجی|نمودارهای پژوهش',
              ).split('|')[i]
            }
          >
            {v}
          </Metric>
        ))}
      </div>
      <div className="researchGrid">
        <section className="panel steps">
          <h3>{t('Research workflow', 'مراحل پژوهش')}</h3>
          {stages.map(([title], i) => (
            <button key={i} aria-pressed={tab === i} onClick={() => move(i)}>
              <bdi>{String(i + 1).padStart(2, '0')}</bdi>
              {title}
              <ChevronRight />
            </button>
          ))}
        </section>
        <section className="panel panelPad method">
          <small>
            {s.symbol} · {t('STEP', 'مرحلهٔ')} {tab + 1} / 10
          </small>
          <h2>{stages[tab][0]}</h2>
          <p>{stages[tab][1]}</p>
          {tab === 0 && (
            <>
              <Row label={t('Instrument', 'شناسهٔ ابزار')}>{s.instrument_id}</Row>
              <Row label={t('Coverage', 'بازه')}>
                {date(s.start, fa)} – {date(s.end, fa)}
              </Row>
              <Row label={t('Source rows in window', 'ردیف خام در بازه')}>{s.raw_rows}</Row>
              <Row label={t('Traded sessions', 'جلسات دارای معامله')}>{s.sessions}</Row>
            </>
          )}
          {tab === 1 && (
            <>
              <Row label={t('Missing values', 'مقادیر گمشده')}>
                {Object.values(s.audit.missing).reduce((a, b) => a + b, 0)}
              </Row>
              <Row label={t('Duplicate dates', 'تاریخ تکراری')}>{s.audit.duplicate_dates.length}</Row>
              <Row label={t('Closes outside range', 'قیمت پایانی خارج از دامنه')}>
                {s.audit.outside_range.length}
              </Row>
              <Row label={t('Longest gap (days)', 'بیشترین وقفه (روز)')}>{s.audit.max_gap_days}</Row>
            </>
          )}
          {tab === 2 &&
            s.audit.operations.map((o, i) => (
              <Row key={i} label={ops[i]}>
                <bdi dir="ltr">
                  {o.before} → {o.after} (−{o.removed})
                </bdi>
              </Row>
            ))}
          {tab === 3 &&
            s.features.map((k) => {
              const [title, desc] = feature(k, t)
              return (
                <div className="definition" key={k}>
                  <b>{title}</b>
                  <small>{desc}</small>
                </div>
              )
            })}
          {(tab === 4 || tab === 5) && (
            <div className="scroll">
              <table>
                <thead>
                  <tr>
                    {t('Split|From|To|Down|Flat|Up|Total', 'بخش|از|تا|افت|ثابت|رشد|کل')
                      .split('|')
                      .map((h) => (
                        <th key={h}>{h}</th>
                      ))}
                  </tr>
                </thead>
                <tbody>
                  {Object.values(s.partitions).map((b, i) => (
                    <tr key={i}>
                      {[
                        partitions[i],
                        b.start,
                        b.end,
                        b.classes[-1],
                        b.classes[0],
                        b.classes[1],
                        b.samples,
                      ].map((v, j) => (
                        <td key={j}>{v}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          {tab >= 6 &&
            (!study ? (
              <p className="warning">
                {t('Insufficient data for this stock.', 'دادهٔ این نماد برای مدل‌سازی کافی نیست.')}
              </p>
            ) : (
              <>
                {(['classification', 'regression'] as const).map((task) => {
                  const data = study.evaluation[task],
                    n = data.champion
                  return (
                    <div className="definition" key={task}>
                      <b>
                        {model(n, t)} ·{' '}
                        {task === 'classification' ? t('Direction', 'جهت') : t('Return', 'بازده')}
                      </b>
                      <small>
                        <bdi>{params(study.evaluation.selection[task].families[n].params, t)}</bdi>
                      </small>
                      <small>
                        {task === 'classification'
                          ? t('Test macro F1', 'میانگین F1 آزمون') + ' ' + num(data.test[n].macro_f1, 4)
                          : t('Test return MAE (pp)', 'خطای مطلق بازده آزمون (واحد درصد)') +
                            ' ' +
                            num(data.test[n].return_mae_pp, 4)}
                      </small>
                    </div>
                  )
                })}
                <Row label={t('Experiments', 'آزمایش‌ها')}>{study.experiments.attempts.length}</Row>
                <Row label={t('Full-history labels', 'برچسب‌های کل سابقه')}>{s.labeled}</Row>
              </>
            ))}
          <button className="textBtn" onClick={() => move((tab + 1) % 10)}>
            {t('Next step', 'مرحلهٔ بعد')}
            <ChevronRight />
          </button>
        </section>
        <section className="panel panelPad findings">
          <h3>{t('Across the evaluated stocks', 'جمع‌بندی نمادهای ارزیابی‌شده')}</h3>
          <Row label={t('Mean test accuracy', 'میانگین دقت آزمون')}>{pct(c.test.accuracy)}</Row>
          <Row label={t('Mean test macro F1', 'میانگین F1 آزمون')}>{num(c.test.macro_f1, 4)}</Row>
          <Row label={t('MAE reduction vs zero', 'کاهش خطا نسبت به بازده صفر')}>
            {pct(r.test.relative_mae_improvement)}
          </Row>
          <p>
            {t(
              'Validation was stronger. Mean F1 fell from ',
              'عملکرد اعتبارسنجی بهتر بود. میانگین F1 از ',
            )}
            {num(c.validation.macro_f1, 4)}
            {t(' to ', ' به ')}
            {num(c.test.macro_f1, 4)}
            {t('.', ' کاهش یافت.')}
          </p>
          <p>
            {t(
              'On فولاد, last direction beat the selected classifier on test macro F1. On شپنا, repeating the last return beat the selected forest on return MAE.',
              'در فولاد تکرار جهت قبل در میانگین F1 آزمون از مدل منتخب بهتر بود. در شپنا تکرار بازده قبلی خطای مطلق کمتری از جنگل تصادفی داشت.',
            )}
          </p>
          <p>
            {t(
              'High price R² alone is weak evidence. Corporate actions and suspensions can distort price returns.',
              'ضریب تعیین بالای قیمت به‌تنهایی کافی نیست. رویدادهای شرکتی و توقف‌ها بر بازده اثر دارند.',
            )}
          </p>
        </section>
      </div>
      <div className="info">
        <Info />
        {t(
          'Only three stocks were modeled independently. Earlier analysis and eligibility checks exposed test aggregates. Selection used validation only. These findings do not establish profitability.',
          'تنها سه سهم مستقل مدل‌سازی شدند. آمار کلی آزمون پیش‌تر در تحلیل و بررسی شرایط دیده شده بود. انتخاب فقط با اعتبارسنجی انجام شد. سودآوری اثبات نشده است.',
        )}
      </div>
      <section id="figures" className="panel panelPad">
        <h3>
          <Images />
          {t('Research figures', 'نمودارهای پژوهش')} · {s.symbol}
        </h3>
        <p className="muted">
          {t(
            'Original English figures · Data and features',
            'نمودارهای اصلی انگلیسی · داده‌ها و ویژگی‌ها',
          )}
        </p>
        <Gallery stock={s} names={s.figures.filter((k) => !k.startsWith('cp04-'))} />
        {study && (
          <>
            <p className="muted">{t('Model evaluation', 'ارزیابی مدل‌ها')}</p>
            <Gallery stock={s} names={s.figures.filter((k) => k.startsWith('cp04-'))} />
          </>
        )}
      </section>
    </div>
  )
}
