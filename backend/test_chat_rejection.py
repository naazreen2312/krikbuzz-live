
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

login = client.post(
    "/api/auth/login",
    json={
        "email": "fan1@example.com",
        "password": "Cricket@123"
    }
)

token = login.json()["token"]

client.headers.update({
    "Authorization": f"Bearer {token}"
})

match_id = 3

response = client.post(
    f"/api/matches/{match_id}/chat",
    json={
        "message": "You are an idiot and I hate you"
    }
)

print("ABUSIVE MESSAGE STATUS:", response.status_code)
print("RESPONSE:", response.json())

if response.status_code == 400:
    print("ABUSIVE MESSAGE REJECTION TEST PASSED")
else:
    print("TEST FAILED")
