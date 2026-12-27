
from sqlalchemy.orm import Session

from models import Ball, Prediction


def get_over_runs(db, match_id, innings, over_number):
    balls = db.query(Ball).filter(
        Ball.match_id == match_id,
        Ball.innings == innings,
        Ball.over_number == over_number
    ).all()

    return sum(ball.total_runs for ball in balls)


def get_prediction_bucket(runs: int):
    if runs <= 5:
        return "0-5"
    elif runs <= 10:
        return "6-10"
    return "11+"


def is_over_started(db, match_id, innings, over_number):
    return db.query(Ball).filter(
        Ball.match_id == match_id,
        Ball.innings == innings,
        Ball.over_number == over_number
    ).first() is not None


def is_over_completed(db, match_id, innings, over_number):
    balls = db.query(Ball).filter(
        Ball.match_id == match_id,
        Ball.innings == innings,
        Ball.over_number == over_number
    ).all()

    legal_balls = sum(
        1 for ball in balls
        if ball.extra_type not in ("wide", "no_ball")
    )

    return legal_balls >= 6


def score_completed_over(
    db: Session,
    match_id: int,
    innings: int,
    over_number: int,
    force: bool = False
):
    if not force and not is_over_completed(
        db, match_id, innings, over_number
    ):
        return None

    predictions = db.query(Prediction).filter(
        Prediction.match_id == match_id,
        Prediction.innings == innings,
        Prediction.over_number == over_number,
        Prediction.actual_runs.is_(None)
    ).all()

    actual_runs = get_over_runs(
        db, match_id, innings, over_number
    )

    actual_bucket = get_prediction_bucket(actual_runs)

    for prediction in predictions:
        prediction.actual_runs = actual_runs
        prediction.points = (
            10 if prediction.predicted_bucket == actual_bucket else 0
        )

    db.commit()

    return actual_runs
