# Secure Password Manager

A local-first password manager for safely creating, organizing, and retrieving credentials. The project emphasizes a small, understandable security boundary and encrypted storage.

## Features
- Create, view, update, and delete password entries.
- Generate strong random passwords with configurable length and character sets.
- Protect stored credentials with a master-password-derived key and authenticated encryption.
- Validate input and provide clear feedback for invalid or missing data.
- Keep vault data in a portable local file; never print secrets in routine logs.

## Architecture
The application separates the user interface/command handling from vault operations, password generation, and persistence. A crypto layer derives keys from the master password using a slow password-based key derivation function and encrypts serialized vault data with an authenticated cipher. The storage layer writes a versioned format so future migrations can be handled explicitly.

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
python main.py
```
Use a unique, memorable master password and keep a secure backup of the encrypted vault. Do not commit vault files or secrets.
