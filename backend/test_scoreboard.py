
from database import SessionLocal
from scoreboard_service import get_scoreboard

db = SessionLocal()

try:
    score = get_scoreboard(db, 1, 1)

    print("LIVE SCOREBOARD TEST")
    print("--------------------")
    print("Runs:", score["runs"])
    print("Wickets:", score["wickets"])
    print("Overs:", score["overs"])
    print("Run Rate:", score["run_rate"])

finally:
    db.close()
