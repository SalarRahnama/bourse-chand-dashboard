import { useState } from 'react'
import { Award, ChevronRight, FlaskConical, Info, SlidersHorizontal } from 'lucide-react'
import type { Market, Metrics, Stage, Study, Task, Translate } from './types'
import { Comparison } from './Charts'
import { Metric, model, num, params, pct, Tabs, useUI } from './ui'
import { feature, Gallery } from './Research'

const cFields = ['accuracy', 'macro_f1', 'balanced_accuracy', 'roc_auc', 'brier']
const rFields = ['return_mae_pp', 'return_rmse_pp', 'return_r2', 'price_mae', 'price_rmse', 'price_r2']
function titles(t: Translate): Record<string, string> {
  return {
    accuracy: t('Accuracy', 'دقت'),
    macro_f1: t('Macro F1', 'میانگین F1'),
    balanced_accuracy: t('Bal. acc.', 'دقت متوازن'),
    roc_auc: t('ROC AUC', 'مساحت ROC'),
    brier: t('Brier', 'بریر'),
    return_mae_pp: t('MAE · pp', 'خطای مطلق · و.د'),
    return_rmse_pp: t('RMSE · pp', 'جذر خطا · و.د'),
    return_r2: t('Return R²', 'R² بازده'),
    price_mae: t('MAE · IRR', 'خطای مطلق · ریال'),
    price_rmse: t('RMSE · IRR', 'جذر خطا · ریال'),
    price_r2: t('Price R²', 'R² قیمت'),
  }
}
const score = (r: Metrics, k: string) =>
  k.includes('accuracy') ? pct(r[k]) : num(r[k], k === 'price_mae' || k === 'price_rmse' ? 2 : 4)
type Props = { study: Study; task: Task }
function Trials({ study, task }: { study: Study; task: Task }) {
  const { t } = useUI()
  const [filter, choose] = useState('all')
  const selected = study.evaluation.selection[task].families
  const key = task === 'classification' ? 'macro_f1' : 'return_mae_pp'
  const rows = study.experiments.attempts.filter(
    (a) => a.task === task && (filter === 'all' || filter === a.family),
  )
  return (
    <section className="panel padTable">
      <div className="heading">
        <h3>
          {t('Validation experiments', 'آزمایش‌های اعتبارسنجی')} · {rows.length}
        </h3>
        <select
          aria-label={t('Filter models', 'فیلتر مدل‌ها')}
          value={filter}
          onChange={(e) => choose(e.target.value)}
        >
          <option value="all">{t('All models', 'همهٔ مدل‌ها')}</option>
          {Object.keys(selected).map((name) => (
            <option key={name} value={name}>
              {model(name, t)}
            </option>
          ))}
        </select>
      </div>
      <div className="scroll">
        <table>
          <thead>
            <tr>
              {[
                t('Family', 'مدل'),
                t('Parameters', 'پارامترها'),
                titles(t)[key],
                t('Fit (ms)', 'آموزش (میلی‌ثانیه)'),
                t('Selection', 'انتخاب'),
                t('Outcome', 'نتیجه'),
              ].map((h) => (
                <th key={h}>{h}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((a) => (
              <tr key={a.family + a.draw}>
                <td>{model(a.family, t)}</td>
                <td className="parameter">
                  <bdi>{params(a.params, t)}</bdi>
                </td>
                <td>{a.validation ? score(a.validation, key) : '—'}</td>
                <td>{num(1000 * a.fit_seconds, 2)}</td>
                <td>
                  {selected[a.family].draw === a.draw ? (
                    <span className="winner">
                      {a.family === study.evaluation[task].champion
                        ? t('Champion', 'برگزیده')
                        : t('Family pick', 'منتخب خانواده')}
                    </span>
                  ) : (
                    '—'
                  )}
                </td>
                <td>{a.failure ?? t('Passed', 'موفق')}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
function Importance({ study, task }: Props) {
  const { t } = useUI()
  const rows = study.evaluation[task].importance
  const scale = Math.max(...rows.map((r) => Math.abs(r.mean)))
  const isC = task === 'classification'
  return (
    <section className="panel panelPad">
      <h3>
        {t('Permutation importance', 'اهمیت ویژگی‌ها با جابه‌جایی مقادیر')} ·{' '}
        {model(study.evaluation[task].diagnostic_model, t)}
      </h3>
      <p className="muted">
        {isC
          ? t('Mean loss of macro F1', 'میانگین افت F1')
          : t('Mean increase in return MAE (pp)', 'میانگین افزایش خطای مطلق بازده (واحد درصد)')}{' '}
        ·{' '}
        {t(
          '10 shuffles per feature on the frozen test model. Associations are not causal.',
          '۱۰ جابه‌جایی برای هر ویژگی روی مدل ثابت آزمون. این وابستگی‌ها علّی نیستند.',
        )}
      </p>
      {rows.map((v) => {
        const [title, desc] = feature(v.feature, t)
        return (
          <div className="importance" key={v.feature}>
            <div>
              <b>{title}</b>
              <small>{desc}</small>
            </div>
            <div className="hBar">
              <i
                style={{
                  width: (Math.abs(v.mean) / scale) * 100 + '%',
                  background: v.mean < 0 ? 'var(--gold)' : 'var(--teal)',
                }}
              />
            </div>
            <bdi dir="ltr">{num(v.mean * (isC ? 1 : 100), 4)}</bdi>
          </div>
        )
      })}
    </section>
  )
}

function Sensitivity({ study, task }: Props) {
  const { t } = useUI()
  const winner = study.evaluation[task].champion
  const key = task === 'classification' ? 'macro_f1' : 'return_mae_pp'
  return (
    <section className="panel panelPad">
      <h3>{t('Sensitivity to gaps and reference changes', 'حساسیت به وقفه‌ها و تغییر قیمت مرجع')}</h3>
      <p className="muted">
        {t(
          'Each exclusion is applied separately after evaluation. These future-dependent flags never enter the models.',
          'هر حذف جداگانه پس از ارزیابی اعمال شد. این نشانه‌های وابسته به آینده ورودی مدل نیستند.',
        )}
      </p>
      <table>
        <thead>
          <tr>
            <th>{t('Test subset', 'زیرمجموعهٔ آزمون')}</th>
            <th>{t('Samples', 'نمونه‌ها')}</th>
            <th>{titles(t)[key]}</th>
          </tr>
        </thead>
        <tbody>
          {Object.entries(study.sensitivity.subsets).map(([name, v]) => (
            <tr key={name}>
              <td>
                {name === 'all'
                  ? t('All sessions', 'همهٔ جلسات')
                  : name === 'gap_le_7'
                    ? t('Gap ≤ 7 days', 'وقفه حداکثر ۷ روز')
                    : t('No target reference break', 'بدون تغییر قیمت مرجع جلسهٔ هدف')}
              </td>
              <td>{v.n}</td>
              <td>{score(v[task][winner], key)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}
function Results({ study, task, market }: Props & { market: Market }) {
  const { t } = useUI()
  const [stage, period] = useState<Stage>('test'),
    [returns, show] = useState('price')
  const isC = task === 'classification',
    e = study.evaluation,
    d = e[task],
    winner = d.champion
  const board = e.leaderboard[task][stage],
    metrics = d[stage],
    best = e.leaderboard[task].test[0].model
  const [chosen, setChosen] = useState(winner)
  const key = isC ? 'macro_f1' : 'return_mae_pp',
    fields = isC ? cFields : rFields
  const champ = metrics[winner],
    labels = titles(t)
  const matrix = (metrics[chosen] as unknown as { confusion_matrix: number[][] }).confusion_matrix
  const paramsChosen = e.selection[task].families[chosen].params
  const baseline = isC ? 'direction' : 'previous'
  const lost = isC
    ? d.test[winner].macro_f1! < d.test.direction.macro_f1!
    : d.test[winner].return_mae_pp! > d.test.previous.return_mae_pp!
  const directionLabels = [t('Non-up', 'عدم رشد'), t('Up', 'رشد')]
  return (
    <>
      <section className="scorecard panel">
        <div className="selected">
          <Award />
          <div>
            <small>{t('Validation champion', 'منتخب اعتبارسنجی')}</small>
            <strong>{model(winner, t)}</strong>
          </div>
        </div>
        <Metric label={t('Validation', 'اعتبارسنجی') + ' · ' + labels[key]}>
          {score(d.validation[winner], key)}
        </Metric>
        <Metric label={t('Test', 'آزمون') + ' · ' + labels[key]}>{score(d.test[winner], key)}</Metric>
        <Metric label={t('Best observed test', 'بهترین نتیجهٔ آزمون')}>
          {model(best, t)}
          <small>{score(d.test[best], key)}</small>
        </Metric>
      </section>
      <div className="panel padTable">
        <div className="heading">
          <h3>
            {t('Model comparison', 'مقایسهٔ مدل‌ها')}{' '}
            <span className="tag">
              {champ.n} {t('samples', 'نمونه')}
            </span>
          </h3>
          <Tabs
            active={stage}
            onChange={period}
            items={[
              ['validation', t('Validation', 'اعتبارسنجی')],
              ['test', t('Test', 'آزمون')],
            ]}
          />
        </div>
        <div className="scroll">
          <table className="board">
            <thead>
              <tr>
                <th>{t('Model family', 'خانوادهٔ مدل')}</th>
                {fields.map((k) => (
                  <th key={k} className={k === key ? 'em' : ''}>
                    {labels[k]}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {board.map((row) => (
                <tr
                  key={row.model}
                  className={chosen === row.model ? 'chosen' : ''}
                  onClick={() => setChosen(row.model)}
                >
                  <td>
                    <button onClick={() => setChosen(row.model)} aria-pressed={chosen === row.model}>
                      <ChevronRight />
                      {model(row.model, t)}
                      {row.selected && <Award />}
                      {row.baseline && <small>{t('Baseline', 'پایه')}</small>}
                    </button>
                  </td>
                  {fields.map((k) => (
                    <td key={k} className={k === key ? 'em' : ''}>
                      {k === key && (
                        <span className="miniBar">
                          <i
                            style={{
                              width:
                                (100 * (metrics[row.model][k] ?? 0)) /
                                  (isC ? 1 : Math.max(...board.map((r) => metrics[r.model][k] ?? 0))) +
                                '%',
                            }}
                          />
                        </span>
                      )}
                      <bdi>{score(metrics[row.model], k)}</bdi>
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="paramLine">
          <SlidersHorizontal />
          <b>{model(chosen, t)}</b>
          <bdi>{params(paramsChosen, t)}</bdi>
        </div>
      </div>
      <p className="info">
        <Info />
        {isC
          ? t(
              'Macro F1 is the selection metric. Up includes a probability tie at 0.50.',
              'معیار انتخاب میانگین F1 است. احتمال دقیقاً ۰٫۵۰ در گروه رشد قرار می‌گیرد.',
            )
          : t(
              'Lower return MAE is better. pp = percentage points. High price R² alone does not establish forecasting skill.',
              'خطای مطلق کمتر بهتر است. و.د یعنی واحد درصد. ضریب تعیین بالای قیمت به‌تنهایی نشانهٔ قدرت پیش‌بینی نیست.',
            )}{' '}
        {lost && (
          <strong>
            {model(baseline, t)}{' '}
            {t('beat the selected model on test.', 'در آزمون از مدل منتخب بهتر بود.')}
          </strong>
        )}
      </p>
      {isC ? (
        <div className="labgrid">
          <section className="panel panelPad">
            <h3>
              {t('Confusion matrix', 'ماتریس درهم‌ریختگی')} · {model(chosen, t)}
            </h3>
            <p className="muted">
              {stage === 'test' ? t('Test', 'آزمون') : t('Validation', 'اعتبارسنجی')} ·{' '}
              {t('Rows are actual, columns predicted.', 'سطرها واقعی و ستون‌ها پیش‌بینی‌شده‌اند.')}
            </p>
            <div className="matrix">
              <span />
              {directionLabels.map((l) => (
                <span key={l}>{l}</span>
              ))}
              {matrix.flatMap((r, i) => [
                <span key={i}>{directionLabels[i]}</span>,
                ...r.map((v, j) => (
                  <b key={i + '-' + j} className={i === j ? 'hit' : ''}>
                    {v}
                  </b>
                )),
              ])}
            </div>
          </section>
          <section className="panel panelPad">
            <h3>
              {t('Champion diagnostics', 'بررسی مدل منتخب')} · {model(winner, t)}
            </h3>
            <Gallery stock={market.stock} names={['cp04-roc', 'cp04-reliability', 'cp04-confusion']} />
          </section>
        </div>
      ) : (
        <section className="panel panelPad">
          <div className="heading">
            <h3>
              {t('Test predictions', 'پیش‌بینی‌های آزمون')} · {model(winner, t)}
            </h3>
            <Tabs
              active={returns}
              onChange={show}
              items={[
                ['price', t('Price · IRR', 'قیمت · ریال')],
                ['returns', t('Return · %', 'بازده · درصد')],
              ]}
            />
          </div>
          <Comparison rows={study.predictions} name={winner} returns={returns === 'returns'} />
          <Gallery stock={market.stock} names={['cp04-residuals', 'cp04-rolling']} />
        </section>
      )}
      <Sensitivity study={study} task={task} />
    </>
  )
}
export function Lab({ market, study }: { market: Market; study: Study }) {
  const { t } = useUI()
  const [task, change] = useState<Task>('classification'),
    [section, view] = useState('results')
  return (
    <div className="page">
      <div className="heading">
        <h2>
          <FlaskConical />
          {t('Model Laboratory', 'آزمایشگاه مدل‌ها')}
        </h2>
        <Tabs
          active={task}
          onChange={change}
          items={[
            ['classification', t('Classification', 'طبقه‌بندی')],
            ['regression', t('Regression', 'رگرسیون')],
          ]}
        />
      </div>
      <div className="labnav">
        <Tabs
          active={section}
          onChange={view}
          items={[
            ['results', t('Performance', 'عملکرد')],
            ['experiments', t('Experiments', 'آزمایش‌ها')],
            ['importance', t('Feature importance', 'اهمیت ویژگی‌ها')],
          ]}
        />
      </div>
      {section === 'results' ? (
        <Results key={task} study={study} task={task} market={market} />
      ) : section === 'experiments' ? (
        <Trials key={task} study={study} task={task} />
      ) : (
        <Importance study={study} task={task} />
      )}
    </div>
  )
}
