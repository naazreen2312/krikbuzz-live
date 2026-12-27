
from fastapi.testclient import TestClient
from main import app
from database import SessionLocal
from models import ChatMessage

client = TestClient(app)

# Login
login = client.post(
    "/api/auth/login",
    json={
        "email": "fan1@example.com",
        "password": "Cricket@123"
    }
)

assert login.status_code == 200, "Login failed"

token = login.json()["token"]

client.headers.update({
    "Authorization": f"Bearer {token}"
})

match_id = 3

# Count existing messages before rejection
db = SessionLocal()

before_count = db.query(ChatMessage).filter(
    ChatMessage.match_id == match_id
).count()

db.close()

# Send abusive message
response = client.post(
    f"/api/matches/{match_id}/chat",
    json={
        "message": "You are an idiot and I hate you"
    }
)

print("ABUSIVE MESSAGE STATUS:", response.status_code)

# Count messages after rejection
db = SessionLocal()

after_count = db.query(ChatMessage).filter(
    ChatMessage.match_id == match_id
).count()

db.close()

print("MESSAGES BEFORE:", before_count)
print("MESSAGES AFTER:", after_count)

if response.status_code == 400 and before_count == after_count:
    print("REJECTED MESSAGE NOT SAVED: PASSED")
else:
    print("REJECTED MESSAGE NOT SAVED: FAILED")
