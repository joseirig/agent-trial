"""Command-line entry point for tipcalc."""

import argparse
import json
import sys

from tipcalc.split import (
    SplitError,
    format_share,
    parse_bill,
    parse_people,
    parse_tip_percent,
    shares,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tipcalc",
        description="Split a bill plus tip and print each person's share.",
    )
    parser.add_argument("bill", help="Bill amount before tip, such as 84.30")
    parser.add_argument("tip_percent", help="Tip percent, such as 18 for 18%%")
    parser.add_argument("people", help="Number of people sharing the bill")
    parser.add_argument(
        "--round-up",
        action="store_true",
        help="Round each person's share up to the next whole dollar",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print the shares as a JSON list",
    )
    parser.add_argument(
        "--currency",
        default="$",
        metavar="SYMBOL",
        help="Symbol printed before each share (default: $)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        split = shares(
            parse_bill(args.bill),
            parse_tip_percent(args.tip_percent),
            parse_people(args.people),
            round_up=args.round_up,
        )
    except SplitError as exc:
        print(f"tipcalc: {exc}", file=sys.stderr)
        return 1
    rendered = [format_share(share, args.currency) for share in split]
    if args.json:
        print(json.dumps(rendered, ensure_ascii=False))
    else:
        for share in rendered:
            print(share)
    return 0


if __name__ == "__main__":
    sys.exit(main())
