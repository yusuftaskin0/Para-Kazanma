from scripts.sportscore_client import SportScoreClient, SportScoreError


def test_request_slot_wait_is_bounded(monkeypatch):
    current = [0.0]
    sleeps = []

    def fake_monotonic():
        return current[0]

    def fake_sleep(delay):
        sleeps.append(delay)
        current[0] += delay

    monkeypatch.setattr("scripts.sportscore_client.time.monotonic", fake_monotonic)
    monkeypatch.setattr("scripts.sportscore_client.time.sleep", fake_sleep)

    client = SportScoreClient(min_request_interval=1.0)
    client._next_request_at = 10.0
    try:
        try:
            client._wait_for_request_slot(max_wait=0.25)
            assert False, "Expected bounded queue wait to fail"
        except SportScoreError as exc:
            assert "bekleme sınırını aştı" in str(exc)
        assert sleeps == [0.25]
    finally:
        client.close()


def test_request_slot_wait_reserves_slot_when_queue_clears(monkeypatch):
    current = [5.0]
    sleeps = []

    def fake_monotonic():
        return current[0]

    def fake_sleep(delay):
        sleeps.append(delay)
        current[0] += delay

    monkeypatch.setattr("scripts.sportscore_client.time.monotonic", fake_monotonic)
    monkeypatch.setattr("scripts.sportscore_client.time.sleep", fake_sleep)

    client = SportScoreClient(min_request_interval=1.0)
    client._next_request_at = 5.2
    try:
        client._wait_for_request_slot(max_wait=1.0)
        assert len(sleeps) == 1
        assert abs(sleeps[0] - 0.2) < 1e-9
        assert abs(client._next_request_at - 6.2) < 1e-9
    finally:
        client.close()

def test_detail_lookup_defers_quickly_when_request_queue_is_saturated(monkeypatch):
    from scripts.sportscore_client import SportScoreRequestDeferred

    current = [0.0]
    sleeps = []

    def fake_monotonic():
        return current[0]

    def fake_sleep(delay):
        sleeps.append(delay)
        current[0] += delay

    monkeypatch.setattr("scripts.sportscore_client.time.monotonic", fake_monotonic)
    monkeypatch.setattr("scripts.sportscore_client.time.sleep", fake_sleep)

    client = SportScoreClient(min_request_interval=1.0)
    client._next_request_at = 10.0
    try:
        try:
            client.get_match_details(
                "football", match_id="fixture-1", max_retries=0, max_slot_wait=0.25
            )
            assert False, "Expected the detail lookup to be deferred"
        except SportScoreRequestDeferred as exc:
            assert exc.defer_remaining_detail_lookups is True
        assert sleeps == [0.25]
    finally:
        client.close()

def test_search_uses_documented_query_sport_and_limit_parameters():
    client = SportScoreClient()
    captured = {}

    def fake_get(url, params, **kwargs):
        captured["url"] = url
        captured["params"] = params
        captured["options"] = kwargs
        return {"teams": []}

    client._get = fake_get
    try:
        result = client.search("Home FC", sport="football", limit=5)
        assert result == {"teams": []}
        assert captured["url"].endswith("/search/")
        assert captured["params"] == {"q": "Home FC", "limit": 5, "sport": "football"}
        assert captured["options"] == {
            "max_retries": 0, "timeout": 8, "max_slot_wait": 5.0
        }
    finally:
        client.close()
