import abc
import asyncio
import logging
from typing import Any, List, Optional
from mcp import ClientSession
from pydantic import BaseModel

logger = logging.getLogger(__name__)

class ToolResult(BaseModel):
    content: List[Any]
    is_error: bool = False

class MCPClient(abc.ABC):
    def __init__(self, name: str):
        self.name = name
        self.session: Optional[ClientSession] = None
        self._stop_event = asyncio.Event()
        self._task: Optional[asyncio.Task] = None
        self._init_error: Optional[Exception] = None

    @abc.abstractmethod
    async def _run(self):
        """Internal method to manage the connection context life cycle."""
        pass

    async def connect(self):
        """Starts the connection task and waits for the session to initialize."""
        self._stop_event.clear()
        self._init_error = None
        self._task = asyncio.create_task(self._run())
        
        # Wait for session to be ready or the task to fail
        while self.session is None and not self._task.done():
            await asyncio.sleep(0.1)
        
        if self._task.done() and self.session is None:
            # Task finished unexpectedly (likely an error)
            await self._task  # Raise the exception if the task failed
            raise RuntimeError(f"Client {self.name} failed to initialize without exception")

    async def disconnect(self):
        """Signals the connection task to exit and waits for it to finish."""
        self._stop_event.set()
        if self._task:
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            except Exception as e:
                logger.error(f"Error during {self.name} disconnection: {e}")
            finally:
                self._task = None
        self.session = None

    async def list_tools(self):
        if not self.session:
            raise RuntimeError(f"Client {self.name} not connected")
        return await self.session.list_tools()

    async def call_tool(self, tool_name: str, arguments: dict):
        if not self.session:
            raise RuntimeError(f"Client {self.name} not connected")
        return await self.session.call_tool(tool_name, arguments)
