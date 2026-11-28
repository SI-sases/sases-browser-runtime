# SASES Browser Runtime

A small, approval-gated browser execution kernel extracted from SASES.

It is **not** a main AGI, planner, autonomous loop, platform adapter, or
publishing tool. It connects to an existing Chrome/Edge over CDP, uses one
task-local tab, snapshots the page, and performs explicit actions.

## Scope

- CDP connection to an existing browser
- task-local tab via `window.name`
- profile-keyed leases
- DOM snapshot with text, elements and `bbox`
- target resolution: selector → role → label → placeholder → text
- explicit click / fill / upload / click-at
- approval callback for every write action

## Non-goals

- no autonomous goal loop
- no planner / main AGI
- no platform adapters (Bilibili, YouTube, TikTok, etc.)
- no credentials or cookie storage
- no CAPTCHA bypass
- no batch accounts or rate-limit evasion
- no publishing workflow

## Install

```bash
pip install playwright
playwright install chromium
pip install -e .
```

## Use

```python
from sases_browser_runtime import BrowserRuntime

with BrowserRuntime(
    cdp_url="http://127.0.0.1:9222",
    approval=lambda action: True,  # replace with a real human approval
) as rt:
    page = rt.page("my-task")
    page.goto("https://example.com")
    print(rt.snapshot("my-task"))
    rt.click("my-task", {"role": "link", "name": "More information"})
```

## CLI

```bash
python -m sases_browser_runtime.cli --name demo --screenshot demo.png
```

## Safety

The runtime denies every write action by default:

```python
BrowserRuntime(approval=lambda action: False)
```

Provide an approval callback only for the exact actions you intend to allow.
Do not use this project to bypass platform rules, CAPTCHAs, or account limits.

## License

Apache-2.0. See `LICENSE`.
