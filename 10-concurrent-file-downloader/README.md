# Concurrent File Downloader

A downloader that retrieves multiple files efficiently while keeping concurrency, output paths, and failure reporting under control.

## Features
- Download one or more URLs to a chosen destination.
- Run transfers concurrently with a configurable worker limit.
- Create destination directories when needed and report transfer progress or outcomes.
- Handle timeouts, HTTP errors, and interrupted transfers with clear messages.
- Avoid overwriting files unexpectedly where the implementation supports that option.

## Architecture
URL and destination handling feed a bounded task scheduler. Download workers perform network I/O and write results, while a coordinator collects status and reports failures. Separating scheduling from transfer logic keeps concurrency behavior manageable.

## Requirements
- Python 3.10 or newer
- pip
- Dependencies listed in `requirements.txt` (if present)
- Network access to the requested file hosts

## Setup and run
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
python main.py --help
python main.py
```
Provide URLs and output options using the interface documented by `--help`. Download only files you are authorized to retrieve and verify important files after transfer.
