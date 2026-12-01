import argparse
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import unquote, urlsplit

import requests


def download(index, url, output_dir, max_bytes):
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        raise ValueError(f"Unsupported URL: {url}")

    original = Path(unquote(parts.path)).name or "download.bin"
    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", original)
    target = output_dir / f"{index:03d}_{safe_name}"
    temporary = target.with_name(target.name + ".part")

    try:
        with requests.get(url, stream=True, timeout=(10, 30)) as response:
            response.raise_for_status()
            total = 0
            with temporary.open("wb") as output:
                for chunk in response.iter_content(chunk_size=65536):
                    if not chunk:
                        continue
                    total += len(chunk)
                    if total > max_bytes:
                        raise ValueError(f"File exceeds size limit: {url}")
                    output.write(chunk)
        temporary.replace(target)
        return f"Saved {target.name} ({total} bytes)"
    except Exception:
        temporary.unlink(missing_ok=True)
        raise


def main():
    parser = argparse.ArgumentParser(description="Download URL list concurrently")
    parser.add_argument("urls_file", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--max-mb", type=int, default=100)
    args = parser.parse_args()

    if not 1 <= args.workers <= 16:
        parser.error("Workers must be between 1 and 16.")
    if args.max_mb < 1:
        parser.error("Max MB must be positive.")

    urls = [
        line.strip()
        for line in args.urls_file.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    if not urls:
        parser.error("URL list is empty.")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    failed = False

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(
                download, index, url, args.output_dir, args.max_mb * 1024 * 1024
            ): url
            for index, url in enumerate(urls, start=1)
        }
        for future in as_completed(futures):
            try:
                print(future.result())
            except Exception as exc:
                failed = True
                print(f"FAILED {futures[future]}: {exc}")

    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
