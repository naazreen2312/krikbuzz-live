
import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query

from database import SessionLocal
from models import Match, Ball
from websocket_manager import manager
from ai_service import generate_ball_commentary


router = APIRouter(tags=["WebSocket"])


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    matchId: int = Query(gt=0),
    since: int = Query(default=0, ge=0)
):
    db = SessionLocal()
    connected = False

    try:
        match = db.query(Match).filter(
            Match.id == matchId
        ).first()

        if not match:
            await websocket.close(code=1008)
            return

        async with manager.get_lock(matchId):

            await manager.connect(websocket, matchId, since)
            connected = True

            missed_balls = (
                db.query(Ball)
                .filter(
                    Ball.match_id == matchId,
                    Ball.sequence_number > since
                )
                .order_by(Ball.sequence_number.asc())
                .all()
            )

            for ball in missed_balls:

                ball_data = {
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

                commentary_result = await asyncio.to_thread(
                    generate_ball_commentary,
                    ball_data
                )

                ball_data["commentary"] = commentary_result["commentary"]

                await websocket.send_json({
                    "type": "ball_update",
                    "data": ball_data
                })

                manager.update_sequence(
                    websocket,
                    ball.sequence_number
                )

        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        pass

    except Exception as error:
        print("WebSocket error:", error)

    finally:
        if connected:
            async with manager.get_lock(matchId):
                manager.disconnect(websocket, matchId)

        db.close()
