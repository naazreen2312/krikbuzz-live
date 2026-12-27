
import asyncio
from fastapi.testclient import TestClient
from main import app
from database import SessionLocal
from models import Ball
from ball_service import add_ball
from live_service import broadcast_ball

client = TestClient(app)

db = SessionLocal()

try:
    latest_ball = db.query(Ball).filter(
        Ball.match_id == 1
    ).order_by(Ball.sequence_number.desc()).first()

    last_sequence = latest_ball.sequence_number if latest_ball else 0

finally:
    db.close()

print("Connecting after sequence:", last_sequence)

with client.websocket_connect(
    f"/ws?matchId=1&since={last_sequence}"
) as websocket:

    print("WEBSOCKET CONNECTED")

    db = SessionLocal()

    try:
        ball = add_ball(
            db=db,
            match_id=1,
            innings=1,
            batter="WEBSOCKET_TEST_BATTER",
            bowler="WEBSOCKET_TEST_BOWLER",
            runs=4,
            extras=0,
            extra_type=None,
            is_wicket=False,
            wicket_type=None
        )

        expected_sequence = ball.sequence_number

        asyncio.run(broadcast_ball(ball))

    finally:
        db.close()

    while True:
        message = websocket.receive_json()

        if (
            message.get("type") == "ball_update"
            and message.get("data", {}).get("sequence_number") == expected_sequence
        ):
            break

    live_ball = message["data"]

    print("LIVE BALL RECEIVED")
    print("Sequence:", live_ball["sequence_number"])
    print("Runs:", live_ball["runs"])
    print("Commentary:", live_ball["commentary"])

    assert live_ball["runs"] == 4
    assert live_ball["commentary"]
    assert "FOUR!" in live_ball["commentary"]

    print("LIVE WEBSOCKET COMMENTARY TEST SUCCESSFUL")
