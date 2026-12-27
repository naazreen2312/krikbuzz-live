
from sqlalchemy.orm import Session
from models import Ball


VALID_EXTRA_TYPES = {
    None,
    "wide",
    "no_ball",
    "bye",
    "leg_bye",
    "penalty"
}


def add_ball(
    db: Session,
    match_id: int,
    innings: int,
    batter: str,
    bowler: str,
    runs: int = 0,
    extras: int = 0,
    extra_type: str = None,
    is_wicket: bool = False,
    wicket_type: str = None
):
    # Validate inputs before changing the database
    if match_id <= 0:
        raise ValueError("Invalid match ID")

    if innings not in (1, 2):
        raise ValueError("Innings must be 1 or 2")

    if not isinstance(runs, int) or runs < 0:
        raise ValueError("Runs must be a non-negative integer")

    if not isinstance(extras, int) or extras < 0:
        raise ValueError("Extras must be a non-negative integer")

    if extra_type not in VALID_EXTRA_TYPES:
        raise ValueError("Invalid extra type")

    if not batter or not batter.strip():
        raise ValueError("Batter name is required")

    if not bowler or not bowler.strip():
        raise ValueError("Bowler name is required")

    if not isinstance(is_wicket, bool):
        raise ValueError("is_wicket must be True or False")

    if is_wicket and not wicket_type:
        raise ValueError("Wicket type is required")

    if not is_wicket and wicket_type:
        raise ValueError("Wicket type provided without a wicket")

    last_ball = (
        db.query(Ball)
        .filter(Ball.match_id == match_id)
        .order_by(Ball.sequence_number.desc())
        .first()
    )

    sequence_number = (
        last_ball.sequence_number + 1 if last_ball else 1
    )

    previous_balls = (
        db.query(Ball)
        .filter(
            Ball.match_id == match_id,
            Ball.innings == innings
        )
        .all()
    )

    legal_balls = sum(
        1 for ball in previous_balls
        if ball.extra_type not in ("wide", "no_ball")
    )

    if extra_type in ("wide", "no_ball"):
        over_number = legal_balls // 6 + 1
        ball_number = legal_balls % 6 + 1
    else:
        legal_balls += 1
        over_number = (legal_balls - 1) // 6 + 1
        ball_number = (legal_balls - 1) % 6 + 1

    ball = Ball(
        match_id=match_id,
        sequence_number=sequence_number,
        innings=innings,
        over_number=over_number,
        ball_number=ball_number,
        batter=batter.strip(),
        bowler=bowler.strip(),
        runs=runs,
        extras=extras,
        extra_type=extra_type,
        total_runs=runs + extras,
        is_wicket=1 if is_wicket else 0,
        wicket_type=wicket_type
    )

    db.add(ball)
    db.commit()
    db.refresh(ball)

    return ball
