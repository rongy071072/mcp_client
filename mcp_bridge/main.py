import contextlib
import logging
from typing import List, Optional, Any, Dict
from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel
from .manager import ConnectionManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Schema definitions
class StdioConnectRequest(BaseModel):
    name: str
    command: str
    args: Optional[List[str]] = None
    env: Optional[Dict[str, str]] = None

class SSEConnectRequest(BaseModel):
    name: str
    url: str

class CallToolRequest(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]

manager = ConnectionManager()

@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load and connect to all persisted servers
    logger.info("Starting up and auto-connecting to configured servers...")
    await manager.load_and_connect_all()
    yield
    # Shutdown: Clean up all connections
    logger.info("Shutting down and disconnecting all servers...")
    await manager.disconnect_all()

app = FastAPI(title="MCP Client Bridge", lifespan=lifespan)

@app.get("/health")
async def health():
    return {"status": "ok"}

# --- MCP Service Management & Interaction ---

@app.get("/servers")
async def list_servers():
    """List all managed MCP servers and their current connection status."""
    return {"servers": manager.list_server_statuses()}

@app.post("/servers/stdio")
async def add_stdio_server(req: StdioConnectRequest):
    """Add a stdio server, connect, and persist."""
    try:
        await manager.connect_stdio(req.name, req.command, req.args, req.env, save=True)
        return {"status": "connected", "name": req.name}
    except Exception as e:
        logger.error(f"Error adding stdio server: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/servers/sse")
async def add_sse_server(req: SSEConnectRequest):
    """Add an SSE server, connect, and persist."""
    try:
        await manager.connect_sse(req.name, req.url, save=True)
        return {"status": "connected", "name": req.name}
    except Exception as e:
        logger.error(f"Error adding SSE server: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/servers/{name}")
async def remove_server(name: str):
    """Disconnect and remove an MCP server from management."""
    await manager.disconnect(name, remove_config=True)
    return {"status": "removed", "name": name}

@app.get("/servers/{name}/tools")
async def list_tools(name: str):
    """List tools available on a specific MCP server."""
    client = manager.get_client(name)
    if not client:
        raise HTTPException(status_code=404, detail=f"Server '{name}' not found or not connected")
    try:
        tools = await client.list_tools()
        return {"tools": tools}
    except Exception as e:
        logger.error(f"Error listing tools for {name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/servers/{name}/call")
async def call_tool(name: str, req: CallToolRequest):
    """Call a tool on a specific MCP server."""
    client = manager.get_client(name)
    if not client:
        raise HTTPException(status_code=404, detail=f"Server '{name}' not found or not connected")
    try:
        result = await client.call_tool(req.tool_name, req.arguments)
        return {"result": result}
    except Exception as e:
        logger.error(f"Error calling tool on {name}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
