
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

login_response = client.post(
    "/api/auth/login",
    json={
        "email": "fan1@example.com",
        "password": "Cricket@123"
    }
)

token = login_response.json()["token"]

client.headers.update({
    "Authorization": f"Bearer {token}"
})

# Test a safe message
safe_response = client.post(
    "/api/matches/3/chat",
    params={"message": "India will win the match!"}
)

print("SAFE MESSAGE STATUS:", safe_response.status_code)

# Test an inappropriate message
bad_response = client.post(
    "/api/matches/3/chat",
    params={"message": "You are an idiot!"}
)

print("INAPPROPRIATE MESSAGE STATUS:", bad_response.status_code)
print("MODERATION RESPONSE:", bad_response.json())

if safe_response.status_code == 200 and bad_response.status_code == 400:
    print("CHAT MODERATION API TEST SUCCESSFUL")
else:
    print("CHAT MODERATION API TEST FAILED")
