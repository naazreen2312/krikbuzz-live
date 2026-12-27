
import asyncio
import random

from database import SessionLocal
from models import Match, Ball
from ball_service import add_ball
from live_service import broadcast_ball
from prediction_service import score_completed_over


active_simulators = {}


BATTERS = [
    "Rohit Sharma",
    "Virat Kohli",
    "Shubman Gill",
    "KL Rahul",
    "Suryakumar Yadav"
]

BOWLERS = [
    "Mitchell Starc",
    "Pat Cummins",
    "Josh Hazlewood",
    "Adam Zampa"
]


def get_innings_state(db, match_id, innings):
    balls = db.query(Ball).filter(
        Ball.match_id == match_id,
        Ball.innings == innings
    ).all()

    runs = sum(ball.total_runs for ball in balls)
    wickets = sum(ball.is_wicket for ball in balls)

    legal_balls = sum(
        1 for ball in balls
        if ball.extra_type not in ("wide", "no_ball")
    )

    return runs, wickets, legal_balls


async def simulate_match(match_id: int):

    try:
        while True:
            db = SessionLocal()

            try:
                match = db.query(Match).filter(
                    Match.id == match_id
                ).first()

                if not match or match.status != "live":
                    break

                last_ball = db.query(Ball).filter(
                    Ball.match_id == match_id
                ).order_by(
                    Ball.sequence_number.desc()
                ).first()

                innings = last_ball.innings if last_ball else 1

                runs, wickets, legal_balls = get_innings_state(
                    db, match_id, innings
                )

                innings_finished = (
                    wickets >= 10
                    or legal_balls >= match.overs_limit * 6
                )

                if innings == 2:
                    first_innings_runs, _, _ = get_innings_state(
                        db, match_id, 1
                    )

                    if runs > first_innings_runs:
                        innings_finished = True

                if innings_finished:

                    # Score any unfinished final over.
                    if last_ball and last_ball.innings == innings:
                        score_completed_over(
                            db=db,
                            match_id=match_id,
                            innings=innings,
                            over_number=last_ball.over_number,
                            force=True
                        )

                    if innings == 1:
                        innings = 2

                    else:
                        match.status = "completed"
                        db.commit()
                        break

                runs_scored = random.choice(
                    [0, 0, 1, 1, 2, 3, 4, 4, 6]
                )

                is_wicket = random.random() < 0.05

                ball = add_ball(
                    db=db,
                    match_id=match_id,
                    innings=innings,
                    batter=random.choice(BATTERS),
                    bowler=random.choice(BOWLERS),
                    runs=runs_scored,
                    extras=0,
                    extra_type=None,
                    is_wicket=is_wicket,
                    wicket_type="bowled" if is_wicket else None
                )

                if ball.ball_number == 6:
                    score_completed_over(
                        db=db,
                        match_id=match_id,
                        innings=ball.innings,
                        over_number=ball.over_number
                    )

                await broadcast_ball(ball)

            finally:
                db.close()

            await asyncio.sleep(3)

    finally:
        active_simulators.pop(match_id, None)


def start_simulator(match_id: int):

    if match_id in active_simulators:
        return False

    task = asyncio.create_task(simulate_match(match_id))
    active_simulators[match_id] = task

    return True

import asyncio
import random

from database import SessionLocal
from models import Match, Ball
from ball_service import add_ball
from live_service import broadcast_ball
from prediction_service import score_completed_over


active_simulators = {}


BATTERS = [
    "Rohit Sharma",
    "Virat Kohli",
    "Shubman Gill",
    "KL Rahul",
    "Suryakumar Yadav"
]

BOWLERS = [
    "Mitchell Starc",
    "Pat Cummins",
    "Josh Hazlewood",
    "Adam Zampa"
]


def get_innings_state(db, match_id, innings):
    balls = db.query(Ball).filter(
        Ball.match_id == match_id,
        Ball.innings == innings
    ).all()

    runs = sum(ball.total_runs for ball in balls)
    wickets = sum(ball.is_wicket for ball in balls)

    legal_balls = sum(
        1 for ball in balls
        if ball.extra_type not in ("wide", "no_ball")
    )

    return runs, wickets, legal_balls


async def simulate_match(match_id: int):

    try:
        while True:
            db = SessionLocal()

            try:
                match = db.query(Match).filter(
                    Match.id == match_id
                ).first()

                if not match or match.status != "live":
                    break

                last_ball = db.query(Ball).filter(
                    Ball.match_id == match_id
                ).order_by(
                    Ball.sequence_number.desc()
                ).first()

                innings = last_ball.innings if last_ball else 1

                runs, wickets, legal_balls = get_innings_state(
                    db, match_id, innings
                )

                innings_finished = (
                    wickets >= 10
                    or legal_balls >= match.overs_limit * 6
                )

                if innings == 2:
                    first_innings_runs, _, _ = get_innings_state(
                        db, match_id, 1
                    )

                    if runs > first_innings_runs:
                        innings_finished = True

                if innings_finished:

                    # Score any unfinished final over.
                    if last_ball and last_ball.innings == innings:
                        score_completed_over(
                            db=db,
                            match_id=match_id,
                            innings=innings,
                            over_number=last_ball.over_number,
                            force=True
                        )

                    if innings == 1:
                        innings = 2

                    else:
                        match.status = "completed"
                        db.commit()
                        break

                runs_scored = random.choice(
                    [0, 0, 1, 1, 2, 3, 4, 4, 6]
                )

                is_wicket = random.random() < 0.05

                ball = add_ball(
                    db=db,
                    match_id=match_id,
                    innings=innings,
                    batter=random.choice(BATTERS),
                    bowler=random.choice(BOWLERS),
                    runs=runs_scored,
                    extras=0,
                    extra_type=None,
                    is_wicket=is_wicket,
                    wicket_type="bowled" if is_wicket else None
                )

                if ball.ball_number == 6:
                    score_completed_over(
                        db=db,
                        match_id=match_id,
                        innings=ball.innings,
                        over_number=ball.over_number
                    )

                await broadcast_ball(ball)

            finally:
                db.close()

            await asyncio.sleep(3)

    finally:
        active_simulators.pop(match_id, None)


def start_simulator(match_id: int):

    if match_id in active_simulators:
        return False

    task = asyncio.create_task(simulate_match(match_id))
    active_simulators[match_id] = task

    return True

import asyncio
import random

from database import SessionLocal
from models import Match, Ball
from ball_service import add_ball
from live_service import broadcast_ball
from prediction_service import score_completed_over


active_simulators = {}


BATTERS = [
    "Rohit Sharma",
    "Virat Kohli",
    "Shubman Gill",
    "KL Rahul",
    "Suryakumar Yadav"
]

BOWLERS = [
    "Mitchell Starc",
    "Pat Cummins",
    "Josh Hazlewood",
    "Adam Zampa"
]


def get_innings_state(db, match_id, innings):
    balls = db.query(Ball).filter(
        Ball.match_id == match_id,
        Ball.innings == innings
    ).all()

    runs = sum(ball.total_runs for ball in balls)
    wickets = sum(ball.is_wicket for ball in balls)

    legal_balls = sum(
        1 for ball in balls
        if ball.extra_type not in ("wide", "no_ball")
    )

    return runs, wickets, legal_balls


async def simulate_match(match_id: int):

    try:
        while True:
            db = SessionLocal()

            try:
                match = db.query(Match).filter(
                    Match.id == match_id
                ).first()

                if not match or match.status != "live":
                    break

                last_ball = db.query(Ball).filter(
                    Ball.match_id == match_id
                ).order_by(
                    Ball.sequence_number.desc()
                ).first()

                innings = last_ball.innings if last_ball else 1

                runs, wickets, legal_balls = get_innings_state(
                    db, match_id, innings
                )

                innings_finished = (
                    wickets >= 10
                    or legal_balls >= match.overs_limit * 6
                )

                if innings == 2:
                    first_innings_runs, _, _ = get_innings_state(
                        db, match_id, 1
                    )

                    if runs > first_innings_runs:
                        innings_finished = True

                if innings_finished:

                    # Score any unfinished final over.
                    if last_ball and last_ball.innings == innings:
                        score_completed_over(
                            db=db,
                            match_id=match_id,
                            innings=innings,
                            over_number=last_ball.over_number,
                            force=True
                        )

                    if innings == 1:
                        innings = 2

                    else:
                        match.status = "completed"
                        db.commit()
                        break

                runs_scored = random.choice(
                    [0, 0, 1, 1, 2, 3, 4, 4, 6]
                )

                is_wicket = random.random() < 0.05

                ball = add_ball(
                    db=db,
                    match_id=match_id,
                    innings=innings,
                    batter=random.choice(BATTERS),
                    bowler=random.choice(BOWLERS),
                    runs=runs_scored,
                    extras=0,
                    extra_type=None,
                    is_wicket=is_wicket,
                    wicket_type="bowled" if is_wicket else None
                )

                if ball.ball_number == 6:
                    score_completed_over(
                        db=db,
                        match_id=match_id,
                        innings=ball.innings,
                        over_number=ball.over_number
                    )

                await broadcast_ball(ball)

            finally:
                db.close()

            await asyncio.sleep(3)

    finally:
        active_simulators.pop(match_id, None)


def start_simulator(match_id: int):

    if match_id in active_simulators:
        return False

    task = asyncio.create_task(simulate_match(match_id))
    active_simulators[match_id] = task

    return True

import asyncio
import random

from database import SessionLocal
from models import Match, Ball
from ball_service import add_ball
from live_service import broadcast_ball
from prediction_service import score_completed_over


active_simulators = {}


BATTERS = [
    "Rohit Sharma",
    "Virat Kohli",
    "Shubman Gill",
    "KL Rahul",
    "Suryakumar Yadav"
]

BOWLERS = [
    "Mitchell Starc",
    "Pat Cummins",
    "Josh Hazlewood",
    "Adam Zampa"
]


def get_innings_state(db, match_id, innings):
    balls = db.query(Ball).filter(
        Ball.match_id == match_id,
        Ball.innings == innings
    ).all()

    runs = sum(ball.total_runs for ball in balls)
    wickets = sum(ball.is_wicket for ball in balls)

    legal_balls = sum(
        1 for ball in balls
        if ball.extra_type not in ("wide", "no_ball")
    )

    return runs, wickets, legal_balls


async def simulate_match(match_id: int):

    try:
        while True:
            db = SessionLocal()

            try:
                match = db.query(Match).filter(
                    Match.id == match_id
                ).first()

                if not match or match.status != "live":
                    break

                last_ball = db.query(Ball).filter(
                    Ball.match_id == match_id
                ).order_by(
                    Ball.sequence_number.desc()
                ).first()

                innings = last_ball.innings if last_ball else 1

                runs, wickets, legal_balls = get_innings_state(
                    db, match_id, innings
                )

                innings_finished = (
                    wickets >= 10
                    or legal_balls >= match.overs_limit * 6
                )

                if innings == 2:
                    first_innings_runs, _, _ = get_innings_state(
                        db, match_id, 1
                    )

                    if runs > first_innings_runs:
                        innings_finished = True

                if innings_finished:

                    # Score any unfinished final over.
                    if last_ball and last_ball.innings == innings:
                        score_completed_over(
                            db=db,
                            match_id=match_id,
                            innings=innings,
                            over_number=last_ball.over_number,
                            force=True
                        )

                    if innings == 1:
                        innings = 2

                    else:
                        match.status = "completed"
                        db.commit()
                        break

                runs_scored = random.choice(
                    [0, 0, 1, 1, 2, 3, 4, 4, 6]
                )

                is_wicket = random.random() < 0.05

                ball = add_ball(
                    db=db,
                    match_id=match_id,
                    innings=innings,
                    batter=random.choice(BATTERS),
                    bowler=random.choice(BOWLERS),
                    runs=runs_scored,
                    extras=0,
                    extra_type=None,
                    is_wicket=is_wicket,
                    wicket_type="bowled" if is_wicket else None
                )

                if ball.ball_number == 6:
                    score_completed_over(
                        db=db,
                        match_id=match_id,
                        innings=ball.innings,
                        over_number=ball.over_number
                    )

                await broadcast_ball(ball)

            finally:
                db.close()

            await asyncio.sleep(3)

    finally:
        active_simulators.pop(match_id, None)


def start_simulator(match_id: int):

    if match_id in active_simulators:
        return False

    task = asyncio.create_task(simulate_match(match_id))
    active_simulators[match_id] = task

    return True
