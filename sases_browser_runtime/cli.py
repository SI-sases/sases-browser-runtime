"""CLI: snapshot a task-local tab over CDP."""
from __future__ import annotations

import argparse
import json
import os

from .runtime import BrowserRuntime


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cdp", default=os.environ.get("SASES_CDP_URL", "http://127.0.0.1:9222"))
    parser.add_argument("--name", default="sases-example")
    parser.add_argument("--screenshot", default="")
    args = parser.parse_args()
    with BrowserRuntime(args.cdp) as rt:
        result = rt.snapshot(args.name, screenshot=args.screenshot)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
