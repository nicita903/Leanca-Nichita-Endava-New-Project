CAR_ID = "33333333-3333-3333-3333-333333333333"


def test_get_car_history_in_chronological_order(client):
    response = client.get(
        f"/api/cars/{CAR_ID}/history"
    )

    assert response.status_code == 200

    history = response.json()

    assert len(history) == 2
    assert history[0]["type"] == "POLICY"
    assert history[0]["startDate"] == "2025-01-01"
    assert history[1]["type"] == "CLAIM"
    assert history[1]["claimDate"] == "2025-03-10"


def test_filter_claim_history(client):
    response = client.get(
        f"/api/cars/{CAR_ID}/history",
        params={
            "type": "CLAIM",
        },
    )

    assert response.status_code == 200

    history = response.json()

    assert len(history) == 1
    assert history[0]["type"] == "CLAIM"