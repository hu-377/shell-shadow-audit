"""Command line interface for shell-shadow-audit."""

import argparse
import json
import os
import sys

from .detector import format_text, scan


def main(argv=None):
    parser = argparse.ArgumentParser(prog="shell-shadow-audit")
    subparsers = parser.add_subparsers(dest="command")
    scan_parser = subparsers.add_parser("scan", help="scan startup files and PATH")
    scan_parser.add_argument("home", help="home directory to scan")
    scan_parser.add_argument(
        "--path",
        default=os.environ.get("PATH", ""),
        help="PATH value to inspect; defaults to current PATH",
    )
    scan_parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args(argv)

    if args.command != "scan":
        parser.print_help()
        return 2

    result = scan(args.home, args.path)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(format_text(result))
    return 1 if result["hits"] else 0


if __name__ == "__main__":
    sys.exit(main())
