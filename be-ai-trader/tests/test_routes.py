async def test_sample_trades_route_removed(client):
    res = await client.get("/api/trades")
    assert res.status_code == 404
