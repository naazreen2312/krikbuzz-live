
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# Login as fan
login_response = client.post(
    "/api/auth/login",
    json={
        "email": "fan1@example.com",
        "password": "Cricket@123"
    }
)

print("LOGIN STATUS:", login_response.status_code)

if login_response.status_code != 200:
    print("LOGIN FAILED:", login_response.json())
    raise SystemExit

token = login_response.json()["token"]

client.headers.update({
    "Authorization": f"Bearer {token}"
})

# Connect to WebSocket
with client.websocket_connect(
    "/ws?matchId=3&since=999999"
) as websocket:

    response = client.post(
        "/api/matches/3/chat",
        json={
            "message": "Testing real-time fan chat"
        }
    )

    print("CHAT API STATUS:", response.status_code)

    if response.status_code != 200:
        print("CHAT ERROR:", response.json())
        raise SystemExit

    print("CHAT RESPONSE:", response.json())

    received = websocket.receive_json()

    print("WEBSOCKET EVENT TYPE:", received.get("type"))
    print("RECEIVED MESSAGE:", received.get("data", {}).get("message"))

    if (
        received.get("type") == "chat_message"
        and received.get("data", {}).get("message")
        == "Testing real-time fan chat"
    ):
        print("REAL-TIME CHAT TEST SUCCESSFUL")
    else:
        print("REAL-TIME CHAT TEST FAILED")
