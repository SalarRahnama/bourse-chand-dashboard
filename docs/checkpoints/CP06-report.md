# CP06 · Bilingual research dashboard

**PASS · 15 December 2026.** The dashboard presents the original CP04 snapshot through the [CP05 API](CP05-report.md). The application never acquires prices, runs a search or fits models. The four symbols remain separate. Earlier checkpoints describe the evidence available at their completion.

## Using the application

Follow the [installation and startup guide](../../README.md). On the prepared computer, run `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start.ps1` from the repository. Startup checks dependencies and snapshot integrity. One loopback process serves the production build and API at http://127.0.0.1:8000. Missing files require restoration from the qualified local copy. No network service or external font provider is needed for the presentation.

React 19, TypeScript, Vite, ECharts and Lucide share a compact navigation bar. CSS variables define the dark navy and light palettes. Turquoise identifies observations, amber marks forecasts and blue distinguishes comparison series. Inter and Vazirmatn ship with the application. The selected symbol, language and theme persist locally. Persian reverses the interface while charts retain chronological left-to-right order. The calendar remains Gregorian. Original PNGs retain their English lettering and have localized controls.

|Section|Evidence and interactions|
|---|---|
|Stock Overview|Clean sessions and CP03 features joined by date. Candles close at the last trade. The official close has its own series. Toggle the 20-session mean, recovered as close / (1 + sma_gap_20). Switch to RSI, normalized MACD and signal, volatility or returns.|
|AI Forecast|Frozen next-session price, return, uncalibrated direction probabilities, model metadata and historical scores. Only a separate marker represents the forecast. Short histories show counts and thresholds.|
|Model Laboratory|Compare validation and test tables, inspect the selected settings, filter trials, view confusion counts, regression traces, diagnostic figures, feature importance and retrospective sensitivity subsets.|
|Research|Ten steps connect cleaning, features, labels, partitions and model selection to the frozen results. Project counts come from verified manifests, logs and available files.|

Use the mouse wheel and drag to navigate the historical chart or focus it and use plus, minus and left/right arrows. Escape closes expanded views. Session spacing compresses non-trading periods. A dashed marker on the price chart flags a gap longer than seven days without attributing a cause. IRR denotes rials. Return errors marked pp are percentage points.

## Qualification

The Windows startup script launched the actual production app. Python 3.11.9 passed `python -m pip check`, all 48 pytest cases, `python -m scripts.verify`, `python -m scripts.verify_cp04` and `python -m backend.services`. The two research verifiers covered 1,874 sessions, 40 data and feature figures, 42 persisted models and 36 modeling figures. No input changed.

With Node 24.12.0 and npm 11.6.2, run these checks from the repository with the local server running.

```powershell
npm.cmd --prefix frontend run typecheck
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run test:browser
```

TypeScript, ESLint, production build and five Chrome scenarios passed. The build issued a size advisory for the 589 kB minified chart chunk. Browser checks covered all four symbols, unsupported search, both themes, keyboard controls, zoom and pan, the three private forecast files, model comparisons, all ten research steps, RTL navigation at 820 × 1100, and a deliberately interrupted health request followed by recovery. No unexpected console errors or external page requests occurred. Eight 1440 × 975 screenshots stay in the ignored local screenshots directory.

## Interpretation

Validation selected the champions. Test leaders can differ. The evaluation models used earlier partitions, while inference used all eligible historical labels. Prior descriptive analysis and eligibility checks exposed test aggregates. Three independently fitted stocks share market conditions. Results cannot establish profitability or the likelihood of reaching a specific forecast price. See [CP04](CP04-report.md) for measured baseline exceptions and sensitivity results. This implementation stops at CP06.
