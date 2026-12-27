
import asyncio
from collections import defaultdict

from fastapi import WebSocket


class ConnectionManager:

    def __init__(self):
        self.active_connections = defaultdict(list)
        self.last_sequences = {}
        self.match_locks = defaultdict(asyncio.Lock)

    def get_lock(self, match_id: int):
        return self.match_locks[match_id]

    async def connect(
        self,
        websocket: WebSocket,
        match_id: int,
        since: int = 0
    ):
        await websocket.accept()
        self.active_connections[match_id].append(websocket)
        self.last_sequences[websocket] = since

    def update_sequence(self, websocket: WebSocket, sequence: int):
        self.last_sequences[websocket] = max(
            self.last_sequences.get(websocket, 0),
            sequence
        )

    def disconnect(self, websocket: WebSocket, match_id: int):
        if websocket in self.active_connections[match_id]:
            self.active_connections[match_id].remove(websocket)

        self.last_sequences.pop(websocket, None)

        if not self.active_connections[match_id]:
            self.active_connections.pop(match_id, None)

    async def broadcast(self, match_id: int, message: dict):

        async with self.get_lock(match_id):

            connections = self.active_connections[match_id]

            for connection in connections.copy():
                try:
                    if message.get("type") == "ball_update":
                        sequence = message["data"]["sequence_number"]

                        if sequence <= self.last_sequences.get(connection, 0):
                            continue

                        await connection.send_json(message)
                        self.update_sequence(connection, sequence)

                    else:
                        await connection.send_json(message)

                except Exception:
                    self.disconnect(connection, match_id)


manager = ConnectionManager()
