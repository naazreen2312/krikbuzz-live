
import asyncio
import time
from unittest.mock import AsyncMock, patch

from websocket_manager import manager


async def main():
    message = {
        "type": "ball_update",
        "data": {
            "sequence_number": 999,
            "runs": 4
        }
    }

    with patch.object(
        manager,
        "active_connections",
        {999: []}
    ):
        start = time.perf_counter()

        await manager.broadcast(999, message)

        elapsed = time.perf_counter() - start

        print("WEBSOCKET DELIVERY SPEED TEST")
        print(f"Broadcast time: {elapsed:.6f} seconds")

        assert elapsed < 1.0

        print("ONE-SECOND BROADCAST CHECK PASSED")


asyncio.run(main())

