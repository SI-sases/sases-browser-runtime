import threading

from sases_browser_runtime.lease import BrowserLeases


def test_lease_profiles_are_independent():
    leases = BrowserLeases()
    order = []
    with leases.acquire("a"):
        with leases.acquire("b"):
            order.append("both")
    assert order == ["both"]


def test_lease_serializes_same_profile():
    leases = BrowserLeases()
    active = []
    errors = []

    def worker():
        with leases.acquire("same"):
            if active:
                errors.append("overlap")
            active.append(1)
            active.pop()

    threads = [threading.Thread(target=worker) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert errors == []
