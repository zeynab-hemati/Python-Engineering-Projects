# Personal Finance Tracker

A personal budgeting utility for recording transactions and understanding income, spending, and balances over time.

## Features
- Record and categorize income and expenses.
- Review transactions over a selected date range.
- Summarize totals by category and show budget progress where configured.
- Validate dates, amounts, and categories before saving.
- Store data locally or in the configured persistence backend.

## Architecture
The transaction model defines core financial records, the service layer applies validation and aggregation rules, and the storage adapter persists data. Reports consume normalized transactions so presentation choices do not alter calculations.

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
python main.py
```
Back up the configured data store regularly. Review the projectâ€™s configuration before entering sensitive financial information.
