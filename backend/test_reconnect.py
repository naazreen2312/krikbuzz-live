
from fastapi.testclient import TestClient
from main import app
from database import SessionLocal
from models import Ball
from ball_service import add_ball

client = TestClient(app)

# Get the latest sequence number
db = SessionLocal()

try:
    latest = db.query(Ball).filter(
        Ball.match_id == 1
    ).order_by(Ball.sequence_number.desc()).first()

    last_sequence = latest.sequence_number if latest else 0

finally:
    db.close()

print("LAST RECEIVED SEQUENCE:", last_sequence)

# First connection
with client.websocket_connect(
    f"/ws?matchId=1&since={last_sequence}"
):
    print("FIRST CONNECTION SUCCESSFUL")

# Create two deliveries while disconnected
db = SessionLocal()

try:
    ball1 = add_ball(
        db=db,
        match_id=1,
        innings=1,
        batter="Test Batter 1",
        bowler="Test Bowler",
        runs=1,
        extras=0,
        extra_type=None,
        is_wicket=False,
        wicket_type=None
    )

    ball2 = add_ball(
        db=db,
        match_id=1,
        innings=1,
        batter="Test Batter 2",
        bowler="Test Bowler",
        runs=4,
        extras=0,
        extra_type=None,
        is_wicket=False,
        wicket_type=None
    )

    expected_sequences = [
        ball1.sequence_number,
        ball2.sequence_number
    ]

finally:
    db.close()

print("MISSED DELIVERIES CREATED:", expected_sequences)

# Reconnect and receive missed deliveries
received_sequences = []

with client.websocket_connect(
    f"/ws?matchId=1&since={last_sequence}"
) as websocket:

    print("RECONNECTED SUCCESSFULLY")

    while expected_sequences[-1] not in received_sequences:
        message = websocket.receive_json()

        assert message["type"] == "ball_update"

        ball_data = message["data"]
        sequence = ball_data["sequence_number"]

        if sequence in expected_sequences:
            received_sequences.append(sequence)

            print("REPLAYED BALL:", sequence)
            print("COMMENTARY:", ball_data["commentary"])

            assert ball_data["commentary"]

print("REPLAYED SEQUENCES:", received_sequences)

assert received_sequences == expected_sequences

print("WEBSOCKET RECONNECTION AND COMMENTARY TEST SUCCESSFUL")
