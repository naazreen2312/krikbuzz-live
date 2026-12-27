
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base
from models import Match, Ball
from routes_predictions import is_first_innings_finished

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSession = sessionmaker(bind=engine)
Base.metadata.create_all(bind=engine)
db = TestingSession()

try:
    match = Match(
        team1="Test India",
        team2="Test Australia",
        status="live",
        overs_limit=2
    )

    db.add(match)
    db.commit()
    db.refresh(match)

    print("SECOND INNINGS LOCK TEST")

    assert not is_first_innings_finished(db, match.id, match)
    print("No first innings balls: LOCKED")

    ball = Ball(
        match_id=match.id,
        sequence_number=1,
        innings=1,
        over_number=1,
        ball_number=1,
        batter="Test Batter",
        bowler="Test Bowler",
        runs=1,
        extras=0,
        total_runs=1,
        is_wicket=0
    )

    db.add(ball)
    db.commit()

    assert not is_first_innings_finished(db, match.id, match)
    print("First innings still running: LOCKED")

    db.query(Ball).delete()

    for i in range(12):
        db.add(Ball(
            match_id=match.id,
            sequence_number=i + 1,
            innings=1,
            over_number=(i // 6) + 1,
            ball_number=(i % 6) + 1,
            batter="Test Batter",
            bowler="Test Bowler",
            runs=1,
            extras=0,
            total_runs=1,
            is_wicket=0
        ))

    db.commit()

    assert is_first_innings_finished(db, match.id, match)
    print("Two overs completed: UNLOCKED")

    print("SECOND INNINGS LOCK TEST PASSED")

finally:
    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
