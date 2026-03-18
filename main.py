import uvicorn
from mcp_bridge.main import app

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8888)
