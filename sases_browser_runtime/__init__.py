"""SASES Browser Runtime — a small, approval-gated browser execution kernel.

This package intentionally contains no main-AGI planner/loop, no platform
adapters, no credentials, and no publishing flows.
"""
from .runtime import BrowserRuntime
from .lease import BrowserLeases

__all__ = ["BrowserRuntime", "BrowserLeases"]
