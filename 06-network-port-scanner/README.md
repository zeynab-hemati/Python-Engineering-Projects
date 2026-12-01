# Network Port Scanner

A focused utility for checking TCP port availability on explicitly authorized hosts and helping users understand exposed network services.

## Features
- Scan a host or address range supplied by the operator.
- Check a selected port list or range with configurable timeouts.
- Report open, closed, or timed-out results clearly.
- Limit concurrency and handle invalid targets gracefully.
- Keep output suitable for review or redirection to a file.

## Architecture
Target parsing and validation are separated from the socket-probing worker. A bounded execution layer manages concurrent checks, and a reporting layer summarizes results. Timeouts and concurrency limits help keep scans controlled and predictable.

## Requirements
- Python 3.10 or newer
- pip
- Dependencies listed in `requirements.txt` (if present)
- Network permissions for the target environment

## Setup and run
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
python main.py --help
python main.py --host 127.0.0.1 --ports 1-1024
```
Only scan systems and networks for which you have explicit authorization. Firewall rules and network policy can affect results.
