import pytest

from session_proxy import SessionProxy, Store


def test_read_your_writes_fetches_missing_write_set():
    replicas = [Store("S1"), Store("S2"), Store("S3")]
    proxy = SessionProxy(replicas)
    proxy.write("balance", 100, replica_index=0)

    response = proxy.read(1, "balance")

    assert response == {
        "stalled": True,
        "recovered": True,
        "key": "balance",
        "value": 100,
    }
    assert replicas[1].vector == proxy.v_write


def test_monotonic_read_rejects_replica_behind_session_vector():
    replicas = [Store("S1"), Store("S2"), Store("S3")]
    proxy = SessionProxy(replicas)
    proxy.v_read = [1, 0, 0]

    response = proxy.read(1, "missing")

    assert response["stalled"] is True
    assert response["reason"] == "monotonic-read constraint"


def test_unavailable_write_set_reports_stall():
    replicas = [Store("S1"), Store("S2"), Store("S3")]
    proxy = SessionProxy(replicas)
    proxy.v_write = [1, 0, 0]

    response = proxy.read(1, "missing")

    assert response == {
        "stalled": True,
        "recovered": False,
        "reason": "write set unavailable",
    }


def test_requires_three_replicas():
    with pytest.raises(ValueError):
        SessionProxy([Store("S1")])
