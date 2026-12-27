
from fastapi.testclient import TestClient
from sqlalchemy import func

from main import app
from database import SessionLocal
from models import Match, Ball
from websocket_manager import manager


db = SessionLocal()

try:
    match = db.query(Match).filter(
        Match.status == "live"
    ).first()

    if not match:
        raise RuntimeError("No live match available for testing")

    match_id = match.id

    latest_sequence = db.query(
        func.max(Ball.sequence_number)
    ).filter(
        Ball.match_id == match_id
    ).scalar() or 0

finally:
    db.close()


with TestClient(app) as client:
    with client.websocket_connect(
        f"/ws?matchId={match_id}&since={latest_sequence}"
    ) as websocket:

        message = {
            "type": "ball_update",
            "data": {
                "sequence_number": latest_sequence + 1,
                "innings": 1,
                "over_number": 1,
                "ball_number": 1,
                "batter": "Test Batter",
                "bowler": "Test Bowler",
                "runs": 4,
                "extras": 0,
                "total_runs": 4,
                "is_wicket": False,
                "commentary": "Test boundary"
            }
        }

        import time

        start = time.perf_counter()

        client.portal.call(
            manager.broadcast,
            match_id,
            message
        )

        received = websocket.receive_json()
        elapsed = time.perf_counter() - start

        print("CONNECTED WEBSOCKET TEST")
        print("Event:", received["type"])
        print(
            "Sequence:",
            received["data"]["sequence_number"]
        )
        print(f"Delivery time: {elapsed:.4f} seconds")

        assert received["type"] == "ball_update"
        assert received["data"]["sequence_number"] == latest_sequence + 1
        assert elapsed < 1

        print("CONNECTED WEBSOCKET TEST PASSED")
