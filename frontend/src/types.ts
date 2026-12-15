export type Stock = {
  symbol: string
  company: string
  company_en: string
  exchange: string
  instrument_id: string
  instrument_code: string
  sessions: number
  start: string
  end: string
  status: 'ok' | 'insufficient_data'
}
export type Project = {
  snapshot: string
  version: string
  acquired: number
  evaluated: number
  predictors: number
  experiments: number
  figures: number
  macro: Record<Task, Record<Stage, Metrics>>
}
export type Partition = {
  samples: number
  start: string
  end: string
  last_target: string
  classes: Record<string, number>
}
export type Detail = Stock & {
  raw_rows: number
  source: string
  partitions: Record<string, Partition>
  features: string[]
  warmup: number
  usable: number
  labeled: number
  purged: string[]
  figures: string[]
  audit: {
    missing: Record<string, number>
    duplicate_dates: string[]
    max_gap_days: number
    outside_range: string[]
    operations: { removed: number; before: number; after: number }[]
  }
}
export type Bar = {
  date: string
  open: number
  high: number
  low: number
  last: number
  close: number
  volume: number
  value: number
  transactions: number
}
export type Features = Record<string, number | null>
export type Forecast = {
  symbol: string
  model_version: string
  last_completed_session: string
  source_timestamp_utc: string
} & (
  | { status: 'insufficient_data'; counts: number[]; minimum: number[] }
  | {
      status: 'ok'
      current_close_irr: number
      expected_price_irr: number
      expected_return: number
      probability_up: number
      probability_non_up: number
      classification_model: string
      regression_model: string
      direction_disagreement: boolean
      historical: Record<Task, Record<Stage, Metrics>>
    }
)
export type Market = { stock: Detail; bars: Bar[]; indicators: Features[]; forecast: Forecast }
export type Task = 'classification' | 'regression'
export type Stage = 'validation' | 'test'
export type Metrics = Record<string, number | null> & { n: number }
export type Parameters = Record<string, number | string | null>
export type Evaluation = {
  selection: Record<Task, { families: Record<string, { params: Parameters; draw: number }> }>
  leaderboard: Record<Task, Record<Stage, { model: string; baseline: boolean; selected: boolean }[]>>
} & Record<
  Task,
  {
    champion: string
    diagnostic_model: string
    importance: { feature: string; mean: number; std: number }[]
  } & Record<Stage, Record<string, Metrics>>
>
export type Trial = {
  task: Task
  family: string
  draw: number
  params: Parameters
  fit_seconds: number
  validation: Metrics | null
  failure: string | null
}
export type Subsets = { subsets: Record<string, { n: number } & Record<Task, Record<string, Metrics>>> }
export type Prediction = {
  target_date: string
  target_price: number
  target_return: number
  close: number
} & Record<string, number>
export type Study = {
  evaluation: Evaluation
  experiments: { attempts: Trial[] }
  sensitivity: Subsets
  predictions: Prediction[]
}
export type Translate = (en: string, fa: string) => string
