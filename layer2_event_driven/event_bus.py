import asyncio
import json
from typing import Callable, Dict, List

class EventBus:
    def __init__(self):
        self.subscribers: Dict[str, List[Callable]] = {}
        self.queue = asyncio.Queue()
        self.stream_queues: List[asyncio.Queue] = [] # For broadcasting to the dashboard

    def subscribe(self, event_type: str, callback: Callable):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(callback)
        print(f"[EventBus] Subscribed {callback.__name__} to '{event_type}'")

    async def publish(self, event_type: str, payload: dict):
        print(f"[EventBus] 📢 Publishing event: '{event_type}'")
        await self.queue.put((event_type, payload))
        
        # Broadcast immediately to any connected Web Dashboards!
        for sq in self.stream_queues:
            await sq.put((event_type, payload))

    async def event_generator(self):
        """Generator that yields events in Server-Sent Event (SSE) format for the Web UI."""
        q = asyncio.Queue()
        self.stream_queues.append(q)
        try:
            while True:
                event_type, payload = await q.get()
                data = json.dumps({"type": event_type, "payload": payload})
                yield f"data: {data}\n\n"
        except asyncio.CancelledError:
            self.stream_queues.remove(q)

    async def start_listening(self):
        """Worker loop to process backend agent events."""
        print("[EventBus] 🚦 Started routing events...")
        while True:
            event_type, payload = await self.queue.get()
            if event_type in self.subscribers:
                for callback in self.subscribers[event_type]:
                    # Run the callback asynchronously so it doesn't block
                    asyncio.create_task(callback(payload))
            self.queue.task_done()

# Global singleton event bus
bus = EventBus()
