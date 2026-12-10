"""CLI tool for the configuration language (Variant 6)."""

import sys
import yaml
from src.parser import parse_text


def main():
    """Read from stdin and write to stdout."""
    text = sys.stdin.read()
    try:
        result = parse_text(text)
        yaml.dump(result, sys.stdout, default_flow_style=False,
                  allow_unicode=True)
    except Exception as e:
        print(f"Syntax error: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()