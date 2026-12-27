
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from main import app
from routes_chat import manager

client = TestClient(app)

login = client.post(
    "/api/auth/login",
    json={
        "email": "fan1@example.com",
        "password": "Cricket@123"
    }
)

assert login.status_code == 200

token = login.json()["token"]

client.headers.update({
    "Authorization": f"Bearer {token}"
})

match_id = 3

with patch.object(
    manager,
    "broadcast",
    new_callable=AsyncMock
) as mocked_broadcast:

    response = client.post(
        f"/api/matches/{match_id}/chat",
        json={
            "message": "You are an idiot and I hate you"
        }
    )

    print("ABUSIVE MESSAGE STATUS:", response.status_code)
    print("BROADCAST CALL COUNT:", mocked_broadcast.await_count)

    if (
        response.status_code == 400
        and mocked_broadcast.await_count == 0
    ):
        print("REJECTED MESSAGE NOT BROADCAST: PASSED")
    else:
        print("REJECTED MESSAGE NOT BROADCAST: FAILED")
