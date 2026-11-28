# Contributing

- Keep the runtime platform-agnostic.
- Do not add credentials, cookies, account profiles, or publishing flows.
- Do not add an autonomous goal loop.
- Every write action must be approval-gated.
- Add tests for target resolution, approval denial, and lease behavior.

```bash
python -m pytest -q
```

By contributing you agree your changes are licensed under Apache-2.0.
