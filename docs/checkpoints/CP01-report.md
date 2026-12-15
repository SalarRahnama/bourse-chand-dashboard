# CP01 · Acquisition and provenance

**PASS · 15 December 2026**. Empty project folder, separate Git repository on main, public GitHub ID 1497452620, no initial remote refs. The drive root had unrelated Git metadata. No changes were made to it. Python 3.11.9 was already installed alongside a 3.14 default. The project uses .venv and pinned packages. The Windows lock captures the full environment. No GPU runtime is needed here.

## Live investigation

Probes used the same Windows host. Wrapper dependencies were isolated from the application (finpy-tse 1.2.10, pytse-client 1.0.0). Both ultimately use TSETMC, so agreement is a mapping check, not independent market confirmation.

* FinPy-TSE get_price_history with ignore_date, double_date and adjust_price enabled reached HTTP search and daily list (200) for فنقره and فولاد. Latest official/last pairs were 31790/31690 and 5820/5810 IRR on 2026-12-14. The legacy Get_Price_History also reached old.tsetmc.com (200). Full فولاد counts varied between probes (4288 and 4289). The in-window comparison using the current method matched 58 and 583 positive-volume dates and both prices exactly. Final means official and Close means last in this package.
* pytse-client download(adjust=False) reached the HTTPS daily service. The fields adjClose and close corresponded to raw official and last respectively. Exact date and both price checks passed for 58, 583, 612 and 621 rows in the order below. Optional reproduction in a separate environment with the above two versions and project dependencies uses `python -m scripts.compare_sources pytse` and `python -m scripts.compare_sources get_price_history فنقره فولاد`.
* Direct HTTPS requests succeeded for search, identity, daily and adjustment lists. A default urllib search probe returned HTTP 403 for all four symbols. requests worked with certificate validation enabled. Initial decoding hit a duplicate label because the payload includes a boolean last. The loader now explicitly selects pDrCotVal and tests that mapping. Selected the direct API to retain original bytes, zero-trade records, identifiers, reference prices and timestamps with one HTTP client. See [endpoint definitions](https://github.com/Glyphack/pytse-client/blob/master/pytse_client/tse_settings.py) and the precise URLs in each manifest.

|Symbol|Instrument code|Instrument ID|Market|Response rows|Bounded raw|Positive volume|
|---|---|---|---|---:|---:|---:|
|فنقره|35026822153186010|IRO3NGRE0001|IFB second|94|94|58|
|فولاد|46348559193224090|IRO1FOLD0001|TSE|4703|719|583|
|فملی|35425587644337450|IRO1MSMI0001|TSE|4717|719|612|
|شپنا|7745894403636165|IRO1PNES0001|TSE|4410|719|621|

[فنقره](https://cdn.tsetmc.com/api/Instrument/GetInstrumentInfo/35026822153186010) is ذوب گران رنگین فلز. Its daily file begins August 2, 2026 but trades start September 22. It qualifies for demonstration with limited statistical support. The three longer histories start December 16, 2023 within the window. All four end December 14, 2026. No required field was absent. Exact current symbol, flow, yVal and instrument ID checks deliberately cover the observed ordinary-share categories only. No stitching across prior identifiers. Other instruments can require review.

## Reproduction contract

Run `python -m src.data_loader` from the repository root. Full source responses go into new private timestamped directories because the endpoint returns full history. The research extract is restricted to (last traded date minus three calendar years, last traded date]. The local Tehran guard excludes today before 18:00 as a conservative allowance for publication delays. This can temporarily lag a completed session. Refresh after publication. No holidays are inferred. Each results/metrics/<symbol>/manifest.json records UTC timestamps, availability, coverage, SHA-256 per response and a canonical bounded CSV hash. replay verifies these and never refreshes. Provider corrections, intraday rows and rolling windows can change future hashes. The local snapshot contains its own manifest for later replay.

For a genuine CSV use `python -m src.data_loader فولاد --csv path.csv --source "public source description"`. Verify eligibility independently. Use UTF-8, Gregorian ISO date, symbol, instrument_id as digits, open, high, low, last, close (raw official IRR), volume (shares), and where available value (IRR), transactions and reference (priceYesterday). No adjusted-only import. Keep source descriptions free of private information. Check manifests before publication.

FinPy-TSE's inspected adjustment computes the next reference divided by today's official price, then takes a reverse cumulative product. Later events can revise the historical scale. Even where ratios cancel, rounding and event windows matter. Use unadjusted pClosing throughout. GetPriceAdjustList is diagnostic only. This is a price change rather than total shareholder return.

Environment checks passed (pip check and imports). Five offline loader tests passed via `python -m pytest -q`. Direct acquisition and checksum replay succeeded for all four symbols.
