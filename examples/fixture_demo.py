"""Minimal example: snapshot a local fixture and click its button.

Requires a Chrome/Edge running with --remote-debugging-port=9222.
"""
from pathlib import Path

from sases_browser_runtime import BrowserRuntime


def main() -> None:
    fixture = (Path(__file__).parent.parent / "tests" / "fixture.html").resolve()
    with BrowserRuntime(approval=lambda action: True) as rt:
        page = rt.page("sases-example")
        page.goto(fixture.as_uri())
        print(rt.snapshot("sases-example"))
        print(rt.click("sases-example", {"role": "button", "name": "Publish"}))


if __name__ == "__main__":
    main()
