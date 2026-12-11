async def test_trade_crud(client):
    res = await client.post(
        "/api/v1/trades", json={"symbol": "aapl", "side": "BUY", "quantity": "10", "price": "190.5"}
    )
    assert res.status_code == 201
    trade = res.json()
    assert trade["symbol"] == "AAPL"

    res = await client.get(f"/api/v1/trades/{trade['id']}")
    assert res.status_code == 200

    res = await client.patch(f"/api/v1/trades/{trade['id']}", json={"price": "200"})
    assert res.status_code == 200
    assert float(res.json()["price"]) == 200

    res = await client.delete(f"/api/v1/trades/{trade['id']}")
    assert res.status_code == 204

    res = await client.get(f"/api/v1/trades/{trade['id']}")
    assert res.status_code == 404
