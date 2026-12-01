import argparse
import socket
from concurrent.futures import ThreadPoolExecutor


def is_open(host, port, timeout):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return port
    except (OSError, TimeoutError):
        return None


def main():
    parser = argparse.ArgumentParser(
        description="Scan TCP ports on a host you are authorized to test"
    )
    parser.add_argument("host")
    parser.add_argument("start", type=int)
    parser.add_argument("end", type=int)
    parser.add_argument(
        "--authorized",
        action="store_true",
        help="Confirm that you have permission to scan this host",
    )
    parser.add_argument("--timeout", type=float, default=0.5)
    args = parser.parse_args()

    if not args.authorized:
        parser.error("Use --authorized only for a host you may scan.")
    if not (1 <= args.start <= args.end <= 65535):
        parser.error("Port range must be between 1 and 65535.")
    if args.end - args.start > 1023:
        parser.error("Scan at most 1024 ports per run.")
    if args.timeout <= 0:
        parser.error("Timeout must be positive.")

    ports = range(args.start, args.end + 1)
    with ThreadPoolExecutor(max_workers=16) as pool:
        results = pool.map(
            lambda port: is_open(args.host, port, args.timeout),
            ports,
        )

        for port in results:
            if port is not None:
                print(f"OPEN {port}/tcp")


if __name__ == "__main__":
    main()
