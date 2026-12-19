from datetime import datetime, timedelta, timezone

NOW = datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc)


def test_add_returns_saved_record(repo):
    rec = repo.add(1, "Headache", 6, NOW)
    assert rec["id"] >= 1
    assert (rec["patient_id"], rec["description"], rec["severity"]) == (1, "Headache", 6)


def test_stores_and_retrieves_five_logs_with_unique_timestamps(repo):
    for i in range(5):
        repo.add(1, f"Symptom {i}", i + 1, NOW + timedelta(hours=i))
    logs = repo.list_for_patient(1)
    assert len(logs) == 5
    assert len({l["timestamp"] for l in logs}) == 5


def test_logs_sorted_ascending_even_if_inserted_out_of_order(repo):
    repo.add(1, "late", 5, NOW + timedelta(days=2))
    repo.add(1, "early", 5, NOW)
    repo.add(1, "middle", 5, NOW + timedelta(days=1))
    assert [l["description"] for l in repo.list_for_patient(1)] == ["early", "middle", "late"]


def test_equal_timestamps_do_not_crash_and_keep_insert_order(repo):
    repo.add(1, "first", 3, NOW)
    repo.add(1, "second", 4, NOW)
    assert [l["description"] for l in repo.list_for_patient(1)] == ["first", "second"]


def test_patients_are_isolated(repo):
    repo.add(1, "a", 2, NOW)
    repo.add(2, "b", 3, NOW)
    assert [l["description"] for l in repo.list_for_patient(1)] == ["a"]


def test_unknown_patient_returns_empty_list(repo):
    assert repo.list_for_patient(999) == []


def test_default_timestamp_is_now_utc(repo):
    rec = repo.add(1, "x", 1)
    assert datetime.fromisoformat(rec["timestamp"]).tzinfo is not None


def test_naive_timestamp_treated_as_utc(repo):
    rec = repo.add(1, "x", 1, datetime(2026, 1, 1, 8, 0))
    assert rec["timestamp"].startswith("2026-01-01T08:00:00")


def test_daily_average_groups_by_day(repo):
    repo.add(1, "a", 2, NOW)
    repo.add(1, "b", 4, NOW + timedelta(hours=1))
    repo.add(1, "c", 9, NOW - timedelta(days=1))
    trend = repo.daily_average(1, days=30, now=NOW + timedelta(hours=2))
    assert trend == [
        {"date": "2026-12-17", "average_severity": 9.0, "count": 1},
        {"date": "2026-12-18", "average_severity": 3.0, "count": 2},
    ]


def test_daily_average_excludes_entries_older_than_window(repo):
    repo.add(1, "old", 10, NOW - timedelta(days=31))
    repo.add(1, "recent", 4, NOW - timedelta(days=29))
    trend = repo.daily_average(1, days=30, now=NOW)
    assert [t["average_severity"] for t in trend] == [4.0]


def test_daily_average_empty(repo):
    assert repo.daily_average(1, days=30, now=NOW) == []
