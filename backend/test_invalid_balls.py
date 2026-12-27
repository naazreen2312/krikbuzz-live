
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base
from models import Ball
from ball_service import add_ball

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

Base.metadata.create_all(bind=engine)

TestingSession = sessionmaker(bind=engine)
db = TestingSession()

invalid_tests = [
    {"innings": 3},
    {"runs": -1},
    {"extras": -1},
    {"extra_type": "invalid"},
    {"batter": ""},
    {"bowler": ""},
    {"is_wicket": True},
    {"is_wicket": False, "wicket_type": "bowled"},
]

try:
    for invalid in invalid_tests:
        data = {
            "match_id": 1,
            "innings": 1,
            "batter": "Kohli",
            "bowler": "Starc",
            "runs": 0,
            "extras": 0,
            "extra_type": None,
            "is_wicket": False,
            "wicket_type": None,
        }

        data.update(invalid)

        try:
            add_ball(db, **data)
            raise AssertionError(
                f"Invalid input was accepted: {invalid}"
            )
        except ValueError:
            print("REJECTED:", invalid)

    saved_balls = db.query(Ball).count()

    print("SAVED INVALID BALLS:", saved_balls)

    assert saved_balls == 0

    print("INVALID BALL VALIDATION TEST PASSED")

finally:
    db.close()
