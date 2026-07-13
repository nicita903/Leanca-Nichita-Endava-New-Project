CAR_ID = "33333333-3333-3333-3333-333333333333"


def test_insurance_is_valid(client):
    response = client.get(
        f"/api/cars/{CAR_ID}/insurance-valid",
        params={
            "date": "2025-06-01",
        },
    )

    assert response.status_code == 200
    assert response.json()["valid"] is True


def test_insurance_is_not_valid(client):
    response = client.get(
        f"/api/cars/{CAR_ID}/insurance-valid",
        params={
            "date": "2022-06-01",
        },
    )

    assert response.status_code == 200
    assert response.json()["valid"] is False