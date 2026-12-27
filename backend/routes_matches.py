
from fastapi import APIRouter, Depends, HTTPException, Query, Path
from sqlalchemy.orm import Session

from auth import require_admin
from simulator_service import start_simulator
from database import get_db
from models import Match, Ball
from scoreboard_service import get_scoreboard


router = APIRouter(
    prefix="/api/matches",
    tags=["Matches"]
)


@router.get("")
def get_matches(db: Session = Depends(get_db)):
    matches = db.query(Match).order_by(Match.id).all()

    result = []

    for match in matches:
        result.append({
            "id": match.id,
            "team1": match.team1,
            "team2": match.team2,
            "status": match.status,
            "overs_limit": match.overs_limit,
            "scoreboard": get_scoreboard(db, match.id, 1),
            "innings2_scoreboard": get_scoreboard(
                db, match.id, 2
            )
        })

    return result


@router.get("/{match_id}/balls")
def get_match_balls(
    match_id: int = Path(gt=0),
    since: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    balls = (
        db.query(Ball)
        .filter(
            Ball.match_id == match_id,
            Ball.sequence_number > since
        )
        .order_by(Ball.sequence_number.asc())
        .all()
    )

    return [
        {
            "sequence_number": ball.sequence_number,
            "innings": ball.innings,
            "over_number": ball.over_number,
            "ball_number": ball.ball_number,
            "batter": ball.batter,
            "bowler": ball.bowler,
            "runs": ball.runs,
            "extras": ball.extras,
            "extra_type": ball.extra_type,
            "total_runs": ball.total_runs,
            "is_wicket": bool(ball.is_wicket),
            "wicket_type": ball.wicket_type
        }
        for ball in balls
    ]


@router.post("/{match_id}/simulate")
async def start_match_simulation(
    match_id: int = Path(gt=0),
    current_user=Depends(require_admin),
    db: Session = Depends(get_db)
):
    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found"
        )

    if match.status != "live":
        raise HTTPException(
            status_code=400,
            detail="Match is not live"
        )

    started = start_simulator(match_id)

    if not started:
        return {"message": "Simulator is already running"}

    return {
        "message": "Match simulator started successfully"
    }
