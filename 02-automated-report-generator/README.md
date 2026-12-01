# Automated Report Generator

A configurable tool for turning structured source data into consistent, presentation-ready reports with repeatable execution.

## Features
- Load tabular data from supported local input formats.
- Apply reusable validation, filtering, aggregation, and formatting steps.
- Generate reports with clear headings, summaries, and timestamps.
- Configure input, output, and report options without editing core logic.
- Surface missing or malformed data with actionable errors.

## Architecture
The workflow is organized into input adapters, a transformation/reporting layer, and output writers. Keeping data preparation separate from rendering makes the report logic testable and allows additional formats to be added without changing the pipeline.

## Requirements
- Python 3.10 or newer
- pip
- Dependencies listed in `requirements.txt` (if present)

## Setup and run
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
python main.py --help
python main.py --input data/input.csv --output reports/report.html
```
Adjust the example paths and options to match the available input and supported output formats.
