# Market Price Monitor

A monitoring tool for tracking selected market instruments and highlighting price changes against user-defined thresholds.

## Features
- Maintain a configurable watchlist of symbols.
- Retrieve and normalize price observations from a configured data source.
- Compare current values with thresholds and report notable changes.
- Handle unavailable data and provider errors without silently inventing values.
- Keep provider configuration separate from monitoring rules.

## Architecture
A data-provider adapter fetches observations, a normalization layer converts them into a common representation, and the monitoring service evaluates thresholds. A presentation or notification component reports results. Provider-specific credentials belong in environment variables or a local ignored configuration file.

## Requirements
- Python 3.10 or newer
- pip
- Dependencies listed in `requirements.txt` (if present)
- Network access and a provider credential when required by the selected data source

## Setup and run
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
python main.py --help
python main.py
```
Set the watchlist and polling options using the configuration supported by this project. Respect the chosen providerâ€™s rate limits and terms.
