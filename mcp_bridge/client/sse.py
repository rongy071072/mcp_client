import logging
from mcp import ClientSession
from mcp.client.sse import sse_client
from .base import MCPClient

logger = logging.getLogger(__name__)

class SSEMCPClient(MCPClient):
    def __init__(self, name: str, url: str):
        super().__init__(name)
        self.url = url

    async def _run(self):
        try:
            async with sse_client(self.url) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    self.session = session
                    logger.info(f"SSE client {self.name} connected and initialized")
                    await self._stop_event.wait()
                    logger.info(f"SSE client {self.name} stopping...")
        except Exception as e:
            logger.error(f"Error in SSE client {self.name} task: {e}")
            raise
        finally:
            self.session = None
