"""Approval-gated browser execution runtime.

Design rules:
- Connect to an existing Chrome/Edge over CDP.
- One task-local tab, identified by window.name.
- Snapshot first; resolve by selector/role/label/placeholder/text/bbox.
- Writes require an approval callback.  There is no autonomous loop here.
"""
from __future__ import annotations

import time
from typing import Callable

from .snapshot import SNAPSHOT_JS

Approval = Callable[[dict], bool]


def _attempts(page, target: dict):
    if target.get("selector"):
        yield "selector", lambda: page.locator(target["selector"])
    if target.get("role"):
        yield "role", lambda: page.get_by_role(target["role"], name=target.get("name") or None)
    if target.get("label"):
        yield "label", lambda: page.get_by_label(target["label"])
    if target.get("placeholder"):
        yield "placeholder", lambda: page.get_by_placeholder(target["placeholder"])
    if target.get("text"):
        yield "text", lambda: page.get_by_text(target["text"], exact=bool(target.get("exact")))


class BrowserRuntime:
    def __init__(self, cdp_url: str = "http://127.0.0.1:9222",
                 approval: Approval | None = None) -> None:
        self.cdp_url = cdp_url
        self.approval = approval or (lambda action: False)
        self._pw = None
        self._browser = None
        self._context = None

    def __enter__(self) -> "BrowserRuntime":
        from playwright.sync_api import sync_playwright
        self._pw = sync_playwright().start()
        self._browser = self._pw.chromium.connect_over_cdp(self.cdp_url)
        self._context = self._browser.contexts[0] if self._browser.contexts else self._browser.new_context()
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def close(self) -> None:
        try:
            if self._browser:
                self._browser.close()
        finally:
            if self._pw:
                self._pw.stop()

    def page(self, name: str):
        name = name.strip()
        if name:
            for candidate in self._context.pages:
                try:
                    if candidate.evaluate("() => window.name") == name:
                        return candidate
                except Exception:
                    continue
        page = self._context.new_page()
        if name:
            page.evaluate("(n) => { window.name = n; }", name)
        return page

    def close_page(self, name: str) -> bool:
        if not name:
            return False
        for page in list(self._context.pages):
            try:
                if page.evaluate("() => window.name") == name and len(self._context.pages) > 1:
                    page.close()
                    return True
            except Exception:
                continue
        return False

    def snapshot(self, name: str, screenshot: str = "", max_elements: int = 200) -> dict:
        page = self.page(name)
        page.wait_for_timeout(300)
        info = page.evaluate(SNAPSHOT_JS, max(1, min(max_elements, 500)))
        result = {"ok": True, **info, "captured_at": int(time.time())}
        if screenshot:
            try:
                page.screenshot(path=screenshot, full_page=False)
                result["screenshot"] = screenshot
            except Exception as exc:  # noqa: BLE001
                result["screenshot_error"] = f"{type(exc).__name__}: {exc}"
        return result

    def resolve(self, page, target: dict, timeout: int = 15000):
        errors = []
        for kind, make in _attempts(page, target):
            try:
                loc = make().first
                loc.wait_for(state="visible", timeout=timeout)
                return loc, kind
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{kind}: {type(exc).__name__}")
        raise TimeoutError("; ".join(errors) or "empty target")

    def _write(self, action: dict) -> dict | None:
        if not self.approval(action):
            return {"ok": False, "error": "approval_denied", "action": action}
        return None

    def click(self, name: str, target: dict, timeout: int = 15000) -> dict:
        page = self.page(name)
        loc, kind = self.resolve(page, target, timeout)
        denied = self._write({"kind": "click", "target": target})
        if denied:
            return denied
        loc.click()
        page.wait_for_timeout(800)
        return {"ok": True, "action": "click", "resolved_by": kind,
                "url": page.url, "title": page.title()}

    def fill(self, name: str, target: dict, value: str, timeout: int = 15000) -> dict:
        page = self.page(name)
        loc, kind = self.resolve(page, target, timeout)
        denied = self._write({"kind": "fill", "target": target, "value": value})
        if denied:
            return denied
        loc.fill(str(value))
        return {"ok": True, "action": "fill", "resolved_by": kind, "value": str(value)}

    def upload(self, name: str, target: dict, path: str, timeout: int = 15000) -> dict:
        page = self.page(name)
        loc, kind = self.resolve(page, target, timeout)
        denied = self._write({"kind": "upload", "target": target, "path": path})
        if denied:
            return denied
        loc.set_input_files(path)
        return {"ok": True, "action": "upload", "resolved_by": kind, "path": path}

    def click_at(self, name: str, x: int, y: int) -> dict:
        denied = self._write({"kind": "click_at", "x": int(x), "y": int(y)})
        if denied:
            return denied
        page = self.page(name)
        page.mouse.click(int(x), int(y))
        page.wait_for_timeout(500)
        return {"ok": True, "action": "click_at", "x": int(x), "y": int(y), "url": page.url}
