
from fastapi.testclient import TestClient
from sqlalchemy import func

from main import app
from database import SessionLocal
from models import Ball

client = TestClient(app)

db = SessionLocal()

try:
    latest_sequence = (
        db.query(func.max(Ball.sequence_number))
        .filter(Ball.match_id == 1)
        .scalar()
    )

    assert latest_sequence is not None and latest_sequence >= 2

finally:
    db.close()

start_sequence = latest_sequence - 2

with client.websocket_connect(
    f"/ws?matchId=1&since={start_sequence}"
) as websocket:

    first = websocket.receive_json()
    second = websocket.receive_json()

    assert first["type"] == "ball_update"
    assert second["type"] == "ball_update"

    first_sequence = first["data"]["sequence_number"]
    second_sequence = second["data"]["sequence_number"]

    print("WEBSOCKET REPLAY TEST")
    print("Expected:", start_sequence + 1, start_sequence + 2)
    print("Received:", first_sequence, second_sequence)

    assert first_sequence == start_sequence + 1
    assert second_sequence == start_sequence + 2

print("WEBSOCKET REPLAY SUCCESSFUL")
