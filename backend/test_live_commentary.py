
import asyncio
from unittest.mock import AsyncMock, patch
from types import SimpleNamespace

from live_service import broadcast_ball
from websocket_manager import manager


async def main():
    ball = SimpleNamespace(
        match_id=999,
        sequence_number=1001,
        innings=1,
        over_number=10,
        ball_number=3,
        batter="Virat Kohli",
        bowler="Mitchell Starc",
        runs=6,
        extras=0,
        extra_type=None,
        total_runs=6,
        is_wicket=0,
        wicket_type=None
    )

    with patch.object(
        manager,
        "broadcast",
        new_callable=AsyncMock
    ) as mocked_broadcast:

        await broadcast_ball(ball)

        print("BROADCAST CALLS:", mocked_broadcast.await_count)

        message = mocked_broadcast.await_args.args[1]
        print("EVENT TYPE:", message["type"])
        print("COMMENTARY:", message["data"]["commentary"])

        if (
            message["type"] == "ball_update"
            and message["data"]["total_runs"] == 6
            and message["data"]["commentary"]
        ):
            print("LIVE COMMENTARY INTEGRATION TEST PASSED")
        else:
            print("LIVE COMMENTARY INTEGRATION TEST FAILED")


asyncio.run(main())
