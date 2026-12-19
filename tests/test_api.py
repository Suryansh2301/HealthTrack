import pytest

VALID = {"patient_id": 1, "description": "Headache", "severity": 6}


def post(client, **overrides):
    return client.post("/api/symptoms", json={**VALID, **overrides})


def test_valid_submission_returns_201_and_message(client):
    r = post(client)
    assert r.status_code == 201
    body = r.json()
    assert "success" in body["message"].lower()
    assert body["symptom"]["description"] == "Headache"


def test_description_is_trimmed(client):
    assert post(client, description="  Cough  ").json()["symptom"]["description"] == "Cough"


@pytest.mark.parametrize("desc", ["", "   ", "\n\t"])
def test_empty_or_blank_description_rejected(client, desc):
    assert post(client, description=desc).status_code == 422


def test_overlong_description_rejected(client):
    assert post(client, description="x" * 501).status_code == 422


@pytest.mark.parametrize("sev", [0, 11, -1, 100])
def test_severity_out_of_range_rejected(client, sev):
    assert post(client, severity=sev).status_code == 422


@pytest.mark.parametrize("sev", [1, 10])
def test_severity_boundaries_accepted(client, sev):
    assert post(client, severity=sev).status_code == 201


@pytest.mark.parametrize("sev", ["abc", "5", 5.5, None, True])
def test_non_integer_severity_rejected(client, sev):
    assert post(client, severity=sev).status_code == 422


@pytest.mark.parametrize("pid", [0, -3, "abc", None])
def test_invalid_patient_id_rejected(client, pid):
    assert post(client, patient_id=pid).status_code == 422


@pytest.mark.parametrize("missing", ["patient_id", "description", "severity"])
def test_missing_fields_rejected(client, missing):
    payload = {k: v for k, v in VALID.items() if k != missing}
    assert client.post("/api/symptoms", json=payload).status_code == 422


def test_invalid_submission_does_not_store_anything(client):
    post(client, severity=99)
    assert client.get("/api/patients/1/symptoms").json() == []


def test_get_logs_sorted_ascending_by_timestamp(client):
    post(client, description="c", timestamp="2026-12-03T10:00:00Z")
    post(client, description="a", timestamp="2026-12-01T10:00:00Z")
    post(client, description="b", timestamp="2026-12-02T10:00:00Z")
    r = client.get("/api/patients/1/symptoms")
    assert r.status_code == 200
    assert [l["description"] for l in r.json()] == ["a", "b", "c"]


def test_get_logs_unknown_patient_returns_empty_list(client):
    r = client.get("/api/patients/42/symptoms")
    assert r.status_code == 200 and r.json() == []


def test_get_logs_invalid_patient_id_rejected(client):
    assert client.get("/api/patients/0/symptoms").status_code == 422
    assert client.get("/api/patients/abc/symptoms").status_code == 422


def test_trend_endpoint_returns_daily_averages(client):
    from datetime import datetime, timezone
    today = datetime.now(timezone.utc).isoformat()
    post(client, severity=2, timestamp=today)
    post(client, severity=4, timestamp=today)
    data = client.get("/api/patients/1/trend").json()
    assert len(data) == 1 and data[0]["average_severity"] == 3.0


@pytest.mark.parametrize("days", [0, 366, "x"])
def test_trend_days_param_validated(client, days):
    assert client.get(f"/api/patients/1/trend?days={days}").status_code == 422


def test_frontend_is_served(client):
    r = client.get("/")
    assert r.status_code == 200 and "HealthTrack" in r.text
