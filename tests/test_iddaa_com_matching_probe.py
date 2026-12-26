from datetime import datetime, timedelta, timezone

import pytest

from scripts.engine.schemas import Fixture
from scripts.probe_iddaa_com_matching import merge_exact_fixture_sets


NOW = datetime(2026, 12, 26, 12, 0, tzinfo=timezone.utc)


def fixture(*, provider="SportScore", match_id="fixture-1", away="Away"):
    return Fixture(
        "football",
        "Home",
        away,
        "League",
        NOW + timedelta(hours=2),
        provider,
        match_id,
        {},
    )


def test_merge_exact_fixture_sets_combines_provider_namespaces_and_deduplicates_exact_rows():
    sportscore = fixture()
    identical_duplicate = fixture()
    supplemental = fixture(provider="iddaa.com", match_id="9001")

    merged = merge_exact_fixture_sets(
        [sportscore, identical_duplicate],
        [supplemental],
    )

    assert merged == [sportscore, supplemental]
    assert len({row.identity for row in merged}) == 2


def test_merge_exact_fixture_sets_rejects_conflicting_payloads_for_same_provider_identity():
    original = fixture()
    conflicting = fixture(away="Different Away")

    with pytest.raises(RuntimeError, match="Conflicting fixture payloads"):
        merge_exact_fixture_sets([original], [conflicting])


def test_merge_exact_fixture_sets_rejects_missing_identity():
    class InvalidFixture:
        identity = ""

    with pytest.raises(RuntimeError, match="no stable provider identity"):
        merge_exact_fixture_sets([InvalidFixture()])
