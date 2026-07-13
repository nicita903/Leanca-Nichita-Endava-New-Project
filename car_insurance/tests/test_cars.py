def test_get_cars(client):
    response = client.get("/api/cars")

    assert response.status_code == 200

    body = response.json()

    assert body["count"] == 1
    assert len(body["items"]) == 1
    assert body["items"][0]["vin"] == "TESTVIN123"
    assert body["items"][0]["make"] == "Dacia"
    assert body["items"][0]["owner"]["name"] == "Test Owner"