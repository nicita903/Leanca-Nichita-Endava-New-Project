from decimal import Decimal


CAR_ID = "33333333-3333-3333-3333-333333333333"


def test_create_claim(client):
    response = client.post(
        f"/api/cars/{CAR_ID}/claims",
        json={
            "claimDate": "2025-05-20",
            "description": "Broken windshield",
            "amount": 750.00,
        },
    )

    assert response.status_code == 201

    body = response.json()

    assert body["carId"] == CAR_ID
    assert body["claimDate"] == "2025-05-20"
    assert body["description"] == "Broken windshield"

    assert Decimal(
        str(body["amount"])
    ) == Decimal("750.00")


def test_reject_empty_claim_description(client):
    response = client.post(
        f"/api/cars/{CAR_ID}/claims",
        json={
            "claimDate": "2025-05-20",
            "description": "",
            "amount": 750.00,
        },
    )

    assert response.status_code == 422