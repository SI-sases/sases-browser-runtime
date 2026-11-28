"""DOM snapshot compatible with Playwright's sync API."""

SNAPSHOT_JS = """
(limit) => {
  const q = 'button,a,input,textarea,select,[role=button],[role=textbox],[contenteditable=true]';
  const visible = (el) => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none';
  };
  const rows = [];
  for (const el of Array.from(document.querySelectorAll(q)).slice(0, limit)) {
    const rect = el.getBoundingClientRect();
    rows.push({
      bbox: [Math.round(rect.x), Math.round(rect.y), Math.round(rect.width), Math.round(rect.height)],
      tag: el.tagName.toLowerCase(),
      role: el.getAttribute('role') || '',
      type: el.getAttribute('type') || '',
      name: el.getAttribute('aria-label') || el.getAttribute('name') || '',
      text: (el.innerText || el.value || '').trim().slice(0, 160),
      placeholder: el.getAttribute('placeholder') || '',
      visible: visible(el),
      disabled: !!el.disabled,
    });
  }
  return {
    url: location.href,
    title: document.title,
    text: (document.body ? document.body.innerText : '').slice(-4000),
    elements: rows,
    dialogs: Array.from(document.querySelectorAll('[role=dialog], .modal')).slice(0, 20).map((d) => ({
      text: (d.innerText || '').trim().slice(0, 800),
      visible: visible(d),
    })),
  };
}
"""
