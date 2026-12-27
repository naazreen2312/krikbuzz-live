
from sqlalchemy.orm import Session
from models import Ball


def get_scoreboard(db: Session, match_id: int, innings: int):
    balls = (
        db.query(Ball)
        .filter(
            Ball.match_id == match_id,
            Ball.innings == innings
        )
        .order_by(Ball.sequence_number)
        .all()
    )

    total_runs = sum(ball.total_runs for ball in balls)

    wickets = sum(ball.is_wicket for ball in balls)

    legal_balls = sum(
        1 for ball in balls
        if ball.extra_type not in ("wide", "no_ball")
    )

    completed_overs = legal_balls // 6
    remaining_balls = legal_balls % 6

    overs = f"{completed_overs}.{remaining_balls}"

    run_rate = (
        round(total_runs * 6 / legal_balls, 2)
        if legal_balls > 0 else 0.0
    )

    return {
        "match_id": match_id,
        "innings": innings,
        "runs": total_runs,
        "wickets": wickets,
        "overs": overs,
        "legal_balls": legal_balls,
        "run_rate": run_rate
    }
