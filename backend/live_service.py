
import asyncio

from websocket_manager import manager
from ai_service import generate_ball_commentary


async def generate_and_send_commentary(match_id, ball_data):
    try:
        commentary_result = await asyncio.to_thread(
            generate_ball_commentary,
            ball_data
        )

        commentary_message = {
            "type": "commentary_update",
            "data": {
                "sequence_number": ball_data["sequence_number"],
                "commentary": commentary_result["commentary"]
            }
        }

        await manager.broadcast(match_id, commentary_message)

    except Exception as error:
        print("Commentary generation error:", error)


async def broadcast_ball(ball):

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
        "wicket_type": ball.wicket_type,
        "commentary": "Ball delivered. Commentary loading..."
    }

    message = {
        "type": "ball_update",
        "data": ball_data
    }

    # Broadcast the ball immediately.
    await manager.broadcast(ball.match_id, message)

    # Generate AI commentary without delaying the live update.
    asyncio.create_task(
        generate_and_send_commentary(ball.match_id, ball_data)
    )
