
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base
from models import Ball
from ball_service import add_ball
from scoreboard_service import get_scoreboard

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

Base.metadata.create_all(bind=engine)

TestingSession = sessionmaker(bind=engine)
db = TestingSession()

try:
    add_ball(db, 1, 1, "Kohli", "Starc", runs=1)

    add_ball(
        db, 1, 1, "Kohli", "Starc",
        runs=0, extras=1, extra_type="wide"
    )

    add_ball(
        db, 1, 1, "Kohli", "Starc",
        runs=1, extras=1, extra_type="no_ball"
    )

    add_ball(db, 1, 1, "Kohli", "Starc", runs=4)

    add_ball(
    db, 1, 1,
    "Kohli", "Starc",
    runs=0,
    is_wicket=True,
    wicket_type="bowled"
)
    add_ball(
    db, 1, 2,
    "Smith", "Bumrah",
    runs=6
)

    innings2 = get_scoreboard(db, 1, 2)

    print("INNINGS 2:", innings2)

    assert innings2["runs"] == 6
    assert innings2["wickets"] == 0
    assert innings2["legal_balls"] == 1
    assert innings2["overs"] == "0.1"
    result = get_scoreboard(db, 1, 1)

    print("SCOREBOARD:", result)

    assert result["runs"] == 8
    assert result["wickets"] == 1
    assert result["legal_balls"] == 3
    assert result["overs"] == "0.3"
    assert result["run_rate"] == 16.0

    print("SCORING ACCURACY TEST PASSED")
    all_balls = (
    db.query(Ball)
    .filter(Ball.match_id == 1)
    .order_by(Ball.sequence_number)
    .all()
)
finally:
    db.close()

sequence_numbers = [
    ball.sequence_number for ball in all_balls
]

print("SEQUENCE NUMBERS:", sequence_numbers)

assert sequence_numbers == [1, 2, 3, 4, 5, 6]

print("BALL SEQUENCE TEST PASSED")

