import asyncio
import logging
from typing import Dict, Optional, List, Any
from .client.base import MCPClient
from .client.stdio import StdioMCPClient
from .client.sse import SSEMCPClient
from .config import ConfigManager, ServerConfig
from pydantic import BaseModel

logger = logging.getLogger(__name__)

class ServerStatus(BaseModel):
    config: ServerConfig
    is_connected: bool

class ConnectionManager:
    def __init__(self, config_file: str = "servers.json"):
        self.clients: Dict[str, MCPClient] = {}
        self.config_manager = ConfigManager(config_file)

    async def connect_stdio(self, name: str, command: str, args: List[str] = None, env: dict = None, save: bool = True) -> MCPClient:
        if name in self.clients:
            await self.disconnect(name)
        
        client = StdioMCPClient(name, command, args, env)
        await client.connect()
        self.clients[name] = client
        
        if save:
            config = ServerConfig(name=name, type="stdio", command=command, args=args, env=env)
            self.config_manager.add_config(config)
            
        return client

    async def connect_sse(self, name: str, url: str, save: bool = True) -> MCPClient:
        if name in self.clients:
            await self.disconnect(name)
        
        client = SSEMCPClient(name, url)
        await client.connect()
        self.clients[name] = client
        
        if save:
            config = ServerConfig(name=name, type="sse", url=url)
            self.config_manager.add_config(config)
            
        return client

    async def disconnect(self, name: str, remove_config: bool = False):
        client = self.clients.pop(name, None)
        if client:
            await client.disconnect()
        
        if remove_config:
            self.config_manager.remove_config(name)

    async def disconnect_all(self):
        tasks = [client.disconnect() for client in self.clients.values()]
        await asyncio.gather(*tasks)
        self.clients.clear()

    async def load_and_connect_all(self):
        configs = self.config_manager.get_configs()
        for config in configs:
            try:
                if config.type == "stdio":
                    await self.connect_stdio(config.name, config.command, config.args, config.env, save=False)
                elif config.type == "sse":
                    await self.connect_sse(config.name, config.url, save=False)
                logger.info(f"Auto-connected to {config.name}")
            except Exception as e:
                logger.error(f"Failed to auto-connect to {config.name}: {e}")

    def get_client(self, name: str) -> Optional[MCPClient]:
        return self.clients.get(name)

    def list_server_statuses(self) -> List[ServerStatus]:
        configs = self.config_manager.get_configs()
        statuses = []
        for config in configs:
            is_connected = config.name in self.clients
            statuses.append(ServerStatus(config=config, is_connected=is_connected))
        return statuses
