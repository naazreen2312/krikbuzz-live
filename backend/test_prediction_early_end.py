
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base
from models import Match, Ball, User, Prediction
from prediction_service import score_completed_over

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSession = sessionmaker(bind=engine)

Base.metadata.create_all(bind=engine)

db = TestingSession()

try:
    user = User(
        name="Prediction Test",
        email="prediction_test@example.com",
        hashed_password="test_hash",
        role="fan"
    )

    match = Match(
        team1="Test India",
        team2="Test Australia",
        status="live",
        overs_limit=20
    )

    db.add_all([user, match])
    db.commit()
    db.refresh(user)
    db.refresh(match)

    prediction = Prediction(
        user_id=user.id,
        match_id=match.id,
        innings=1,
        over_number=1,
        predicted_bucket="6-10"
    )

    db.add(prediction)

    # Only 3 legal balls before the innings ends.
    test_balls = [
        Ball(match_id=match.id, sequence_number=1,
             innings=1, over_number=1, ball_number=1,
             batter="Test Batter", bowler="Test Bowler",
             runs=2, extras=0, total_runs=2,
             is_wicket=0),
        Ball(match_id=match.id, sequence_number=2,
             innings=1, over_number=1, ball_number=2,
             batter="Test Batter", bowler="Test Bowler",
             runs=3, extras=0, total_runs=3,
             is_wicket=0),
        Ball(match_id=match.id, sequence_number=3,
             innings=1, over_number=1, ball_number=3,
             batter="Test Batter", bowler="Test Bowler",
             runs=2, extras=0, total_runs=2,
             is_wicket=0)
    ]

    db.add_all(test_balls)
    db.commit()

    actual_runs = score_completed_over(
        db,
        match.id,
        1,
        1,
        force=True
    )

    db.refresh(prediction)

    print("EARLY INNINGS SCORING TEST")
    print("Actual runs:", actual_runs)
    print("Prediction points:", prediction.points)

    assert actual_runs == 7
    assert prediction.points == 10
    assert prediction.actual_runs == 7

    print("EARLY INNINGS SCORING TEST PASSED")

finally:
    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
