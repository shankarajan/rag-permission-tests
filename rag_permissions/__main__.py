import argparse
import importlib
import json
import sys
from pathlib import Path

from .check import check, coverage


def main():
    parser = argparse.ArgumentParser(prog="rag_permissions")
    parser.add_argument("cases")
    parser.add_argument("--search", required=True, metavar="MODULE:FUNCTION", help="your search function")
    args = parser.parse_args()
    try:
        cases = json.loads(Path(args.cases).read_text(encoding="utf-8"))
        module, _, function = args.search.partition(":")
        sys.path.insert(0, "")
        denied = coverage(cases)
        if not denied:
            raise ValueError("every user may read every document, so nothing is tested")
        findings = check(cases, getattr(importlib.import_module(module), function))
    except Exception as error:  # a failed search must never look like a pass
        print(f"error: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    leaks = sum(kind.startswith("leak") or kind == "unknown" for kind, *_ in findings)
    print(f"Searches: {len(cases['users']) * len(cases['questions'])}  "
          f"Pairs that must be refused: {denied}  Leaks: {leaks}  Missing: {len(findings) - leaks}")
    for kind, user, question, document in findings:
        print(f"  {kind.upper()}: {user} asked \"{question}\" and "
              f"{'did not get' if kind == 'missing' else 'got'} {document}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
