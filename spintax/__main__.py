"""Write spintax from a plain email, or check an email that already has it."""
import argparse
import json
import sys

from .core import check, spin


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["spin", "check"])
    parser.add_argument("file", nargs="?", default="sample_data/email.txt")
    parser.add_argument("--variants", default="sample_data/variants.json")
    args = parser.parse_args()
    with open(args.file, encoding="utf-8") as handle:
        text = handle.read()
    if args.command == "spin":
        with open(args.variants, encoding="utf-8") as handle:
            print(spin(text, json.load(handle)), end="")
        return
    report = check(text)
    print("Errors:", "; ".join(report["errors"]) or "none")
    print("Spam words:", ", ".join(report["spam"]) or "none")
    print("Combinations:", report["combinations"])
    for number, path in enumerate(report["paths"], 1):
        print(f"\n--- path {number} ---\n{path.strip()}")
    sys.exit(1 if report["errors"] else 0)


if __name__ == "__main__":
    main()
