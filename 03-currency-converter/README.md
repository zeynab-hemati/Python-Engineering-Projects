# Currency Converter

A straightforward currency conversion application that presents exchange-rate calculations through a clear command-line or graphical interface.

## Features
- Convert an amount between supported currencies.
- Validate currency codes and numeric amounts before calculation.
- Present the applied rate and a readable conversion result.
- Support rate data from a configured source or a local dataset, depending on project configuration.
- Keep rate retrieval and conversion arithmetic isolated for easier maintenance.

## Architecture
The application separates user interaction, exchange-rate retrieval, and conversion logic. The rate provider supplies normalized rates; the converter performs calculations using decimal-safe arithmetic where appropriate; the interface formats results and reports provider or input errors.

## Requirements
- Python 3.10 or newer
- pip
- Dependencies listed in `requirements.txt` (if present)
- Network access only when using a live exchange-rate provider

## Setup and run
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
python main.py --help
python main.py
```
Configure any API key or rate source using the projectâ€™s documented environment variables; do not place credentials in source control.
