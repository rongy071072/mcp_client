import logging
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from .base import MCPClient

logger = logging.getLogger(__name__)

class StdioMCPClient(MCPClient):
    def __init__(self, name: str, command: str, args: list[str] = None, env: dict = None):
        super().__init__(name)
        self.server_params = StdioServerParameters(
            command=command,
            args=args or [],
            env=env
        )

    async def _run(self):
        try:
            async with stdio_client(self.server_params) as (read_stream, write_stream):
                async with ClientSession(read_stream, write_stream) as session:
                    await session.initialize()
                    self.session = session
                    logger.info(f"Stdio client {self.name} connected and initialized")
                    await self._stop_event.wait()
                    logger.info(f"Stdio client {self.name} stopping...")
        except Exception as e:
            logger.error(f"Error in stdio client {self.name} task: {e}")
            raise
        finally:
            self.session = None
