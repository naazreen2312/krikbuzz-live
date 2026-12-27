
from database import SessionLocal
from models import Match, Ball
from ball_service import add_ball

db = SessionLocal()

try:
    match = db.query(Match).filter(Match.id == 1).first()

    if not match:
        print("ERROR: Demo match not found")
    else:
        existing = db.query(Ball).filter(
            Ball.match_id == match.id
        ).first()

        if existing:
            print("BALL TEST DATA ALREADY EXISTS")
        else:
            ball1 = add_ball(
                db, match.id, 1,
                "Rohit Sharma", "Mitchell Starc",
                runs=4
            )

            ball2 = add_ball(
                db, match.id, 1,
                "Rohit Sharma", "Mitchell Starc",
                runs=1
            )

            print("BALL STORAGE TEST SUCCESSFUL")
            print("First delivery:", ball1.sequence_number)
            print("Second delivery:", ball2.sequence_number)

finally:
    db.close()
