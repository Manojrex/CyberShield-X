from fastapi import WebSocket

class Manager:
    def __init__(self): self.connections: list[WebSocket] = []
    async def connect(self, ws):
        await ws.accept(); self.connections.append(ws)
    def disconnect(self, ws):
        if ws in self.connections: self.connections.remove(ws)
    async def broadcast(self, message):
        for ws in self.connections[:]:
            try: await ws.send_json(message)
            except Exception: self.disconnect(ws)

manager = Manager()
