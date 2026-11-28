from sases_browser_runtime.runtime import BrowserRuntime


def test_write_requires_approval():
    rt = BrowserRuntime(approval=lambda action: False)
    assert rt._write({"kind": "click"})["error"] == "approval_denied"


def test_write_allowed_by_callback():
    seen = []
    rt = BrowserRuntime(approval=lambda action: seen.append(action) or True)
    assert rt._write({"kind": "fill", "value": "x"}) is None
    assert seen[0]["kind"] == "fill"
