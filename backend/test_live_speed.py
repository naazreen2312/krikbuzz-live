
import asyncio
from unittest.mock import AsyncMock, patch, MagicMock

from live_service import broadcast_ball


async def main():

    ball = MagicMock()
    ball.match_id = 1
    ball.sequence_number = 245
    ball.innings = 1
    ball.over_number = 1
    ball.ball_number = 5
    ball.batter = "Virat Kohli"
    ball.bowler = "Mitchell Starc"
    ball.runs = 4
    ball.extras = 0
    ball.extra_type = None
    ball.total_runs = 4
    ball.is_wicket = False
    ball.wicket_type = None

    with patch(
        "live_service.manager.broadcast",
        new_callable=AsyncMock
    ) as mock_broadcast:

        with patch(
            "live_service.generate_ball_commentary",
            return_value={"commentary": "Kohli drives for four!"}
        ):
            await broadcast_ball(ball)

            first_call = mock_broadcast.await_args_list[0]
            event = first_call.args[1]

            assert event["type"] == "ball_update"
            assert event["data"]["sequence_number"] == 245

            print("IMMEDIATE BROADCAST TEST PASSED")
            print("Event:", event["type"])
            print("Sequence:", event["data"]["sequence_number"])

            await asyncio.sleep(0.2)

            print("BROADCAST CALLS:", mock_broadcast.await_count)


asyncio.run(main())
