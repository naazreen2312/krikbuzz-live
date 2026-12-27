
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base
from models import User, Match, Ball, Prediction
from prediction_service import score_completed_over


# Create a separate temporary database
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

Base.metadata.create_all(bind=engine)

TestSession = sessionmaker(bind=engine)
db = TestSession()

try:
    # Create a test fan
    fan = User(
        name="Integration Test Fan",
        email="integration_test@example.com",
        hashed_password="test_hash",
        role="fan"
    )
    db.add(fan)
    db.commit()
    db.refresh(fan)

    # Create a test live match
    match = Match(
        team1="India",
        team2="Australia",
        status="live",
        overs_limit=20
    )
    db.add(match)
    db.commit()
    db.refresh(match)

    # Fan predicts 6-10 runs
    prediction = Prediction(
        user_id=fan.id,
        match_id=match.id,
        innings=1,
        over_number=1,
        predicted_bucket="6-10"
    )
    db.add(prediction)
    db.commit()

    # Insert six legal balls totaling 6 runs
    ball_runs = [1, 1, 2, 0, 1, 1]

    for number, runs in enumerate(ball_runs, start=1):
        ball = Ball(
            match_id=match.id,
            sequence_number=number,
            innings=1,
            over_number=1,
            ball_number=number,
            batter="Test Batter",
            bowler="Test Bowler",
            runs=runs,
            extras=0,
            extra_type=None,
            total_runs=runs,
            is_wicket=0,
            wicket_type=None
        )
        db.add(ball)

    db.commit()

    # Automatically score the completed over
    actual_runs = score_completed_over(
        db,
        match.id,
        1,
        1
    )

    db.refresh(prediction)

    # Verify scoring
    assert actual_runs == 6
    assert prediction.actual_runs == 6
    assert prediction.points == 10

    # Verify leaderboard calculation
    results = (
        db.query(User.id, User.name, Prediction.points)
        .join(Prediction, Prediction.user_id == User.id)
        .filter(Prediction.match_id == match.id)
        .all()
    )

    leaderboard = {}

    for user_id, name, points in results:
        if user_id not in leaderboard:
            leaderboard[user_id] = {
                "name": name,
                "points": 0
            }

        leaderboard[user_id]["points"] += points

    assert leaderboard[fan.id]["points"] == 10

    print("PREDICTION INTEGRATION TEST")
    print("Actual runs:", actual_runs)
    print("Prediction bucket:", prediction.predicted_bucket)
    print("Points awarded:", prediction.points)
    print("Leaderboard:", leaderboard[fan.id])
    print("PREDICTION INTEGRATION TEST PASSED")

finally:
    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
