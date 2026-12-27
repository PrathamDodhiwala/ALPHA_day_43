# ALPHA — Day 43 Equity Research Journal

[![Watch the demo](media/poster.jpg)](media/demo.mp4)

▶ **[Watch the demo video](media/demo.mp4)**


Synthetic educational equity research for 35 fictional companies in seven sectors. All amounts in INR crore except per-share prices in INR; raw ratios are decimals. Snapshot 11 Dec 2026. Original 43 financial deliverables are preserved in `reference/`.

## Windows setup (PowerShell)
Open the extracted ALPHA folder in VS Code:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn main:app --port 8000
```
Open http://localhost:8000. Use a different port if another marathon project is running. Python 3.10+ supported. No npm, database or API key needed.

## Workspaces
Searchable company directory, research journal with rebased prices and historical financial statements, sector-relative screener, live DCF for six companies and four scenarios, supplied sensitivity and reverse DCF tables, selected bank DDM, earnings quality and financial flags, market risk/drawdown, CSV exports and validation results.

## Verification
614 checks passed: 264 DCF result fields and 350 historical balance-sheet/cash-flow equations. Six GET and one successful POST API smoke tests, one invalid-WACC rejection, Python compile and JavaScript syntax checks passed. Browser appearance not verified. The financial formulas reproduce the supplied calculation contract; not independent audit. DCF sensitivity and reverse DCF, bank DDM, financial ratios and research scoring are reference values, not live recalculations. No actual securities, financial advice, live market feeds, backtesting, PDF generation or independent workbook audit. No ML model is needed for this deterministic research tool.
