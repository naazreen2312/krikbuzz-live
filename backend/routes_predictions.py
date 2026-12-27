
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from models import Match, Prediction, User, Ball
from auth import get_current_user
from schemas import PredictionRequest
from prediction_service import is_over_started


router = APIRouter(
    prefix="/api/matches",
    tags=["Predictions"]
)


def is_first_innings_finished(db, match_id, match):
    first_balls = db.query(Ball).filter(
        Ball.match_id == match_id,
        Ball.innings == 1
    ).all()

    if not first_balls:
        return False

    wickets = sum(ball.is_wicket for ball in first_balls)

    legal_balls = sum(
        1 for ball in first_balls
        if ball.extra_type not in ("wide", "no_ball")
    )

    return (
        wickets >= 10
        or legal_balls >= match.overs_limit * 6
    )


@router.post("/{match_id}/predictions")
def submit_prediction(
    match_id: int,
    data: PredictionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    if match.status != "live":
        raise HTTPException(
            status_code=400,
            detail="Predictions are available only during live matches"
        )

    if data.over_number > match.overs_limit:
        raise HTTPException(status_code=400, detail="Invalid over number")

    if data.innings == 2 and not is_first_innings_finished(
        db, match_id, match
    ):
        raise HTTPException(
            status_code=400,
            detail="Second innings predictions open after the first innings finishes"
        )

    existing = db.query(Prediction).filter(
        Prediction.user_id == current_user.id,
        Prediction.match_id == match_id,
        Prediction.innings == data.innings,
        Prediction.over_number == data.over_number
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="You have already predicted for this over"
        )

    if is_over_started(
        db, match_id, data.innings, data.over_number
    ):
        raise HTTPException(
            status_code=400,
            detail="Predictions are locked because this over has started"
        )

    prediction = Prediction(
        user_id=current_user.id,
        match_id=match_id,
        innings=data.innings,
        over_number=data.over_number,
        predicted_bucket=data.predicted_bucket
    )

    try:
        db.add(prediction)
        db.commit()
        db.refresh(prediction)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="You have already predicted for this over"
        )

    return {
        "message": "Prediction submitted successfully",
        "prediction_id": prediction.id,
        "predicted_bucket": prediction.predicted_bucket
    }


@router.get("/{match_id}/leaderboard")
def get_leaderboard(
    match_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    results = (
        db.query(
            User.id,
            User.name,
            Prediction.points
        )
        .join(Prediction, Prediction.user_id == User.id)
        .filter(Prediction.match_id == match_id)
        .all()
    )

    scores = {}

    for user_id, name, points in results:
        if user_id not in scores:
            scores[user_id] = {
                "user_id": user_id,
                "name": name,
                "points": 0
            }

        scores[user_id]["points"] += points

    leaderboard = sorted(
        scores.values(),
        key=lambda item: (-item["points"], item["name"].lower())
    )

    return leaderboard
