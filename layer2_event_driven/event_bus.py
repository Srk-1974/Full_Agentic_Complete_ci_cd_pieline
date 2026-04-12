import asyncio
from typing import Callable, Dict, List

class EventBus:
    def __init__(self):
        self.subscribers: Dict[str, List[Callable]] = {}
        self.queue = asyncio.Queue()

    def subscribe(self, event_type: str, callback: Callable):
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(callback)
        print(f"[EventBus] Subscribed {callback.__name__} to '{event_type}'")

    async def publish(self, event_type: str, payload: dict):
        print(f"[EventBus] 📢 Publishing event: '{event_type}'")
        await self.queue.put((event_type, payload))

    async def start_listening(self):
        """Worker loop to process events."""
        print("[EventBus] 🚦 Started routing events...")
        while True:
            event_type, payload = await self.queue.get()
            if event_type in self.subscribers:
                for callback in self.subscribers[event_type]:
                    # Run the callback asynchronously so it doesn't block the bus
                    asyncio.create_task(callback(payload))
            self.queue.task_done()

# Global singleton event bus
bus = EventBus()
