# CP07 research and release qualification

**Qualified for v0.1.0 on 15 December 2026.** Salar Rahnama. Local and remote main started at `d322fc6c4773e9eebc8ad6c95d52c3d597308537` in GitHub repository 1497452620. No pre-existing tag or release matched this version.

## Evidence review

The four bounded histories contain 2,251 rows. Excluding 377 non-traded dates left 1,874 traded observations. Indicator warm-up, the latest unlabeled row and two boundary labels account for 36 observations per instrument. Of 1,730 remaining samples, 22 belong to فنقره. Its 13/4/5 split did not qualify. The 1,708 eligible samples remained in three separate stock experiments.

The logs contain 183 supervised and 18 baseline trials with no recorded failures. Recomputing the equal-stock summaries from the selected test entries gave 67.94% accuracy, 0.6495 macro F1, 1.9170 percentage points of return MAE and 22.16% mean relative MAE reduction against zero. The [CP04 report](CP04-report.md) documents the two persistence exceptions. The test period had prior descriptive and eligibility exposure. No model selection, training or market download ran for this release.

## Local academic material

Both 16-page research reports contain eight tables and eight figures each. The two widescreen presentations contain 15 slides each, including three editable tables. The figures and screenshots retain their original image content. Word and PowerPoint exported the PDFs. Visual checks covered the report pages, all slides, both Persian rehearsal documents and eight original screenshots. Alignment and slide copy were adjusted during review. Final PowerPoint text bounds passed. No dashboard defect required an application change.

The nine-page Persian speaking script budgets 13 minutes 10 seconds plus a separate four-minute [demo](../DEMO_GUIDE.md). It includes a five-minute alternative. The eight-page technical review covers 40 questions. The private deliverables directory also holds a checklist, eight screenshots, twelve selected figures and a same-machine ZIP. The outer manifest covers 35 files, including the ZIP. A second manifest covers the 212 payload entries in the archive. Both use byte lengths and SHA-256. A fresh extraction passed the backend snapshot check using the installed environment. No second-machine installation was tested.

## Executed qualification

Commands used the project root and Python 3.11.9, with UTF-8 output. The browser command used the frontend directory. The private check configuration copied the existing test cases, redirected captures to scratch space, blocked service workers and allowed only requests to http://127.0.0.1:8000. The ordinary repository command is `npm.cmd --prefix frontend run test:browser` and refreshes the local screenshots.

|Command or check|Exit|Observed outcome|
|---|---:|---|
|`.venv\Scripts\python.exe -m pip check`|0|No broken requirements|
|`.venv\Scripts\python.exe -m pytest -q`|0|48 passed, 3.69 seconds|
|`.venv\Scripts\python.exe -m scripts.verify`|0|Four histories, hashes, features, boundaries and 40 plots|
|`.venv\Scripts\python.exe -m scripts.verify_cp04`|0|42 persisted models, scores, sensitivity, forecasts and 36 figures|
|`.venv\Scripts\python.exe -m backend.services`|0|Presentation snapshot verified|
|`npm.cmd --prefix frontend run typecheck`|0|TypeScript passed|
|`npm.cmd --prefix frontend run lint`|0|ESLint passed|
|`npm.cmd --prefix frontend run build`|0|Production build passed with a chart bundle size advisory|
|`.\node_modules\.bin\playwright.cmd test --config=.vite/cp07/offline.config.js`|0|Five Chrome scenarios passed in 9.7 seconds|
|`node frontend/.vite/cp07/resources.mjs`|0|Private check decoded all 76 figures and loaded local Inter and Vazirmatn fonts|
|`Invoke-RestMethod http://127.0.0.1:8000/api/health`|0|HTTP 200, ok, verified|

After the production build, the previous loopback server stopped and `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start.ps1` started a new server. This is a long-running process. Success was measured by health and browser responses. The expected simulated failure in the retry test recovered. No unexpected console errors or external page requests occurred.

An additional comparison initially requested private model paths that the API excludes. Comparing the exposed fields with their original JSON confirmed equality across the four forecast statuses and the selected evaluation metrics. The frozen selection and evaluation hashes verified. File content digests for data, models, notebooks, results and screenshots matched before and after preparation.

## Release boundary

Only reviewed documentation and ignore rules changed for CP07. The public repository retains its previously approved source, research documentation and aggregate evidence. No private deliverable, weight, individual prediction, data extract or local backup is attached to the [release](https://github.com/SalarRahnama/bourse-chand/releases/tag/v0.1.0). The tagged commit and main can be compared using `git ls-remote origin refs/heads/main refs/tags/v0.1.0` at publication.
