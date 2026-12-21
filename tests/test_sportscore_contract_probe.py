from unittest.mock import patch

from scripts.probe_sportscore_contract import RateLimitedSession


class FakeSession:
    def __init__(self):
        self.headers = {}
        self.calls = []

    def get(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        return object()

    def close(self):
        pass


def test_rate_limited_session_spaces_direct_provider_requests(monkeypatch):
    current = [0.0]
    sleeps = []

    def fake_monotonic():
        return current[0]

    def fake_sleep(delay):
        sleeps.append(delay)
        current[0] += delay

    monkeypatch.setattr("scripts.probe_sportscore_contract.time.monotonic", fake_monotonic)
    monkeypatch.setattr("scripts.probe_sportscore_contract.time.sleep", fake_sleep)

    underlying = FakeSession()
    session = RateLimitedSession(underlying, min_request_interval=1.25)
    session.get("https://sportscore.com/first")
    session.get("https://sportscore.com/second")

    assert len(underlying.calls) == 2
    assert sleeps == [1.25]
